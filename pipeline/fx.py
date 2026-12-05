#!/usr/bin/env python3
"""Visual FX for still-painting shots: Ken Burns motion, weather/light FX, grades.

All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar

Usage
-----
    from fx import build_still_vf, build_landscape_fill, still_cmd

    # 1) landscape source -> 9:16 plate (blurred dark bg + enlarged fg)
    build_landscape_fill('wide.jpg', '/tmp/wide_916.jpg', 1080, 1920)

    # 2) -vf string for a looped still (input: ffmpeg -loop 1 -framerate 30 -i img)
    vf = build_still_vf(150, 1080, 1920, 30, 'push_in', focus=(0.45, 0.35),
                        effects=[{'type': 'lightning', 'times': [1.2, 3.6]},
                                 {'type': 'shake', 'mode': 'impact', 'start': 1.2, 'end': 2.2},
                                 'grain', 'vignette'],
                        grade='storm_cold', src_size=(1080, 1466))
    # ffmpeg -y -loop 1 -framerate 30 -i img -t 5 -vf "$vf" -c:v libx264 -crf 20 out.mp4

    # or simply: subprocess.run(still_cmd(img, out, 5.0, **agent3_fx_entry))

motion : push_in | pull_out | pan_left | pan_right | pan_up | push_in_fast
focus  : (x, y) normalised in the SOURCE image (faces / action). Pass src_size
         (w, h) so the 9:16 cover-crop and the zoom both centre on it; without
         it the source is assumed already 9:16.
effects: list of names or dicts:
  lightning    {'times': [s, ...], 'strength': 0.55}   double-strike white flash
  shake        {'mode': 'handheld'|'impact', 'start', 'end', 'amp': px}
  fire_flicker {'strength': 0.035}                     warm brightness flicker
  embers       {'density': 0.0015, 'opacity': 0.9}     rising sparks (low-res geq)
  rain         {'opacity': 0.28}                       slanted streaks (low-res geq)
  flash_cut    {'dur': 0.35}                           white flash at shot start
  grain        {'strength': 9}
  vignette     {'angle': 0.55}
grade  : night_blue | fire_warm | storm_cold | golden_hour | teal_orange | None
Output pixel format is yuv420p, SAR 1, constant fps.
"""
import math
import os

from PIL import Image, ImageFilter, ImageEnhance

MOTIONS = ('push_in', 'pull_out', 'pan_left', 'pan_right', 'pan_up', 'push_in_fast')

GRADES = {
    'night_blue': ("colorbalance=rs=-0.08:gs=-0.02:bs=0.12:rm=-0.06:bm=0.08:rh=-0.02:bh=0.04,"
                   "eq=saturation=0.85:contrast=1.06:brightness=-0.02"),
    'fire_warm': ("colorbalance=rs=0.04:bs=-0.04:rm=0.08:gm=0.02:bm=-0.07:rh=0.05:bh=-0.07,"
                  "eq=saturation=1.08:contrast=1.06"),
    'storm_cold': ("colorbalance=rs=-0.06:bs=0.08:rm=-0.05:gm=0.01:bm=0.05:rh=-0.02:bh=0.03,"
                   "eq=saturation=0.78:contrast=1.12:brightness=-0.02"),
    'golden_hour': ("colorbalance=rs=0.02:bs=-0.03:rm=0.06:gm=0.02:bm=-0.05:rh=0.08:gh=0.04:bh=-0.08,"
                    "curves=all='0/0.02 0.5/0.52 1/0.98',eq=saturation=1.1"),
    'teal_orange': ("colorbalance=rs=-0.06:gs=0.01:bs=0.08:rh=0.07:gh=0.02:bh=-0.07,"
                    "eq=saturation=1.05:contrast=1.05"),
}

_HASH = 'st(0,sin({a}*12.9898+{b}*78.233)*43758.5453);st(0,ld(0)-floor(ld(0)));'


def _fx(e):
    return ({'type': e} if isinstance(e, str) else dict(e))


def _even(v):
    return int(round(v / 2.0)) * 2


def cover_crop(src_size, W, H, focus):
    """Crop box (x, y, w, h) of the largest W:H window centred on focus, and the
    focus position inside that window (normalised)."""
    sw, sh = src_size
    fx, fy = focus
    if sw / sh > W / H:
        ch, cw = sh, sh * W / H
    else:
        cw, ch = sw, sw * H / W
    x = min(max(fx * sw - cw / 2, 0), sw - cw)
    y = min(max(fy * sh - ch / 2, 0), sh - ch)
    return (x, y, cw, ch), ((fx * sw - x) / cw, (fy * sh - y) / ch)


def _motion_exprs(motion, n, fxc, fyc):
    p = f'(on/{max(n - 1, 1)})'
    ease = f'({p}*{p}*(3-2*{p}))'            # smoothstep
    ease_out = f'(1-pow(1-{p},3))'
    if motion == 'push_in':
        z = f'1+0.14*{ease}'
    elif motion == 'push_in_fast':
        z = f'1+0.32*{ease_out}'
    elif motion == 'pull_out':
        z = f'1.18-0.18*{ease}'
    else:
        z = '1.16'
    dx = dy = '0'
    if motion == 'pan_left':        # camera moves left: window x decreases
        dx = f'0.06*(1-2*{ease})'
    elif motion == 'pan_right':
        dx = f'-0.06*(1-2*{ease})'
    elif motion == 'pan_up':
        dy = f'0.06*(1-2*{ease})'
    x = f"clip(({fxc:.4f}+{dx})*iw-iw/zoom/2,0,iw-iw/zoom)"
    y = f"clip(({fyc:.4f}+{dy})*ih-ih/zoom/2,0,ih-ih/zoom)"
    return z, x, y


def _shake_terms(effects):
    xs, ys, amp_max = [], [], 0
    for e in effects:
        if e['type'] != 'shake':
            continue
        a, b = e.get('start', 0), e.get('end', 99)
        mode = e.get('mode', 'handheld')
        amp = e.get('amp', 26 if mode == 'impact' else 10)
        amp_max = max(amp_max, amp)
        if mode == 'impact':
            env = f'{amp}*exp(-(t-{a})*5)'
            xs.append(f'between(t,{a},{b})*{env}*sin(2*PI*13*(t-{a}))')
            ys.append(f'between(t,{a},{b})*{env}*0.8*sin(2*PI*17*(t-{a})+1.1)')
        else:
            xs.append(f'between(t,{a},{b})*{amp}*(sin(2*PI*1.3*t)+0.5*sin(2*PI*3.1*t+1.7))/1.5')
            ys.append(f'between(t,{a},{b})*{amp}*(sin(2*PI*1.1*t+0.6)+0.5*sin(2*PI*2.7*t+2.3))/1.5')
    return '+'.join(xs) or '0', '+'.join(ys) or '0', amp_max


def _particle_layer(kind, e, W, H):
    """Low-res procedural layer (gray -> tinted gbrp). Cheap: geq runs at 1/4 res."""
    lw, lh = _even(W / 4), _even(H / 4)
    if kind == 'embers':
        thr = 1 - e.get('density', 0.0015)
        h = _HASH.format(a='floor(X+T*7)', b='floor(Y+T*30)')
        lum = (f"{h}if(gt(ld(0),{thr}),255*(0.55+0.45*sin(T*9+ld(0)*900))*(0.35+0.65*Y/H),0)")
        tint = 'colorchannelmixer=rr=1:gg=0.55:bb=0.18'
    else:  # rain
        h = _HASH.format(a='floor(X+0.22*Y)', b='floor((Y-T*620)/9)')
        lum = f"{h}if(gt(ld(0),0.975),200,0)"
        tint = 'colorchannelmixer=rr=0.8:gg=0.85:bb=1'
    return (f"scale={lw}:{lh},format=gray,geq=lum='{lum}',"
            f"scale={W}:{H}:flags=bicubic,format=gbrp,{tint}")


def build_still_vf(n_frames, W, H, fps, motion, focus=(0.5, 0.5), effects=(), grade=None,
                   src_size=None):
    """Return an ffmpeg -vf string animating a looped still into n_frames of WxH."""
    if motion not in MOTIONS:
        raise ValueError(f'motion must be one of {MOTIONS}')
    effects = [_fx(e) for e in (effects or [])]
    types = {e['type'] for e in effects}
    n = int(n_frames)
    dur = n / fps

    chain = []
    # 1. 9:16 cover crop centred on focus, supersampled 2x for smooth zoompan
    if src_size:
        (cx, cy, cw, ch), (fxc, fyc) = cover_crop(src_size, W, H, focus)
        chain.append(f'crop={int(cw)}:{int(ch)}:{int(cx)}:{int(cy)}')
    else:
        fxc, fyc = focus
    chain.append(f'scale={2 * W}:{2 * H}:force_original_aspect_ratio=increase,'
                 f'crop={2 * W}:{2 * H},setsar=1')

    # 2. Ken Burns (zoompan) — output a margin when shaking
    sx, sy, amp = _shake_terms(effects)
    m = _even(amp * 1.6 + 4) if amp else 0
    zw, zh = W + 2 * m, _even((W + 2 * m) * H / W) if m else H
    my = (zh - H) // 2
    z, x, y = _motion_exprs(motion, n, fxc, fyc)
    chain.append(f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={zw}x{zh}:fps={fps}")
    if m:
        chain.append(f"crop={W}:{H}:x='clip({m}+{sx},0,{2 * m})':y='clip({my}+{sy},0,{2 * my})'")

    # 3. grade
    if grade:
        if grade not in GRADES:
            raise ValueError(f'grade must be one of {list(GRADES)}')
        chain.append(GRADES[grade])

    # 4. per-frame light: lightning + fire flicker (single eq pass)
    br, gr = [], []
    for e in effects:
        if e['type'] == 'lightning':
            s = e.get('strength', 0.55)
            for T in e.get('times', [dur * 0.3, dur * 0.7]):
                br.append(f'{s}*exp(-pow((t-{T})/0.045,2))+{s * 0.7:.3f}*exp(-pow((t-{T}-0.16)/0.035,2))')
        elif e['type'] == 'fire_flicker':
            s = e.get('strength', 0.035)
            f = '(sin(2*PI*6.3*t)+0.6*sin(2*PI*11.7*t+1.3)+0.4*sin(2*PI*2.1*t+0.5))/2'
            br.append(f'{s}*{f}')
            gr.append(f'{s * 1.4:.3f}*{f}')
    if br:
        eq = f"eq=eval=frame:brightness='clip({'+'.join(br)},-0.3,0.8)'"
        if gr:
            eq += f":gamma_r='1+{'+'.join(gr)}'"
        chain.append(eq)

    graph = ','.join(chain)

    # 5. procedural particle layers (split + screen blend)
    for kind in ('embers', 'rain'):
        if kind in types:
            e = next(e for e in effects if e['type'] == kind)
            op = e.get('opacity', 0.9 if kind == 'embers' else 0.28)
            graph += (f",split[{kind}a][{kind}b];[{kind}b]{_particle_layer(kind, e, W, H)}[{kind}p];"
                      f"[{kind}a]format=gbrp[{kind}m];"
                      f"[{kind}m][{kind}p]blend=all_mode=screen:all_opacity={op}")

    # 6. finishing
    fin = []
    for e in effects:
        if e['type'] == 'vignette':
            fin.append(f"vignette=angle={e.get('angle', 0.55)}")
    fin.append('format=yuv420p')
    for e in effects:
        if e['type'] == 'grain':
            fin.append(f"noise=c0s={e.get('strength', 9)}:c0f=t+u")
        elif e['type'] == 'flash_cut':
            fin.append(f"fade=t=in:st=0:d={e.get('dur', 0.35)}:color=white")
    fin.append(f'setsar=1,fps={fps},format=yuv420p')
    return graph + ',' + ','.join(fin)


def build_landscape_fill(src, out_path, W, H, fg_height=0.52, focus_x=0.5):
    """Landscape image -> WxH plate: blurred, darkened cover background plus an
    enlarged foreground band (fg_height * H tall) with feathered edges."""
    im = Image.open(src).convert('RGB')
    sw, sh = im.size
    s = max(W / sw, H / sh)
    bg = im.resize((math.ceil(sw * s), math.ceil(sh * s)), Image.LANCZOS)
    bx = int(min(max(focus_x * bg.width - W / 2, 0), bg.width - W))
    bg = bg.crop((bx, (bg.height - H) // 2, bx + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(42))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)

    fh = int(H * fg_height)
    fw = max(W, round(sw * fh / sh))
    fh = round(sh * fw / sw)
    fg = im.resize((fw, fh), Image.LANCZOS)
    fx = int(min(max(focus_x * fw - W / 2, 0), fw - W))
    fg = fg.crop((fx, 0, fx + W, fh))

    feather = max(8, fh // 10)
    mask = Image.new('L', (W, fh), 255)
    for i in range(feather):
        v = int(255 * (i / feather) ** 1.5)
        for yy in (i, fh - 1 - i):
            mask.paste(v, (0, yy, W, yy + 1))
    bg.paste(fg, (0, (H - fh) // 2), mask)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    bg.save(out_path, quality=95)
    return out_path


def still_cmd(src, out, dur, W=1080, H=1920, fps=30, motion='push_in', focus=(0.5, 0.5),
              effects=(), grade=None, crf=20, preset='medium', **_):
    """Full ffmpeg argv for one animated still (reads source size for focus)."""
    n = int(round(dur * fps))
    with Image.open(src) as im:
        size = im.size
    vf = build_still_vf(n, W, H, fps, motion, focus, effects, grade, src_size=size)
    return ['ffmpeg', '-y', '-loop', '1', '-framerate', str(fps), '-i', src, '-t', f'{dur}',
            '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', preset,
            '-crf', str(crf), '-pix_fmt', 'yuv420p', '-an', out]


def build_video_vf(W, H, fps, effects=(), grade=None, dur=5.0):
    """Same grades/light/particles/finishing as build_still_vf, for a moving
    (already animated, WxH) video input such as a parallax clip. Shake is done
    by a slight upscale + moving crop. Added by the production manager."""
    effects = [_fx(e) for e in (effects or [])]
    types = {e['type'] for e in effects}
    chain = [f'scale={W}:{H},setsar=1']
    sx, sy, amp = _shake_terms(effects)
    if amp:
        m = _even(amp * 1.6 + 4)
        zw, zh = W + 2 * m, _even((W + 2 * m) * H / W)
        my = (zh - H) // 2
        chain.append(f'scale={zw}:{zh}')
        chain.append(f"crop={W}:{H}:x='clip({m}+{sx},0,{2 * m})':y='clip({my}+{sy},0,{2 * my})'")
    if grade:
        chain.append(GRADES[grade])
    br, gr = [], []
    for e in effects:
        if e['type'] == 'lightning':
            s = e.get('strength', 0.55)
            for T in e.get('times', [dur * 0.3, dur * 0.7]):
                br.append(f'{s}*exp(-pow((t-{T})/0.045,2))+{s * 0.7:.3f}*exp(-pow((t-{T}-0.16)/0.035,2))')
        elif e['type'] == 'fire_flicker':
            s = e.get('strength', 0.035)
            f = '(sin(2*PI*6.3*t)+0.6*sin(2*PI*11.7*t+1.3)+0.4*sin(2*PI*2.1*t+0.5))/2'
            br.append(f'{s}*{f}')
            gr.append(f'{s * 1.4:.3f}*{f}')
    if br:
        eq = f"eq=eval=frame:brightness='clip({'+'.join(br)},-0.3,0.8)'"
        if gr:
            eq += f":gamma_r='1+{'+'.join(gr)}'"
        chain.append(eq)
    graph = ','.join(chain)
    for kind in ('embers', 'rain'):
        if kind in types:
            e = next(e for e in effects if e['type'] == kind)
            op = e.get('opacity', 0.9 if kind == 'embers' else 0.28)
            graph += (f",split[{kind}a][{kind}b];[{kind}b]{_particle_layer(kind, e, W, H)}[{kind}p];"
                      f"[{kind}a]format=gbrp[{kind}m];"
                      f"[{kind}m][{kind}p]blend=all_mode=screen:all_opacity={op}")
    fin = []
    for e in effects:
        if e['type'] == 'vignette':
            fin.append(f"vignette=angle={e.get('angle', 0.55)}")
    fin.append('format=yuv420p')
    for e in effects:
        if e['type'] == 'grain':
            fin.append(f"noise=c0s={e.get('strength', 9)}:c0f=t+u")
        elif e['type'] == 'flash_cut':
            fin.append(f"fade=t=in:st=0:d={e.get('dur', 0.35)}:color=white")
    fin.append(f'setsar=1,fps={fps},format=yuv420p')
    return graph + ',' + ','.join(fin)
