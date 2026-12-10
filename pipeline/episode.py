#!/usr/bin/env python3
"""Assemble one vertical (9:16) episode from a JSON manifest.

Usage:
    python pipeline/episode.py episodes/ep01/manifest.json

Each shot is a video clip (from Canva, Wan, etc.) or a still image (animated
with a slow push-in). The script adds the opening/closing cards, optional
cross-fades, per-shot sound effects, an optional ambience bed, an optional
voiceover track (timed lines), and the copyright line, then writes an
H.264/AAC MP4 ready for TikTok / Reels / Shorts.

Manifest keys used here: title, output, crossfade (0 = hard cuts), transition,
open_card, shots[], voiceover[] ({file, at, vol}), ambience[], end_card.

All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
FONT = os.path.join(ROOT, 'assets/fonts/Amiri-Bold.ttf')
COPYRIGHT = 'جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار'  # Amiri renders ©; never replace with (c)
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp')


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit('ffmpeg failed:\n' + ' '.join(cmd) + '\n' + r.stderr[-2000:])


def text_png(path, lines, bg=(8, 6, 5, 255), size=(W, H), bottom=False):
    """lines: list of (text, font_size, rgb). RTL Arabic via raqm."""
    im = Image.new('RGBA', size, bg)
    d = ImageDraw.Draw(im)
    gap = [int(s * 1.45) for _, s, _ in lines]
    y = (size[1] - sum(gap)) / 2 + gap[0] / 2 if not bottom else size[1] - sum(gap) - 40
    for (t, s, c), g in zip(lines, gap):
        f = ImageFont.truetype(FONT, s)
        while s > 18 and d.textlength(t, font=f, direction='rtl', language='ar') > size[0] - 80:
            s -= 2; f = ImageFont.truetype(FONT, s)  # auto-fit long lines
        d.text((size[0] / 2, y), t, font=f, fill=c, anchor='mm',
               direction='rtl', language='ar', stroke_width=2 if bottom else 0,
               stroke_fill=(0, 0, 0))
        y += g
    im.save(path)


def card_clip(out, lines, dur):
    png = out + '.png'
    text_png(png, lines)
    run(['ffmpeg', '-y', '-loop', '1', '-i', png, '-t', str(dur), '-r', str(FPS),
         '-vf', f'fade=in:0:{FPS//2},format=yuv420p', '-c:v', 'libx264', '-crf', '18', out])


def card_over_clip(out, lines, dur, bg_img, sigma=28, brightness=-0.28):
    """Card text over a blurred, darkened, slowly moving painting (no black screen, motion from frame 0)."""
    png = out + '.png'
    text_png(png, lines, bg=(0, 0, 0, 0))
    n = int(round(dur * FPS))
    vf = (f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},'
          f"zoompan=z='1.04+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},"
          f'gblur=sigma={sigma},eq=brightness={brightness}:saturation=0.8,setsar=1[b];'
          f'[b][1:v]overlay=0:0,format=yuv420p[v]')
    run(['ffmpeg', '-y', '-loop', '1', '-i', bg_img, '-loop', '1', '-i', png, '-t', str(dur),
         '-filter_complex', vf, '-map', '[v]', '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', out])


def shot_clip(src, out, dur):
    fit = (f'scale={W}:{H}:force_original_aspect_ratio=increase,'
           f'crop={W}:{H},setsar=1,fps={FPS},format=yuv420p')
    if src.lower().endswith(IMG_EXT):
        n = int(round(dur * FPS))
        vf = (f'scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},'
              f"zoompan=z='1+0.10*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
              f':d={n}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p')
        run(['ffmpeg', '-y', '-loop', '1', '-i', src, '-t', str(dur), '-vf', vf,
             '-c:v', 'libx264', '-crf', '18', out])
    else:
        run(['ffmpeg', '-y', '-i', src, '-t', str(dur), '-vf', fit, '-an',
             '-c:v', 'libx264', '-crf', '18', out])


def probe_dur(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', p], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def main(manifest_path):
    m = json.load(open(manifest_path))
    base = os.path.dirname(os.path.abspath(manifest_path))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    xf = m.get('crossfade', 0.5)
    tmp = tempfile.mkdtemp(prefix='ep_')
    parts, durs, sfx = [], [], []

    G, C = (214, 180, 110), (240, 228, 200)
    if m.get('open_card'):
        p = os.path.join(tmp, 'open.mp4')
        card_clip(p, [(t, sz, G if i == 0 else C) for i, (t, sz) in enumerate(m['open_card']['lines'])],
                  m['open_card'].get('dur', 4))
        parts.append(p); durs.append(m['open_card'].get('dur', 4))

    for i, s in enumerate(m['shots']):
        src = rel(s['src'])
        if not os.path.exists(src):
            sys.exit(f'missing shot {i+1}: {s["src"]}')
        d = s.get('dur') or min(probe_dur(src) or 5, 5)
        p = os.path.join(tmp, f's{i:02d}.mp4')
        shot_clip(src, p, d)
        start = sum(durs) - (xf * (len(durs) - 1) if xf > 0 else 0)
        for fx in s.get('sfx', []):
            sfx.append((os.path.join(ROOT, 'assets/sfx', fx['file']),
                        start + fx.get('at', 0), fx.get('vol', 0.8)))
        parts.append(p); durs.append(d)

    if m.get('end_card'):
        p = os.path.join(tmp, 'end.mp4')
        lines = [(t, sz, G if i == 0 else C) for i, (t, sz) in enumerate(m['end_card']['lines'])]
        card_clip(p, lines, m['end_card'].get('dur', 4))
        parts.append(p); durs.append(m['end_card'].get('dur', 4))

    if len(parts) < 2:
        sys.exit('need at least two parts')

    # video: cross-fade chain, or hard concat when crossfade is 0, then copyright overlay
    ins, fc = [], []
    for p in parts:
        ins += ['-i', p]
    if xf > 0:
        last, off = '[0:v]', 0.0
        tr = m.get('transition', 'fade')
        for i in range(1, len(parts)):
            off += durs[i - 1] - xf
            fc.append(f'{last}[{i}:v]xfade=transition={tr}:duration={xf}:offset={off:.3f}[v{i}]')
            last = f'[v{i}]'
        total = sum(durs) - xf * (len(durs) - 1)
    else:
        fc.append(''.join(f'[{i}:v]' for i in range(len(parts)))
                  + f'concat=n={len(parts)}:v=1:a=0[vcat]')
        last = '[vcat]'
        total = sum(durs)
    cr = os.path.join(tmp, 'cr.png')
    text_png(cr, [(COPYRIGHT, 30, (235, 225, 200, 200))], bg=(0, 0, 0, 0), size=(W, 120))
    ins += ['-i', cr]
    fc.append(f'{last}[{len(parts)}:v]overlay=0:H-150[vout]')

    # audio: optional ambience bed, voiceover lines, timed sfx
    a_in, a_lab = [], []
    k = len(parts) + 1
    for bed in m.get('ambience', []):
        a_in += ['-stream_loop', '-1', '-i', os.path.join(ROOT, 'assets/sfx', bed['file'])]
        fc.append(f'[{k}:a]atrim=0:{total:.3f},volume={bed.get("vol", 0.35)},'
                  f'afade=in:0:1,afade=out:st={total-1.5:.3f}:d=1.5[a{k}]')
        a_lab.append(f'[a{k}]'); k += 1
    for vo in m.get('voiceover', []):
        a_in += ['-i', rel(vo['file'])]
        ms = int(vo['at'] * 1000)
        fc.append(f'[{k}:a]volume={vo.get("vol", 1.0)},adelay={ms}|{ms}[a{k}]')
        a_lab.append(f'[a{k}]'); k += 1
    for f, at, vol in sfx:
        a_in += ['-i', f]
        ms = int(at * 1000)
        fc.append(f'[{k}:a]volume={vol},adelay={ms}|{ms}[a{k}]')
        a_lab.append(f'[a{k}]'); k += 1
    maps = ['-map', '[vout]']
    if a_lab:
        fc.append(''.join(a_lab) + f'amix=inputs={len(a_lab)}:normalize=0:duration=longest,'
                  f'atrim=0:{total:.3f},loudnorm=I=-14:TP=-1.5[aout]')
        maps += ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']

    out = rel(m.get('output', 'out.mp4'))
    run(['ffmpeg', '-y', *ins, *a_in, '-filter_complex', ';'.join(fc), *maps,
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
         '-r', str(FPS), '-movflags', '+faststart', '-t', f'{total:.3f}', out])
    print(f'wrote {out}  ({total:.1f}s, {len(parts)} parts)')


if __name__ == '__main__':
    main(sys.argv[1])
