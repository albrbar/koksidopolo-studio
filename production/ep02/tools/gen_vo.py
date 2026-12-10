# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
# Piper narration for ep02: python3 production/ep02/tools/gen_vo.py production/ep02 <ar_JO-kareem-medium.onnx>
import json, os, subprocess, wave, sys
ep = sys.argv[1]; model = sys.argv[2]
sc = json.load(open(os.path.join(ep, 'agent1_script.json')))
os.makedirs(os.path.join(ep, 'vo'), exist_ok=True)
# speaker -> (length_scale, pitch factor) : one Piper voice, differentiated by pace and pitch
STYLE = {'narrator': (0.82, 1.0), 'hero': (0.8, 0.92), 'iskender': (0.82, 0.85)}
man = []
for ln in sc['lines']:
    sid, spk = ln['shot'], ln['speaker']
    ls, pf = STYLE.get(spk, (1.0, 1.0))
    raw = os.path.join(ep, 'vo', f'{sid}_raw.wav')
    subprocess.run(['python3', '-m', 'piper', '-m', model, '-f', raw, '--length-scale', str(ls)],
                   input=ln['text_diacritized'].encode(), check=True, capture_output=True)
    out = os.path.join(ep, 'vo', f'{sid}.wav')
    af = f'asetrate=22050*{pf},aresample=48000,atempo={1/pf:.4f},' if pf != 1.0 else 'aresample=48000,'
    af += 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=1.08,highpass=f=80,acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ac', '1', '-ar', '48000', out], check=True)
    with wave.open(out) as w: secs = round(w.getnframes() / w.getframerate(), 2)
    man.append({'shot': sid, 'speaker': spk, 'seconds': secs, 'est_seconds': ln.get('est_seconds')})
    print(sid, spk, secs, 'est', ln.get('est_seconds'))
json.dump(man, open(os.path.join(ep, 'vo', 'vo_manifest.json'), 'w'), ensure_ascii=False, indent=1)
