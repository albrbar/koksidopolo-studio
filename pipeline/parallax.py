# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""2.5D parallax camera moves for still paintings (CPU only, numpy + OpenCV + ffmpeg).

animate(master_jpg, depth_png, out_mp4, seconds=5, fps=30, W=1080, H=1920,
        move="dolly_in"|"dolly_out"|"orbit_left"|"orbit_right"|"crane_up", strength=1.0, ...)

Method: backward warp. For each output pixel p the source position is
src = g(p, D(src)), solved by 3 fixed-point iterations on a dilated + blurred
depth map (D: 1 = near, 0 = far). Near layers move more than far ones. Because
depth is dilated and smoothed, disocclusions are filled by a soft edge-stretch
of the background instead of holes/tearing. A base overscan zoom keeps the
frame borders out of view (BORDER_REFLECT as a last safety).

Optional ambient motion (sky/smoke drift, water shimmer) is added as small
extra displacements masked by depth, by a region band and by a face ellipse
(faces are never displaced by the ambient layer).

CLI:  python3 pipeline/parallax.py --all            # render ep01 S1..S10
      python3 pipeline/parallax.py --shot S7 --preview
      python3 pipeline/parallax.py --ep ep02 --all   # table in production/ep02/parallax_shots.py
"""
import argparse, json, math, os, subprocess, sys, time
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.join(ROOT, "production", "ep01")


# ----------------------------------------------------------------- helpers
def _ease(t, kind="mix"):
    """mix (default): half linear, half cosine ease: smooth start/stop but never
    static. out: fast from frame 1, decelerating (hooks). linear: constant."""
    if kind == "out":
        return 1.0 - (1.0 - t) ** 2.2
    if kind == "linear":
        return t
    return 0.5 * t + 0.5 * (0.5 - 0.5 * math.cos(math.pi * t))


def _noise(h, w, scale, seed):
    """Smooth zero-mean noise in [-1,1] (blurred white noise, upsampled)."""
    rng = np.random.default_rng(seed)
    sh, sw = max(2, int(h / scale)), max(2, int(w / scale))
    n = rng.standard_normal((sh, sw)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 1.0)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
    return n / (np.abs(n).max() + 1e-6)


def load_depth(depth_png, W, H, dilate_px=None, blur_px=None, override=None):
    d = cv2.imread(depth_png, cv2.IMREAD_UNCHANGED).astype(np.float32)
    d /= 65535.0 if d.max() > 255 else 255.0
    if d.ndim == 3:
        d = d[..., 0]
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
    if override is not None:
        d = override(d)
    dil = dilate_px or max(3, W // 120)
    d = cv2.dilate(d, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dil * 2 + 1,) * 2))
    d = cv2.GaussianBlur(d, (0, 0), blur_px or W / 160)
    return np.clip(d, 0, 1)


# ---------------------------------------------------------------- core API
def animate(master_jpg, depth_png, out_mp4, seconds=5.0, fps=30, W=1080, H=1920,
            move="dolly_in", strength=1.0, focus=(0.5, 0.4), shake=0.0,
            sky=None, water=None, face=None, depth_override=None,
            crf=18, preview_frames=None, log=True, ease="mix", zoom_gain=None):
    """Render a 2.5D parallax move to out_mp4 (libx264, yuv420p, no audio).

    focus  : normalised (x,y) the camera keeps steady (usually the face).
    shake  : handheld/storm jitter amplitude in output px (0 = none).
    sky    : dict(y1=0.45, amp=1.0, dmax=0.35) -> drifting clouds/smoke above y1.
    water  : dict(y0=0.5, y1=1.0, amp=1.0, dmax=0.6) -> shimmer in that band.
    face   : (x, y, rx, ry) normalised ellipse excluded from ambient motion.
    preview_frames : list of frame indices -> returns those frames (no encode).
    ease   : "mix" (default, ep01) | "out" (fast start) | "linear".
    zoom_gain : override the global dolly zoom gain (default 0.05*strength).
    """
    t0 = time.time()
    img = cv2.imread(master_jpg, cv2.IMREAD_COLOR)
    # Pre-filter the 2x master to 1.25x output: overscan zoom and dolly then
    # sample at <= 1.25:1, which avoids aliasing without upscaling.
    SW, SH = int(W * 1.25), int(H * 1.25)
    src = cv2.resize(img, (SW, SH), interpolation=cv2.INTER_AREA)
    kx, ky = SW / W, SH / H

    D = load_depth(depth_png, W, H, override=depth_override)
    fx, fy = focus[0] * W, focus[1] * H
    # depth at focus = the plane that does not move in orbit/crane
    fd = float(cv2.GaussianBlur(D, (0, 0), 25)[int(fy), int(fx)])

    n = int(round(seconds * fps))
    s = float(strength)
    # displacement amplitudes in output px
    # (kept small: the disocclusion edge-stretch stays invisible below ~25 px)
    A_orbit = 0.022 * W * s          # near-vs-far lateral travel over the shot
    A_crane = 0.020 * H * s
    Z_glob = 0.05 * s if zoom_gain is None else float(zoom_gain)  # global dolly zoom gain
    rmax = math.hypot(max(fx, W - fx), max(fy, H - fy))
    Z_diff = 16.0 * s / rmax         # depth-dependent zoom: <= 16*s px of parallax
    max_disp = {"orbit_left": A_orbit, "orbit_right": A_orbit,
                "crane_up": A_crane, "dolly_in": 0, "dolly_out": 0}[move]
    max_disp = max_disp * 0.5 * max(fd, 1 - fd) + 2 * shake + 6
    base = 1.0 + 2.2 * max_disp / min(W, H)  # overscan zoom
    if move in ("dolly_in", "dolly_out"):
        base = max(base, 1.01)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    # ambient masks
    amb_x = amb_y = None
    if sky or water:
        excl = np.ones((H, W), np.float32)
        if face:
            ex, ey, rx, ry = face
            e = ((xx - ex * W) / (rx * W)) ** 2 + ((yy - ey * H) / (ry * H)) ** 2
            excl = np.clip((e - 1.0) / 0.6, 0, 1)  # 0 inside, soft edge
        def band(y0, y1, soft=0.06):
            v = yy / H
            return np.clip((v - y0) / soft + 1, 0, 1) * np.clip((y1 - v) / soft + 1, 0, 1) \
                if y0 > 0 else np.clip((y1 - v) / soft + 1, 0, 1)
        if sky:
            m_sky = band(0.0, sky.get("y1", 0.45)) * np.clip((sky.get("dmax", 0.35) - D) / 0.12, 0, 1) * excl
            m_sky = cv2.GaussianBlur(m_sky, (0, 0), 6)
            nsx = _noise(H, W * 2, 220, 1)   # wide so it can scroll
            nsy = _noise(H, W * 2, 260, 2)
        if water:
            m_wat = band(water.get("y0", 0.5), water.get("y1", 1.0)) * \
                np.clip((water.get("dmax", 0.6) - D) / 0.12, 0, 1) * excl
            m_wat = cv2.GaussianBlur(m_wat, (0, 0), 4)
            nw = _noise(H, W, 40, 3)

    def ambient(i):
        tt = i / fps
        ax = np.zeros((H, W), np.float32); ay = np.zeros((H, W), np.float32)
        if sky:
            a = sky.get("amp", 1.0)
            off = int(tt * 14 * a) % W        # noise field scrolls -> drifting churn
            ax += m_sky * (a * 5.0 * nsx[:, off:off + W] - a * 2.2 * tt)
            ay += m_sky * (a * 2.0 * nsy[:, off:off + W])
        if water:
            a = water.get("amp", 1.0)
            ph = 2 * math.pi * tt
            ay += m_wat * a * (1.3 * np.sin(yy * 0.11 + xx * 0.013 + ph * 1.1 + nw * 3))
            ax += m_wat * a * (0.9 * np.sin(yy * 0.07 - ph * 0.8 + nw * 2))
        return ax, ay

    # shake: sum of incommensurate sines (smooth, no frame interpolation needed)
    def jitter(tt):
        if not shake:
            return 0.0, 0.0
        jx = math.sin(tt * 7.1) * 0.6 + math.sin(tt * 13.3 + 1) * 0.3 + math.sin(tt * 2.3 + 2) * 0.4
        jy = math.sin(tt * 6.3 + 3) * 0.6 + math.sin(tt * 11.7) * 0.3 + math.sin(tt * 1.9 + 4) * 0.4
        return shake * jx / 1.3, shake * jy / 1.3

    def maps(i):
        u = _ease(i / max(1, n - 1), ease)            # 0..1
        c = u - 0.5                                    # -0.5..0.5 (orbit/crane centred)
        jx, jy = jitter(i / fps)
        px, py = xx - jx, yy - jy
        # base overscan zoom around focus
        bx = fx + (px - fx) / base
        by = fy + (py - fy) / base
        sx, sy = bx.copy(), by.copy()
        for _ in range(3):
            d = cv2.remap(D, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            if move in ("dolly_in", "dolly_out"):   # dolly_out = same path reversed
                uu = u if move == "dolly_in" else 1.0 - u
                z = 1.0 + uu * (Z_glob + Z_diff * (d - fd))
                sx = fx + (bx - fx) / z
                sy = fy + (by - fy) / z
            elif move in ("orbit_left", "orbit_right"):
                sign = 1.0 if move == "orbit_left" else -1.0  # orbit_left: camera moves left
                dx = sign * c * A_orbit * (d - fd)
                z = 1.0 + u * 0.015 * s
                sx = fx + (bx - fx) / z - dx
                sy = fy + (by - fy) / z
            elif move == "crane_up":
                dy = c * A_crane * (d - fd)   # camera rises: near moves down more
                z = 1.0 + u * 0.02 * s
                sx = fx + (bx - fx) / z
                sy = fy + (by - fy) / z - dy
            else:
                raise ValueError(move)
        if sky or water:
            ax, ay = ambient(i)
            sx = sx + ax; sy = sy + ay
        return sx * kx, sy * ky

    if preview_frames is not None:
        return [cv2.remap(src, *maps(i), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
                for i in preview_frames]

    os.makedirs(os.path.dirname(out_mp4) or ".", exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-an", "-c:v", "libx264",
           "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-r", str(fps), "-movflags", "+faststart",
           "-metadata", "copyright=All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar",
           out_mp4]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        f = cv2.remap(src, *maps(i), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    dt = time.time() - t0
    if log:
        print(f"{os.path.basename(out_mp4)}: {move} s={strength} {n} frames {dt:.1f}s", flush=True)
    return dt


# ------------------------------------------------------- ep01 shot table
def _s6_override(d):
    """S6 is a blurred-fill composite: plate y 0.217..0.683; bands = flat far."""
    H = d.shape[0]
    v = np.arange(H, dtype=np.float32)[:, None] / H
    m = np.clip((v - 0.217) / 0.02, 0, 1) * np.clip((0.683 - v) / 0.04, 0, 1)
    return d * m + 0.05 * (1 - m)


def ep01_shots():
    fr = json.load(open(os.path.join(EP, "agent4_frames.json")))
    faces = {s["id"]: s["face_center_norm"] for s in fr["shots"]}
    F = lambda k, rx=0.13, ry=0.08: (faces[k][0], faces[k][1], rx, ry)
    return {
        # id: kwargs for animate()
        "S1": dict(move="dolly_in", strength=0.9, focus=faces["S1"], face=F("S1"),
                   sky=dict(y1=0.55, amp=0.6, dmax=0.30)),      # smoke over burning city in doorway
        "S2": dict(move="orbit_left", strength=0.7, focus=faces["S2"], face=F("S2"),
                   sky=dict(y1=0.35, amp=0.8, dmax=0.25),
                   water=dict(y0=0.38, y1=0.75, amp=0.9, dmax=0.30)),
        "S3": dict(move="dolly_in", strength=1.1, focus=faces["S3"], face=F("S3", 0.16, 0.10),
                   sky=dict(y1=0.30, amp=0.5, dmax=0.25)),
        "S4": dict(move="orbit_right", strength=1.0, focus=faces["S4"], face=F("S4"),
                   sky=dict(y1=0.30, amp=0.8, dmax=0.25),
                   water=dict(y0=0.62, y1=1.0, amp=1.0, dmax=0.65)),
        "S5": dict(move="orbit_right", strength=0.8, focus=faces["S5"], face=F("S5", 0.12, 0.07),
                   water=dict(y0=0.22, y1=0.55, amp=0.7, dmax=0.25)),
        "S6": dict(move="dolly_in", strength=1.6, focus=(0.55, 0.45), shake=3.0,
                   depth_override=_s6_override,
                   water=dict(y0=0.48, y1=0.68, amp=1.4, dmax=0.95),
                   sky=dict(y1=0.33, amp=1.2, dmax=0.95)),
        "S7": dict(move="dolly_in", strength=1.8, focus=faces["S7"], face=F("S7", 0.15, 0.09),
                   shake=3.5, sky=dict(y1=0.40, amp=1.3, dmax=0.25),
                   water=dict(y0=0.45, y1=0.70, amp=1.0, dmax=0.25)),
        "S8": dict(move="orbit_left", strength=1.6, focus=faces["S8"], face=F("S8"),
                   shake=3.0, sky=dict(y1=0.30, amp=1.0, dmax=0.20)),
        "S9": dict(move="crane_up", strength=1.3, focus=faces["S9"], face=F("S9"),
                   shake=1.5, sky=dict(y1=0.35, amp=1.2, dmax=0.25)),     # smoke + flag
        "S10": dict(move="orbit_right", strength=0.9, focus=faces["S10"], face=F("S10", 0.12, 0.07),
                    sky=dict(y1=0.45, amp=0.7, dmax=0.25),
                    water=dict(y0=0.48, y1=0.75, amp=0.8, dmax=0.30)),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", default="ep01", help="ep01 (default) or ep02")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--shot", action="append", default=[])
    ap.add_argument("--preview", action="store_true", help="half-res fast render")
    a = ap.parse_args()
    global EP
    if a.ep != "ep01":
        # other episodes keep their shot table in production/<ep>/parallax_shots.py
        EP = os.path.join(ROOT, "production", a.ep)
        sys.path.insert(0, EP)
        import parallax_shots
        shots = parallax_shots.shots()
        secs = getattr(parallax_shots, "SECONDS", {})
    else:
        shots, secs = ep01_shots(), {}
    ids = list(shots) if a.all else a.shot
    W, H = (540, 960) if a.preview else (1080, 1920)
    times = {}
    for k in ids:
        kw = dict(shots[k])
        if a.preview and kw.get("shake"):
            kw["shake"] /= 2
        out = os.path.join(EP, "anim", ("preview_" if a.preview else "") + f"{k}.mp4")
        times[k] = round(animate(os.path.join(EP, "frames", f"{k}.jpg"),
                                 os.path.join(EP, "anim", "depth", f"{k}.png"),
                                 out, W=W, H=H, seconds=secs.get(k, 5.0), **kw), 1)
    print(json.dumps(times))


if __name__ == "__main__":
    main()
