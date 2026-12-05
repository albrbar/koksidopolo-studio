# Agent 6 — Image Engine & Animation Creator — EP01 report

جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار

## 1. Environment
- 4 CPU, 15 GB RAM, no GPU. torch 2.15 (CPU), onnxruntime 1.29, transformers 5.25, OpenCV 5.1, numpy 2.5, ffmpeg present. `gradio_client` not installed.
- huggingface.co model downloads work through the proxy (anonymous).
- **Route chosen:** `depth-anything/Depth-Anything-V2-Small-hf` (Apache-2.0, 99 MB, 25M params) via transformers on CPU. Weights are in the session scratchpad (not in the project), so you would have to download them again to recompute depth.

## 2. Depth maps
- `production/ep01/anim/depth/S1..S10.png`: 16-bit, 432x768, near = white. Each map is normalised to its own 1st–99th percentile.
- Time: about 4 s per image, **62 s total** including model load.
- I checked all 10 side by side. Figures, rails, boats and flags separate cleanly from sky and sea.
- S6 is a blurred-fill composite. The script overrides its depth outside the sharp plate band (y 0.217–0.683) to flat "far", so the blurred bands don't warp.

## 3. Pipeline — `pipeline/parallax.py`
`animate(master_jpg, depth_png, out_mp4, seconds=5, fps=30, W=1080, H=1920, move=dolly_in|orbit_left|orbit_right|crane_up, strength, focus, shake, sky, water, face, depth_override)`

How it works:
- **Warp:** backward warp with 3 fixed-point depth iterations. The depth map is dilated and blurred first, so gaps where the background is uncovered are filled by a soft stretch of the background, with no holes or tears.
- **Borders:** an overscan zoom keeps frame edges out of view. `BORDER_REFLECT` is a backstop.
- **Resampling:** the master is first downscaled to 1.25x the output size with area filtering, then sampled with bicubic remap. This avoids aliasing without any upscaling.
- **Easing:** half linear, half cosine, so motion is smooth at 30 fps without frame interpolation.
- **Encoding:** frames are piped straight to ffmpeg (libx264, crf 18, yuv420p, `-an`, faststart, copyright in the file metadata).
- **Ambient motion (task 4):**
  - Sky and smoke: a scrolling noise displacement plus a slow drift, applied only to far depth in a top band.
  - Water: a sinusoidal shimmer modulated by noise, applied only in a sea band at far/mid depth.
  - Faces: excluded by a feathered ellipse taken from the face centers in `agent4_frames.json`.
- **Storm jitter:** optional shake made from summed sines (S6–S9).
- **Commands:** `python3 pipeline/parallax.py --all` renders everything; `--shot S7 --preview` renders one shot at half resolution.

**QA fix:** the first S7 test had the near-layer zoom scaled by distance from the focus. That produced about 80 px of "rubber" stretch in the sea between the rail balusters. I capped depth parallax at 16·strength px for dolly moves and about 0.022·W·strength for orbits. After the fix the full-resolution crops of S7, S8 and S9 show no tearing or smearing.

## 4. Chosen moves (`production/ep01/anim/S#.mp4`)
| Shot | Move | Strength | Extras | Render time |
|---|---|---|---|---|
| S1 | dolly_in | 0.9 | smoke drift in doorway | 21.8 s |
| S2 | orbit_left | 0.7 (soft upscale, gentle) | sky + sea shimmer | 24.3 s |
| S3 hero | dolly_in | 1.1 | sky | 21.5 s |
| S4 | orbit_right | 1.0 | sky + sea shimmer | 30.0 s |
| S5 | orbit_right | 0.8 (soft upscale) | sea shimmer | 30.6 s |
| S6 storm | dolly_in | 1.6 | shake 3 px, sea + sky, depth override | 34.3 s |
| S7 hero attack | dolly_in | 1.8 | shake 3.5 px, storm sky + sea | 35.3 s |
| S8 melee | orbit_left | 1.6 | shake 3 px, sky | 32.2 s |
| S9 victory | crane_up | 1.3 | shake 1.5 px, smoke/flag sky | 25.0 s |
| S10 hero | orbit_right | 0.9 | sky + sea shimmer | 30.9 s |

- Total render: **4 min 46 s wall** (about 7.6 CPU-min).
- Total compute including depth: **about 6 min wall**.
- **ffprobe:** every shot is h264, 1080x1920, yuv420p, 30/1 fps, 150 frames, **5.000 s**, video stream only.
- **Contact sheet:** `production/ep01/anim/contact.jpg` (first/mid/last frame of each shot). I viewed it and found no edge or tear artifacts.
- These clips are clean plates with no grade. Agent 3's grade, grain and flicker (`pipeline/fx.py`) can be layered on top.

## 5. Free route to regenerate S7 with the hero's face
**What I tried (one attempt):**
- The HF Hub API is reachable. The face-identity Spaces `TencentARC/PhotoMaker-V2` (Apache-2.0), `multimodalart/Ip-Adapter-FaceID` (MIT) and `yanze/PuLID-FLUX` (Apache-2.0) report RUNNING on zero-a10g. `InstantX/InstantID` returned no status.
- **But the proxy refuses `*.hf.space` (HTTP 403)**, so no Space can be called from this container. That rules out `gradio_client` here.

**Not viable here:**
- **Open img2img on CPU in under 10 min with a permissive license:** effectively none.
  - SD-Turbo and SDXL-Turbo are non-commercial (Stability licence). SD 1.5 is OpenRAIL-M, which is outside the allowed list.
  - FLUX.1-schnell (Apache-2.0) is 12B parameters: about 24 GB of weights, more than this container's 15 GB of RAM.
  - Face-ID adapters depend on insightface face models, which are non-commercial weights.
- **Free routes outside this container:**
  - **(a)** Run PhotoMaker-V2 or PuLID-FLUX in a browser, with S3 and S10 as face references and S7 as the prompt or pose. This uses the anonymous ZeroGPU quota, needs no paid job, but someone has to do it by hand. Check the output licence.
  - **(b)** Wait until Canva AI quota resets.
- **Mitigation already applied:** S7 has strong dolly and shake. Agent 4 also recommends a warm grade, short duration and motion blur for this shot.

---
All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
