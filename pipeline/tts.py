#!/usr/bin/env python3
# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""Character voice pipeline: Piper (ar_JO-kareem) + ffmpeg timbre design.

    synth(text_diacritized, speaker, out_wav, max_seconds=4.4) -> dict
    CLI: python3 pipeline/tts.py script.json outdir
         script.json = {"lines": [{"shot", "speaker", "text_diacritized"}, ...]}
         -> outdir/{shot}.wav + outdir/vo_manifest.json [{shot, file, seconds}]

Output spec: 48 kHz stereo PCM wav, -16 LUFS integrated, true peak <= -1.5 dBTP,
80 ms fade-in/out. Over-long lines are sped up with atempo (max 1.15).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

PIPER = os.environ.get("PIPER_BIN") or shutil.which("piper") or "/usr/local/bin/piper"
VOICE_DIR = os.environ.get(
    "PIPER_VOICE_DIR",
    "/tmp/claude-0/-home-user/0f1bc5fd-070c-5eaa-8baa-cc886a68584b/scratchpad/piper",
)
MODELS = {
    "medium": "ar_JO-kareem-medium.onnx",
    "low": "ar_JO-kareem-low.onnx",
}

TARGET_LUFS = -16.0
TARGET_TP = -1.5
SR = 48000
FADE = 0.08
MAX_TEMPO = 1.15

# Voice presets. pitch in semitones (kept within +-3). "fx" is an ffmpeg filter
# chain applied after pitch shifting, at 48 kHz mono.
PRESETS = {
    # deep, slow, warm, light hall reverb (documentary-epic)
    "narrator": {
        "model": "medium",
        "length_scale": 1.12, "noise_scale": 0.55, "noise_w": 0.70,
        "pitch": -2.5,
        "fx": ("highpass=f=60,"
               "equalizer=f=140:t=q:w=0.9:g=3.5,"
               "equalizer=f=3200:t=q:w=1.2:g=-1.5,"
               "lowpass=f=11000,"
               "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=200:makeup=2,"
               "aecho=0.85:0.75:70|130|210|300:0.20|0.14|0.09|0.05"),
    },
    # young, slightly higher, energetic, dry
    "hero": {
        "model": "medium",
        "length_scale": 0.92, "noise_scale": 0.70, "noise_w": 0.85,
        "pitch": 1.5,
        "fx": ("highpass=f=110,"
               "equalizer=f=250:t=q:w=1.0:g=-2,"
               "equalizer=f=3500:t=q:w=1.0:g=3,"
               "equalizer=f=8000:t=q:w=1.0:g=1.5,"
               "acompressor=threshold=-18dB:ratio=3:attack=5:release=80:makeup=2"),
    },
    # gruff, lower, rough (saturation + compression), slight outdoor slap echo
    "aruj": {
        "model": "medium",
        "length_scale": 1.0, "noise_scale": 0.80, "noise_w": 0.90,
        "pitch": -3.0,
        "fx": ("highpass=f=70,"
               "equalizer=f=180:t=q:w=1.0:g=2.5,"
               "equalizer=f=900:t=q:w=1.2:g=3,"
               "volume=6dB,asoftclip=type=tanh,volume=-4dB,"
               "acompressor=threshold=-22dB:ratio=6:attack=3:release=60:makeup=3,"
               "lowpass=f=7000,"
               "aecho=0.9:0.6:240|420:0.16|0.07"),
    },
    # hard, barking sea captain (ep02): mid-low, fast, nasal grit, wind-swept slap
    "iskender": {
        "model": "medium",
        "length_scale": 0.95, "noise_scale": 0.75, "noise_w": 0.85,
        "pitch": -2.0,
        "fx": ("highpass=f=90,"
               "equalizer=f=1200:t=q:w=1.0:g=4,"
               "equalizer=f=300:t=q:w=1.0:g=-1.5,"
               "volume=4dB,asoftclip=type=tanh,volume=-3dB,"
               "acompressor=threshold=-20dB:ratio=5:attack=4:release=70:makeup=2.5,"
               "lowpass=f=8000,"
               "aecho=0.9:0.55:160:0.12"),
    },
    # calm, authoritative, lower-mid, slight room
    "hayreddin": {
        "model": "medium",
        "length_scale": 1.06, "noise_scale": 0.50, "noise_w": 0.60,
        "pitch": -1.5,
        "fx": ("highpass=f=70,"
               "equalizer=f=280:t=q:w=1.0:g=2,"
               "equalizer=f=2500:t=q:w=1.5:g=-1,"
               "acompressor=threshold=-20dB:ratio=2:attack=20:release=250:makeup=1.5,"
               "aecho=0.9:0.85:22|41|63:0.18|0.11|0.06"),
    },
}


def _run(cmd, inp=None):
    r = subprocess.run(cmd, input=inp, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd[:3])}...\n{r.stderr.decode(errors='replace')[-1500:]}")
    return r


def duration(path):
    r = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
              "-of", "default=nw=1:nk=1", path])
    return float(r.stdout.decode().strip())


def measure(path):
    """Return {seconds, lufs, true_peak, sample_peak, clipped} for a file."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-16:TP=-1.5:print_format=json,astats=measure_overall=Peak_level:measure_perchannel=none",
                        "-f", "null", "-"], capture_output=True)
    err = r.stderr.decode(errors="replace")
    js = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    m = re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", err)
    sp = float(m[-1]) if m and m[-1] != "-inf" else -120.0
    return {"seconds": round(duration(path), 3),
            "lufs": float(js["input_i"]), "true_peak": float(js["input_tp"]),
            "sample_peak": sp, "clipped": sp >= -0.01}


def _pitch_filter(semitones):
    semitones = max(-3.0, min(3.0, semitones))
    ratio = 2 ** (semitones / 12.0)
    # rubberband keeps duration and preserves formants better; fallback asetrate+atempo
    if _has_filter("rubberband"):
        return f"rubberband=pitch={ratio:.5f}:pitchq=quality:formant=shifted:transients=smooth"
    return f"asetrate={SR}*{ratio:.5f},aresample={SR},atempo={1/ratio:.5f}"


_FILTERS = None


def _has_filter(name):
    global _FILTERS
    if _FILTERS is None:
        _FILTERS = _run(["ffmpeg", "-hide_banner", "-filters"]).stdout.decode()
    return re.search(rf"\s{name}\s", _FILTERS) is not None


def synth(text_diacritized, speaker, out_wav, max_seconds=4.4, model=None):
    """Render one line. Returns dict with seconds, tempo, over_max and measurements."""
    if speaker not in PRESETS:
        raise ValueError(f"unknown speaker {speaker!r}; use one of {sorted(PRESETS)}")
    p = PRESETS[speaker]
    model_path = os.path.join(VOICE_DIR, MODELS[model or p["model"]])
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)) or ".", exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="tts_") as td:
        raw = os.path.join(td, "raw.wav")
        _run([PIPER, "-m", model_path, "-f", raw,
              "--length-scale", str(p["length_scale"]),
              "--noise-scale", str(p["noise_scale"]),
              "--noise-w", str(p["noise_w"]),
              "--sentence-silence", "0.0"],
             inp=text_diacritized.strip().encode("utf-8"))

        # 1) timbre: trim edge silence, resample to 48k, pitch, character FX
        voiced = os.path.join(td, "voiced.wav")
        trim = ("silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.03,"
                "areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse")
        chain = f"{trim},aresample={SR},{_pitch_filter(p['pitch'])},{p['fx']}"
        _run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", chain,
              "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", voiced])

        # 2) timing fit
        d0 = duration(voiced)
        tempo = 1.0
        if max_seconds and d0 > max_seconds:
            tempo = min(MAX_TEMPO, d0 / max_seconds)
        fitted = os.path.join(td, "fitted.wav")
        d1 = d0 / tempo
        fade_out_start = max(0.0, d1 - FADE)
        _run(["ffmpeg", "-y", "-v", "error", "-i", voiced, "-af",
              (f"atempo={tempo:.5f}," if tempo != 1.0 else "") +
              f"afade=t=in:d={FADE},afade=t=out:st={fade_out_start:.4f}:d={FADE}",
              "-c:a", "pcm_f32le", fitted])

        # 3) loudness: gain to -16 LUFS, then oversampled limiter for true peak
        gain = TARGET_LUFS - measure(fitted)["lufs"]
        limit = 10 ** ((TARGET_TP - 0.6) / 20)  # margin for intersample peaks
        for _ in range(3):
            _run(["ffmpeg", "-y", "-v", "error", "-i", fitted, "-af",
                  f"volume={gain:.3f}dB,aresample=192000,"
                  f"alimiter=limit={limit:.5f}:attack=1:release=40:level=disabled,"
                  f"aresample={SR}",
                  "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", out_wav])
            m = measure(out_wav)
            if abs(m["lufs"] - TARGET_LUFS) <= 0.3 and m["true_peak"] <= TARGET_TP:
                break
            gain += TARGET_LUFS - m["lufs"]
            if m["true_peak"] > TARGET_TP:
                limit *= 10 ** ((TARGET_TP - m["true_peak"] - 0.2) / 20)

    res = {"speaker": speaker, "model": model or p["model"], "tempo": round(tempo, 3),
           "raw_seconds": round(d0, 3), "over_max": bool(max_seconds and m["seconds"] > max_seconds + 1e-3)}
    res.update(m)
    if res["over_max"]:
        print(f"WARNING: {out_wav} is {m['seconds']:.2f}s > max {max_seconds}s even at atempo {MAX_TEMPO}",
              file=sys.stderr)
    return res


def main(argv):
    if len(argv) != 3:
        print("usage: python3 pipeline/tts.py script.json outdir", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        script = json.load(f)
    outdir = argv[2]
    os.makedirs(outdir, exist_ok=True)
    manifest, over = [], []
    for ln in script["lines"]:
        shot = str(ln["shot"])
        out = os.path.join(outdir, f"{shot}.wav")
        r = synth(ln["text_diacritized"], ln["speaker"], out, ln.get("max_seconds", 4.4))
        manifest.append({"shot": ln["shot"], "file": f"{shot}.wav", "seconds": r["seconds"]})
        if r["over_max"]:
            over.append(shot)
        print(f"{shot}: {ln['speaker']} {r['seconds']:.2f}s {r['lufs']:.1f} LUFS "
              f"TP {r['true_peak']:.1f} tempo {r['tempo']}")
    with open(os.path.join(outdir, "vo_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    if over:
        print(f"OVER MAX: {', '.join(over)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
