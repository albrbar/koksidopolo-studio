#!/usr/bin/env python3
"""Assemble episode 1 from the team's outputs.

All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar

Inputs (production/ep01/):
  agent1_script.json   lines, captions, cards          (screenwriter)
  vo/S#.wav            voiced lines                    (voice director, pipeline/tts.py)
  agent2_sound_bed.wav 60 s ambience + music + sfx     (sound designer)
  agent3_fx.json       grade / light / shake per shot  (VFX)
  frames/S#.jpg        9:16 masters                    (cinematographer)
  anim/S#.mp4          2.5D parallax clips, optional   (animation creator)
Usage: python3 production/ep01/assemble.py [out.mp4]
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
import fx                                        # noqa: E402
from episode import text_png, card_over_clip, run, W, H, FPS, COPYRIGHT  # noqa: E402

P = lambda *a: os.path.join(HERE, *a)
SPK = {'hero': 'كوكسيدوبولو', 'aruj': 'عروج', 'hayreddin': 'خضر (بربروس)'}  # 1510: Hizir, not yet 'Khayr al-Din'; never Qaraman
SHOT = 5.0


def main(out):
    script = json.load(open(P('agent1_script.json')))
    fxs = {s['id']: s for s in json.load(open(P('agent3_fx.json')))['shots']}
    frames = {s['id']: s for s in json.load(open(P('agent4_frames.json')))['shots']}
    anime = {}
    if os.path.exists(P('agent7_anime.json')):
        for ov in json.load(open(P('agent7_anime.json')))['overlays']:
            anime.setdefault(ov['shot'], []).append(ov)
    tmp = tempfile.mkdtemp(prefix='ep01_')
    G, C = (214, 180, 110), (240, 228, 200)

    parts = []
    # v5 (2026-12-10): no black open card. 0-2.5 s fleet off Tripoli, 2.5-5 s defence council, both moving
    # from frame 0; title + U2 disclaimer sit in a dark band at the top.
    oc = os.path.join(tmp, 'open.mp4')
    sizes = [64, 44, 32, 26]
    oc_lines = []
    for t in script['open_card']:
        oc_lines += [x.strip() for x in t.split('،')] if len(t) > 45 else [t]
    title = os.path.join(tmp, 'open_title.png')
    text_png(title, [(t, sizes[min(i, 3)], (232, 200, 130, 255) if i == 0 else (240, 228, 200, 255))
                     for i, t in enumerate(oc_lines)], bg=(0, 0, 0, 120), size=(W, 420))
    halves = []
    for j, (fid, mv) in enumerate((('OPEN_A', 'push_in'), ('OPEN_B', 'pan_right'))):
        hv = os.path.join(tmp, f'open_{j}.mp4')
        vf = fx.build_still_vf(int(2.5 * FPS), W, H, FPS, mv, (0.5, 0.45), (), None)
        run(['ffmpeg', '-y', '-loop', '1', '-framerate', str(FPS), '-i', P('frames', f'{fid}.jpg'), '-vf', vf,
             '-t', '2.5', '-an', '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '18', hv])
        halves.append(hv)
    run(['ffmpeg', '-y', '-i', halves[0], '-i', halves[1], '-loop', '1', '-i', title, '-filter_complex',
         '[0:v][1:v]concat=n=2:v=1:a=0[c];[c][2:v]overlay=0:150:shortest=1,format=yuv420p[v]', '-map', '[v]',
         '-t', '5', '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', oc])
    parts.append(oc)

    used = []
    for i in range(1, 11):
        sid = f'S{i}'
        f = fxs[sid]
        o = os.path.join(tmp, f'{sid}.mp4')
        anim = P('anim', f'{sid}.mp4')
        if os.path.exists(anim) and not os.environ.get('NO_ANIM'):
            eff = [e for e in (f.get('effects') or []) if not (isinstance(e, dict) and e.get('type') == 'shake')]
            vf = fx.build_video_vf(W, H, FPS, eff, f.get('grade'), SHOT)
            src = ['-i', anim]
            used.append(f'{sid}:parallax')
        else:
            fc_ = frames[sid].get('face_center_norm', f.get('focus', [0.5, 0.4]))
            vf = fx.build_still_vf(int(SHOT * FPS), W, H, FPS, f['motion'], tuple(fc_),
                                   f.get('effects'), f.get('grade'))
            src = ['-loop', '1', '-framerate', str(FPS), '-i', P('frames', f'{sid}.jpg')]
            used.append(f'{sid}:still')
        # anime director overlays (agent 7)
        g, xin = f'[0:v]{vf}', []
        for ov in anime.get(sid, []):
            if ov['type'] == 'impact':
                g += ',' + ov['ffmpeg_filter_shot_local']
        g += '[b0]'; lab, j = '[b0]', 1
        for ov in anime.get(sid, []):
            a, b = ov['start_in_shot_s'], ov['end_in_shot_s']
            if ov['type'] == 'name_card':
                xin += ['-loop', '1', '-framerate', str(FPS), '-i', os.path.join(ROOT, ov['asset'])]
                g += (f";[{j}:v]format=rgba,fade=in:st={a}:d=0.2:alpha=1,fade=out:st={b - 0.25}:d=0.25:alpha=1[n{j}]"
                      f";{lab}[n{j}]overlay=0:0:enable='between(t,{a},{b})'[b{j}]")
            elif ov['type'] == 'speed_lines':
                xin += ['-stream_loop', '-1', '-framerate', str(FPS), '-i', os.path.join(ROOT, ov['asset'])]
                g += f";{lab}[{j}:v]overlay=0:0:enable='between(t,{a},{b})'[b{j}]"
            else:
                continue
            lab, j = f'[b{j}]', j + 1
        run(['ffmpeg', '-y', *src, *xin, '-filter_complex', g, '-map', lab, '-t', str(SHOT), '-an',
             '-r', str(FPS), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', o])
        parts.append(o)

    ec = os.path.join(tmp, 'end.mp4')
    card_over_clip(ec, [(t, 60 if i == 0 else 44, G if i == 0 else C) for i, t in enumerate(script['end_card'])], 5,
                   P('frames', 'S10.jpg'))   # v5: no black end card
    parts.append(ec)
    total = 5 + 10 * SHOT + 5

    # captions + copyright overlays
    ins, fc = [], []
    for p in parts:
        ins += ['-i', p]
    fc.append(''.join(f'[{i}:v]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[v0]')
    k, last = len(parts), '[v0]'
    for i, ln in enumerate(script['lines']):
        cap = ln['text'] if ln['speaker'] == 'narrator' else f"{SPK[ln['speaker']]}: {ln['text']}"   # v5: = spoken line
        png = os.path.join(tmp, f'cap{i}.png')
        text_png(png, [(cap, 50, (255, 244, 220, 255) if ln['speaker'] == 'narrator' else (255, 214, 120, 255))],
                 bg=(0, 0, 0, 0), size=(W, 200), bottom=True)
        a, b = 5 + i * SHOT + 0.2, 5 + (i + 1) * SHOT - 0.15
        ins += ['-i', png]
        fc.append(f"{last}[{k}:v]overlay=0:H-400:enable='between(t,{a},{b})'[v{k}]")
        last, k = f'[v{k}]', k + 1
    cr = os.path.join(tmp, 'cr.png')
    text_png(cr, [(COPYRIGHT, 30, (235, 225, 200, 200))], bg=(0, 0, 0, 0), size=(W, 120))
    ins += ['-i', cr]
    fc.append(f'{last}[{k}:v]overlay=0:H-150[vout]')
    k += 1

    # audio: VO chain (no overlaps) + bed ducked under VO
    novo = not os.path.exists(P('vo', 'vo_manifest.json'))   # v5 preview: no narration stems available
    if novo:
        ain = ['-i', P('agent2_sound_bed.wav')]
        fc.append(f'[{k}:a]atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
        timing = 'NO_VO'
    else:
        vo = json.load(open(P('vo', 'vo_manifest.json')))
        secs = {v['shot']: v['seconds'] for v in vo}
        ain, labs, prev_end, timing = [], [], 0.0, []
        for i in range(1, 11):
            sid = f'S{i}'
            st = max(5 + (i - 1) * SHOT + 0.15, prev_end + 0.12)
            prev_end = st + secs[sid]
            timing.append((sid, round(st, 2), round(prev_end, 2)))
            ain += ['-i', P('vo', f'{sid}.wav')]
            ms = int(st * 1000)
            fc.append(f'[{k}:a]adelay={ms}|{ms},apad[vo{i}]')
            labs.append(f'[vo{i}]'); k += 1
        fc.append(''.join(labs) + f'amix=inputs={len(labs)}:normalize=0:duration=longest,'
                  f'atrim=0:{total},asplit[vom][vosc]')
        ain += ['-i', P('agent2_sound_bed.wav')]
        fc.append(f'[{k}:a]atrim=0:{total}[bed]')
        fc.append('[bed][vosc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350:makeup=1[bedd]')
        fc.append(f'[bedd][vom]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')

    run(['ffmpeg', '-y', *ins, *ain, '-filter_complex', ';'.join(fc),
         '-map', '[vout]', '-map', '[aout]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
         '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
         '-movflags', '+faststart', '-t', f'{total:.3f}', out])
    print('wrote', out, used, timing)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else P('ep01-bidayat-v5.mp4'))
