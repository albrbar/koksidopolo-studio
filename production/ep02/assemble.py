#!/usr/bin/env python3
"""Assemble episode 2 (viral cut): cold-open hook, word-by-word captions,
punch-in zooms, name card, cliffhanger end card.

All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar

Inputs (production/ep02/): shotlist.json, agent1_script.json, vo/<id>.wav (+vo_manifest.json),
agent2_sound_bed.wav, agent3_fx.json, agent4_frames.json, anim/<id>.mp4 (or frames/<id>.jpg).
Usage: python3 production/ep02/assemble.py [out.mp4]
"""
import json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import fx, anime                                                     # noqa: E402
from episode import text_png, card_over_clip, run, W, H, FPS, COPYRIGHT  # noqa: E402

P = lambda *a: os.path.join(HERE, *a)
SPK = {'hero': 'كوكسيدوبولو', 'aruj': 'عروج', 'iskender': 'سْكَنْدَر', 'hayreddin': 'خير الدين'}  # Scander != Iskender Reis [VERIFY]
PUNCH = {'S3', 'S6'}          # punch-in zoom + whoosh moments
NC_COLORS = ('#1f5f8b', '#8b1f1f')


def still_motion(desc):
    """Map a parallax move description (agent3_fx) to a still-image move for the frames/ fallback."""
    d = desc.lower()
    if d in fx.MOTIONS:
        return d
    for key, m in (('dolly_out', 'pull_out'), ('orbit_left', 'pan_left'), ('orbit_right', 'pan_right'),
                   ('crane_up', 'pan_up'), ('dolly_in fast', 'push_in_fast'), ('dolly_in', 'push_in')):
        if key in d:
            return m
    return 'push_in'


def namecards(sc):
    """Name cards come from agent1_script.json (single source of truth), 'name — subtitle'."""
    out = {}
    for i, (sid, txt) in enumerate(sc.get('name_cards', {}).items()):
        nm, _, sub = txt.partition(' — ')
        out[sid] = (nm.strip(), sub.strip(), NC_COLORS[i % len(NC_COLORS)])
    return out


def main(out):
    sl = json.load(open(P('shotlist.json')))
    sc = json.load(open(P('agent1_script.json')))
    NAMECARDS = namecards(sc)
    fxs = {s['id']: s for s in json.load(open(P('agent3_fx.json')))['shots']}
    frames = {s['id']: s for s in json.load(open(P('agent4_frames.json')))['shots']}
    tl = sl['timeline']
    ids = [s['id'] for s in sl['shots']]
    tmp = tempfile.mkdtemp(prefix='ep02_')
    G, C = (214, 180, 110), (240, 228, 200)

    # ---- per-shot clips
    parts = []
    for sid in ids:
        a, b = tl[sid]; dur = b - a
        f = fxs.get(sid, {})
        o = os.path.join(tmp, f'{sid}.mp4')
        anim_p = P('anim', f'{sid}.mp4')
        if os.path.exists(anim_p):
            vf = fx.build_video_vf(W, H, FPS, f.get('effects'), f.get('grade'), dur)
            src = ['-i', anim_p]
        else:
            fc_ = frames.get(sid, {}).get('face_center_norm', [0.5, 0.4])
            vf = fx.build_still_vf(int(dur * FPS), W, H, FPS, still_motion(f.get('motion', 'push_in')), tuple(fc_),
                                   f.get('effects'), f.get('grade'))
            src = ['-loop', '1', '-framerate', str(FPS), '-i', P('frames', f'{sid}.jpg')]
        g = f'[0:v]{vf},tpad=stop_mode=clone:stop_duration=0.2'
        if sid in PUNCH:   # 0.45 s punch-in that settles back
            z = "(1+0.14*max(0\\,1-t/0.45))"
            g += (f",scale=w='trunc({W}*{z}/2)*2':h='trunc({H}*{z}/2)*2':eval=frame,"
                  f"crop={W}:{H}")
        g += '[b0]'; lab = '[b0]'; xin = []
        if sid in NAMECARDS:
            nm, sub, col = NAMECARDS[sid]
            fc_ = frames.get(sid, {}).get('face_center_norm', [0.5, 0.3])
            # v4 (2026-12-10): card in the upper band, on the subject's side, away from the painting's centre;
            # it appears after the title overlay has faded (title ends at 4.0 s global).
            yc = 300
            png = os.path.join(tmp, f'name_{sid}.png')
            anime.name_card(nm, sub, png, band_color=col, y_center=yc, side='right')
            xin += ['-loop', '1', '-framerate', str(FPS), '-i', png]
            g += (f";[1:v]format=rgba,fade=in:st=1.15:d=0.2:alpha=1,fade=out:st=4.2:d=0.25:alpha=1[n1]"
                  f";{lab}[n1]overlay=0:0:enable='between(t,1.15,4.45)'[b1]")
            lab = '[b1]'
        run(['ffmpeg', '-y', *src, *xin, '-filter_complex', g, '-map', lab, '-t', str(dur), '-an',
             '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', o])
        parts.append(o)

    end_a, end_b = tl['END']
    ec = os.path.join(tmp, 'end.mp4')
    # v4: no black end card; text over the blurred last painting
    card_over_clip(ec, [(t, 60 if i == 0 else 44, G if i == 0 else C) for i, t in enumerate(sc['end_card'])],
                   end_b - end_a, P('frames', f'{ids[-1]}.jpg'))
    parts.append(ec)
    total = end_b

    # ---- overlays: hook text, title + disclaimer, word-by-word captions, copyright
    ins, fc = [], []
    for p in parts:
        ins += ['-i', p]
    for i in range(len(parts)):
        fc.append(f'[{i}:v]setsar=1,fps=30,format=yuv420p[c{i}]')
    fc.append(''.join(f'[c{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[v0]')
    k, last = len(parts), '[v0]'

    def ov(png, y, a, b, fade=False):
        nonlocal k, last
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', f'{b + 0.2:.3f}', '-i', png])
        src = f'[{k}:v]'
        if fade:
            fc.append(f"[{k}:v]format=rgba,fade=out:st={b - 0.3}:d=0.3:alpha=1[o{k}]"); src = f'[o{k}]'
        fc.append(f"{last}{src}overlay=0:{y}:enable='between(t,{a},{b})':shortest=0:eof_action=pass[v{k}]")
        last, k = f'[v{k}]', k + 1

    h0, h1 = tl['H']
    hook = os.path.join(tmp, 'hook.png')
    text_png(hook, [(sc['hook_text'], 84, (255, 236, 160, 255))], bg=(0, 0, 0, 0), size=(W, 260), bottom=True)
    ov(hook, 760, 0.0, h1 - 0.05)
    title = os.path.join(tmp, 'title.png')
    tl_lines = [(t, 40 if i == 0 else 32, (232, 200, 130, 255) if i == 0 else (240, 228, 200, 255))
                for i, t in enumerate(sc['title_overlay'])]
    disc = sc.get('disclaimer', '')
    tl_lines += [(x.strip(), 22, (235, 225, 200, 230)) for x in disc.split('،')]
    text_png(title, tl_lines, bg=(0, 0, 0, 110), size=(W, 300))
    ov(title, 90, 0.0, 4.0, fade=True)   # Gemini 2026-12-09: title card off at 4.0 s

    vo = {v['shot']: v['seconds'] for v in json.load(open(P('vo', 'vo_manifest.json')))}
    starts, prev_end = {}, 0.0
    for ln in sc['lines']:
        sid = ln['shot']
        st = max(tl[sid][0] + (0.15 if sid != 'H' else 0.25), prev_end + 0.1)
        starts[sid] = st
        prev_end = st + vo[sid]
    for ln in sc['lines']:
        sid = ln['shot']
        words = ln['text'].split()   # v4: on-screen text = spoken line, word for word (director rule: 100% match)
        if sid == 'H':
            continue                                   # hook text already on screen
        tag = '' if ln['speaker'] == 'narrator' else SPK.get(ln['speaker'], '') + ': '
        col = (255, 244, 220, 255) if ln['speaker'] == 'narrator' else (255, 214, 120, 255)
        st, en = starts[sid], starts[sid] + vo[sid]
        shot_end = tl[sid][1] - 0.1
        step = max((en - st) / len(words), 0.12)
        for j in range(1, len(words) + 1):
            png = os.path.join(tmp, f'cap_{sid}_{j}.png')
            text_png(png, [(tag + ' '.join(words[:j]), 54, col)], bg=(0, 0, 0, 0), size=(W, 200), bottom=True)
            a = st + (j - 1) * step
            b = (st + j * step) if j < len(words) else max(shot_end, en)
            ov(png, H - 410, round(a, 3), round(b, 3))
    cr = os.path.join(tmp, 'cr.png')
    text_png(cr, [(COPYRIGHT, 30, (235, 225, 200, 200))], bg=(0, 0, 0, 0), size=(W, 120))
    ov(cr, H - 150, 0, total)
    fc[-1] = fc[-1].replace(f'[v{k - 1}]', '[vout]')

    # ---- audio: VO + ducked bed
    ain, labs = [], []
    for ln in sc['lines']:
        sid = ln['shot']
        ain += ['-i', P('vo', f'{sid}.wav')]
        ms = int(starts[sid] * 1000)
        fc.append(f'[{k}:a]adelay={ms}|{ms},apad[a{k}]'); labs.append(f'[a{k}]'); k += 1
    fc.append(''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=longest,atrim=0:{total},asplit[vom][vosc]')
    ain += ['-i', P('agent2_sound_bed.wav')]
    fc.append(f'[{k}:a]atrim=0:{total}[bed]')
    fc.append('[bed][vosc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350:makeup=1[bedd]')
    fc.append('[bedd][vom]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')

    script = os.path.join(tmp, 'fc.txt')
    open(script, 'w').write(';\n'.join(fc))
    run(['ffmpeg', '-y', *ins, *ain, '-filter_complex_script', script,
         '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
         '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
         '-movflags', '+faststart', '-t', f'{total:.3f}', out])
    print('wrote', out, {s: round(t, 2) for s, t in starts.items()})


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else P('ep02-zuwara-v2.mp4'))
