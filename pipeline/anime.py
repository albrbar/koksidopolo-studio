# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""Anime/manga overlay toolkit (Agent 7) for Koksidopolo episodes.

Generic anime film language only: angled name-card plates, focus/speed lines,
impact-frame flash. Arabic is shaped by PIL + raqm (direction='rtl', language='ar').

    name_card(name, subtitle, out_png, band_color, y_center)   -> 1080x1920 RGBA PNG
    speed_lines(out_dir, center_xy, n_frames=16, W=1080, H=1920) -> speed_%02d.png
    impact_filter(t_start, n_frames=3, fps=30)                  -> ffmpeg -vf snippet

Overlay usage (episode timeline, global seconds):
    [base][ov]overlay=0:0:enable='between(t,A,B)'
    speed lines: -framerate 30 -stream_loop -1 -i dir/speed_%02d.png  (or -loop 1 per frame)
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts', 'Amiri-Bold.ttf')
FONT = os.path.normpath(FONT)
SAFE_BOTTOM = 1500  # captions start ~1520, copyright >=1770


def _font(size):
    return ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)


def _rtl_box(draw, text, font):
    return draw.textbbox((0, 0), text, font=font, direction='rtl', language='ar')


def name_card(name, subtitle, out_png, band_color=(170, 20, 30), y_center=420,
              W=1080, H=1920, slant_deg=-5.0, band_h=150, side='right'):
    """Anime character intro plate: bold slanted colour band + Arabic name + subtitle tag.

    band_color: RGB tuple or '#rrggbb'. y_center: band centre in 1080x1920 px.
    side: 'right' (RTL-natural, band enters from the right edge) or 'left'.
    """
    if isinstance(band_color, str):
        band_color = tuple(int(band_color.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    assert 180 <= y_center - band_h // 2 and y_center + band_h // 2 + 120 < SAFE_BOTTOM, 'card outside safe band'

    S = 2  # supersample for clean edges
    img = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fname, fsub = _font(104 * S), _font(46 * S)
    nb, sb = _rtl_box(d, name, fname), _rtl_box(d, subtitle, fsub)
    name_w = nb[2] - nb[0]
    band_w = min(W * S, name_w + 260 * S)
    t = math.tan(math.radians(slant_deg))
    yc, hh = y_center * S, band_h * S // 2

    def para(x0, x1, y0, y1, skew):
        # parallelogram with vertical edges, slanted top/bottom (anime band)
        return [(x0, y0 + skew * (x0 - x1) * 0), (x1, y0 + (x1 - x0) * t), (x1, y1 + (x1 - x0) * t), (x0, y1)]

    if side == 'right':
        x1, x0 = W * S, W * S - band_w
    else:
        x0, x1 = 0, band_w
    # drop shadow, black under-stripe, colour band, white speed-edge
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon(para(x0, x1, yc - hh + 18 * S, yc + hh + 18 * S, 0), fill=(0, 0, 0, 150))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14 * S)))
    d.polygon(para(x0 - 40 * S if side == 'right' else x0, x1 + (40 * S if side == 'left' else 0),
                   yc - hh - 14 * S, yc + hh + 14 * S, 0), fill=(12, 10, 14, 235))
    d.polygon(para(x0, x1, yc - hh, yc + hh, 0), fill=band_color + (240,))
    # thin white edge line (the "slash")
    d.polygon(para(x0, x1, yc + hh - 10 * S, yc + hh - 4 * S, 0), fill=(255, 255, 255, 230))
    # diagonal hatch accents at band's inner end
    for k in range(4):
        xa = x0 + (30 + k * 26) * S  # hatches at the band's left end, clear of RTL-aligned name
        d.line([(xa, yc + hh), (xa + 40 * S, yc - hh)],
               fill=(255, 255, 255, 90), width=5 * S)

    # name: right-aligned (RTL), vertically centred on band, follows slant midpoint
    pad = 70 * S
    nx = (x1 - pad - name_w) if side == 'right' else (x0 + band_w - pad - name_w)
    mid_off = ((nx + name_w / 2) - x0) * t
    ny = yc + mid_off - (nb[1] + nb[3]) / 2 + 10 * S
    d.text((nx, ny), name, font=fname, fill=(255, 255, 255, 255), direction='rtl', language='ar',
           stroke_width=4 * S, stroke_fill=(20, 8, 10, 255))

    # subtitle tag under the band (black tag, gold text)
    sw, shh = sb[2] - sb[0], sb[3] - sb[1]
    tx1 = x1 - pad if side == 'right' else x0 + band_w - pad
    ty0 = yc + hh + 22 * S + (tx1 - x0) * t
    tag = [(tx1 - sw - 50 * S, ty0), (tx1 + 10 * S, ty0), (tx1 - 10 * S, ty0 + shh + 40 * S),
           (tx1 - sw - 70 * S, ty0 + shh + 40 * S)]
    d.polygon(tag, fill=(10, 10, 12, 225))
    d.text((tx1 - sw - 20 * S, ty0 + 20 * S - sb[1]), subtitle, font=fsub, fill=(240, 200, 90, 255),
           direction='rtl', language='ar')

    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(os.path.abspath(out_png)), exist_ok=True)
    img.save(out_png)
    return out_png


def speed_lines(out_dir, center_xy, n_frames=16, W=1080, H=1920, n_lines=220, clear_r=None,
                seed=7, max_alpha=215):
    """Focus lines (manga 'shuchusen') radiating toward center_xy (px), as RGBA PNG frames.

    A clear ellipse around the centre keeps the face visible; lines fade out above
    SAFE_BOTTOM so captions/copyright bands stay clean. Mix of white and black thin wedges.
    Writes out_dir/speed_%02d.png; returns the printf pattern.
    """
    os.makedirs(out_dir, exist_ok=True)
    cx, cy = center_xy
    clear_r = clear_r or int(0.23 * W)
    R = math.hypot(W, H)
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.hypot((xx - cx) / 1.0, (yy - cy) / 1.25)
    # radial ramp: 0 inside clear radius -> 1 at ~2.2x
    ramp = np.clip((dist - clear_r) / (clear_r * 1.2), 0, 1)
    ramp *= np.clip((SAFE_BOTTOM - 40 - yy) / 160.0, 0, 1)  # fade before caption band
    S = 2
    for f in range(n_frames):
        rng = random.Random(seed * 1000 + f)
        layer = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for _ in range(n_lines):
            a = rng.uniform(0, 2 * math.pi)
            w = rng.uniform(0.002, 0.009)  # angular width (thin wedge)
            r0 = clear_r * rng.uniform(0.95, 1.9)
            col = (255, 255, 255) if rng.random() < 0.7 else (0, 0, 0)
            al = int(rng.uniform(0.45, 1.0) * 255)
            p0 = (cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 1.25)
            p1 = (cx + R * math.cos(a - w), cy + R * math.sin(a - w))
            p2 = (cx + R * math.cos(a + w), cy + R * math.sin(a + w))
            d.polygon([(p[0] * S, p[1] * S) for p in (p0, p1, p2)], fill=col + (al,))
        layer = layer.resize((W, H), Image.LANCZOS)
        arr = np.array(layer).astype(np.float32)
        arr[..., 3] *= ramp * (max_alpha / 255.0)
        Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(os.path.join(out_dir, f'speed_{f:02d}.png'))
    return os.path.join(out_dir, 'speed_%02d.png')


def impact_filter(t_start, n_frames=3, fps=30):
    """Impact-frame flash for -vf / filter_complex, t_start in the stream's own seconds.

    Frame 1: inverted, desaturated, hard-thresholded (white-on-black silhouette).
    Frame 2: posterized high-contrast colour (4 levels/channel).
    Frame 3+: inverted again (the 'echo').  Each window is exactly one frame.
    """
    dt = 1.0 / fps
    eps = dt * 0.45
    parts = []
    for i in range(n_frames):
        a, b = t_start + i * dt - eps, t_start + i * dt + eps
        en = f"enable='between(t,{a:.4f},{b:.4f})'"
        if i == 1:
            parts.append(f"eq=contrast=2.2:saturation=1.6:{en}")
            parts.append(f"lutrgb=r='trunc(val/64)*85':g='trunc(val/64)*85':b='trunc(val/64)*85':{en}")
        else:
            parts.append(f"hue=s=0:{en}")
            parts.append(f"lutrgb=r='if(gt(val,110),0,255)':g='if(gt(val,110),0,255)':b='if(gt(val,110),0,255)':{en}")
    return ','.join(parts)


def composite_preview(frame_jpg, overlay_png, out_jpg, W=1080, H=1920):
    """QA helper: scale master to WxH and alpha-composite an overlay."""
    base = Image.open(frame_jpg).convert('RGBA').resize((W, H), Image.LANCZOS)
    base.alpha_composite(Image.open(overlay_png).convert('RGBA'))
    base.convert('RGB').save(out_jpg, quality=90)
    return out_jpg
