#!/usr/bin/env python3
"""Render ep03 «ثأر تاجوراء» v1 draft from still paintings (Ken Burns, subpixel), captions, SFX bed.

All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
Usage: python3 production/ep03/render.py <src_dir> <out.mp4>
Reads production/ep03/shotlist.json. Free tools only: Pillow (raqm), numpy, ffmpeg.
"""
import json, os, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
W, H, FPS = 1080, 1920, 30
PW, PH = 1350, 2400                       # plate = 1.25x frame, so moves never show edges
FONT = os.path.join(ROOT, 'assets/fonts/Amiri-Bold.ttf')
GOLD, CREAM = (226, 190, 110), (245, 236, 214)


def font(sz):
    return ImageFont.truetype(FONT, sz, layout_engine=ImageFont.Layout.RAQM)


def text_block(lines, sizes, colors, maxw=980, box=True, pad=26, gap=10):
    """RTL multi-line text with stroke and optional translucent box -> RGBA image."""
    rendered = []
    for ln, sz, col in zip(lines, sizes, colors):
        f = font(sz)
        words, cur, out = ln.split(' '), '', []
        for w_ in words:                                  # greedy wrap
            t = (cur + ' ' + w_).strip()
            if f.getlength(t, direction='rtl') > maxw - 2 * pad and cur:
                out.append(cur); cur = w_
            else:
                cur = t
        out.append(cur)
        for o in out:
            rendered.append((o, f, col))
    hs = [f.getbbox(o, direction='rtl')[3] - f.getbbox(o, direction='rtl')[1] + 18 for o, f, _ in rendered]
    bw = int(max(f.getlength(o, direction='rtl') for o, f, _ in rendered)) + 2 * pad
    bh = sum(hs) + gap * (len(hs) - 1) + 2 * pad
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 22, fill=(10, 8, 6, 150))
    y = pad
    for (o, f, col), hh in zip(rendered, hs):
        tw = f.getlength(o, direction='rtl')
        d.text(((bw - tw) / 2, y - f.getbbox(o, direction='rtl')[1] + 4), o, font=f, fill=col,
               direction='rtl', stroke_width=3, stroke_fill=(0, 0, 0))
        y += hh + gap
    return im


def plate(src, s):
    im = Image.open(src).convert('RGB')
    x0, y0, x1, y1 = s['crop']
    c = im.crop((x0, y0, x1, y1))
    if s.get('grade') == 'sepia':
        g = ImageOps.grayscale(c)
        c = ImageOps.colorize(g, (40, 28, 14), (238, 222, 190))
    if s['layout'] == 'cover':
        return ImageOps.fit(c, (PW, PH), Image.LANCZOS, centering=(0.5, 0.4))
    bg = ImageOps.fit(im if s['layout'] != 'endcard' else c, (PW // 4, PH // 4), Image.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(14)).resize((PW, PH), Image.BICUBIC)
    bg = ImageEnhance.Brightness(bg).enhance(0.45 if s['layout'] == 'band' else 0.6)
    if s['layout'] == 'endcard':
        return bg
    bw = PW
    bh = int(round(c.height * bw / c.width))
    if bh > PH * 0.62:                     # keep band height sane; widen crop is the editor's job
        bh = int(PH * 0.62); bw = int(round(c.width * bh / c.height))
    fg = c.resize((bw, bh), Image.LANCZOS)
    y = int(PH * s.get('band_cy', 0.42) - bh / 2)
    mask = Image.new('L', (bw, bh), 255)
    md = ImageDraw.Draw(mask)
    feather = 40
    for i in range(feather):               # soft top/bottom edges so the band blends into the blur
        a = int(255 * i / feather)
        md.line([(0, i), (bw, i)], fill=a); md.line([(0, bh - 1 - i), (bw, bh - 1 - i)], fill=a)
    bg.paste(fg, ((PW - bw) // 2, y), mask)
    return bg


def ease(u):
    return u * u * (3 - 2 * u)


def frame_at(pl, s, u, k):
    z = s['move']['z'][0] + (s['move']['z'][1] - s['move']['z'][0]) * ease(u)
    cx = s['move']['c0'][0] + (s['move']['c1'][0] - s['move']['c0'][0]) * ease(u)
    cy = s['move']['c0'][1] + (s['move']['c1'][1] - s['move']['c0'][1]) * ease(u)
    vw, vh = PW / 1.25 / z, PH / 1.25 / z  # view size on plate
    sh = s.get('shake', 0)
    dx = sh * math.sin(k * 1.7) * (1 - u) if sh else 0
    dy = sh * math.cos(k * 2.3) * (1 - u) if sh else 0
    x0 = min(max(cx * PW - vw / 2 + dx, 0), PW - vw)
    y0 = min(max(cy * PH - vh / 2 + dy, 0), PH - vh)
    return pl.transform((W, H), Image.EXTENT, (x0, y0, x0 + vw, y0 + vh), Image.BICUBIC)


def overlays(sl, s):
    """Static RGBA overlays for a shot, each with (img, xy, t_in, t_out) in shot-local seconds."""
    a, b = s['t']; dur = b - a; ov = []
    if s['id'] in ('H', 'S1'):             # title + disclaimer + classification, small, top
        t0 = -a
        ttl = text_block([sl['title'].split(' — ')[0], sl['title'].split(' — ')[1]], [50, 40], [GOLD, CREAM], box=True)
        ov.append((ttl, ((W - ttl.width) // 2, 130), t0, 8 - a))
        dis = text_block([sl['disclaimer'], sl['classification']], [30, 28], [CREAM, GOLD], maxw=1000)
        ov.append((dis, ((W - dis.width) // 2, 140 + ttl.height + 12), t0, 8 - a))
    if s.get('year'):
        y = text_block([s['year']], [96], [GOLD], box=False)
        ov.append((y, ((W - y.width) // 2, 150 if s['id'] != 'S1' else 1130), 0.2, dur))
    if s.get('caption'):
        sz = s.get('caption_size', 60)
        lines, sizes, cols = [s['caption']], [sz], [CREAM]
        if s.get('subcaption'):
            lines.append(s['subcaption']); sizes.append(38); cols.append(GOLD)
        c = text_block(lines, sizes, cols)
        ov.append((c, ((W - c.width) // 2, 1480 - c.height), 0.35 if s['id'] != 'H' else 0.1, dur))
    if s.get('namecard'):
        n = text_block(s['namecard'], [56, 34], [GOLD, CREAM], maxw=760)
        ov.append((n, (W - n.width - 40, {'S3': 1050, 'S4': 700}.get(s['id'], 1000)), 0.8, dur - 0.2))
    if s.get('map_label'):
        m = text_block([s['map_label']], [30], [CREAM], maxw=900)
        ov.append((m, ((W - m.width) // 2, 1200), 0.3, dur))
    if s.get('art_label'):
        t = text_block(['تصوّر فني'], [28], [CREAM], pad=12)
        ov.append((t, (40, 130 if s['id'] not in ('H', 'S1') else 1580), 0.0, dur))
    if s.get('end_lines'):
        L = s['end_lines']
        e = text_block(L, [110, 52, 36, 44], [GOLD, CREAM, GOLD, CREAM], maxw=1000, box=True, gap=22)
        ov.append((e, ((W - e.width) // 2, 640), 0.3, dur))
    cp = text_block([sl['copyright']], [30], [CREAM], box=True, pad=10)
    ov.append((cp, ((W - cp.width) // 2, H - cp.height - 40), -99, 99))
    return ov


def main(src_dir, out):
    sl = json.load(open(os.path.join(HERE, 'shotlist.json')))
    vid = out + '.video.mp4'
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                            '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', vid], stdin=subprocess.PIPE)
    for s in sl['shots']:
        a, b = s['t']; n = int(round((b - a) * FPS))
        pl = plate(os.path.join(src_dir, s['src']), s)
        ov = overlays(sl, s)
        for k in range(n):
            t = k / FPS
            fr = frame_at(pl, s, k / max(n - 1, 1), k).convert('RGBA')
            for img, xy, t_in, t_out in ov:
                if t_in <= t <= t_out:
                    al = min(1.0, (t - t_in) / 0.3) if t_in >= 0 else 1.0
                    if al < 1.0:
                        img = img.copy(); img.putalpha(img.getchannel('A').point(lambda p: int(p * al)))
                    fr.alpha_composite(img, xy)
            # 6-frame dip-free cut: brief white flash on hook->S1 and at the fall (S10)
            if s['id'] == 'S10' and k < 4:
                fr = Image.blend(fr, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.5 * (1 - k / 4))
            enc.stdin.write(fr.convert('RGB').tobytes())
        print(s['id'], n, 'frames', flush=True)
    enc.stdin.close(); enc.wait()

    # ---- audio bed
    ins, fl = [], []
    for i, e in enumerate(sl['sfx']):
        loop = e.get('loop_to')
        ins += (['-stream_loop', '-1'] if loop else []) + ['-i', os.path.join(ROOT, e['file'])]
        dur = (loop - e['at']) if loop else 30
        ms = int(e['at'] * 1000)
        fl.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{dur},"
                  f"afade=t=in:d=0.3,afade=t=out:st={max(dur-0.6,0)}:d=0.6,volume={e['db']}dB,adelay={ms}|{ms}[s{i}]")
    mix = ''.join(f'[s{i}]' for i in range(len(sl['sfx'])))
    fl.append(f"{mix}amix=inputs={len(sl['sfx'])}:normalize=0,atrim=0:60,apad=whole_dur=60,"
              f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid] + ins +
                   ['-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '60', '-movflags', '+faststart', out + '.tmp.mp4'], check=True)
    # second stage: +2.7 dB then peak limiter (single-pass loudnorm undershoots to about -16.7 LUFS)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', out + '.tmp.mp4', '-c:v', 'copy', '-af',
                    'volume=2.7dB,alimiter=limit=0.78:level=false:attack=1:release=50,aresample=48000',
                    '-c:a', 'aac', '-b:a', '192k', '-t', '60', '-movflags', '+faststart', out], check=True)
    os.remove(out + '.tmp.mp4')
    os.remove(vid)
    print('wrote', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
