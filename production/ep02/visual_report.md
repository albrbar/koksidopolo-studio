# EP02 — Visual report (cinematography + animation + VFX)

جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار

Story version: 1531, no Aruj (director change 2).

## Outputs
- `frames/<id>.jpg`: 11 masters at 2160x3840, made with `make_masters.py`. Crops and face positions are in `agent4_frames.json`.
- `anim/depth/<id>.png`: Depth-Anything-V2-Small depth maps, computed on CPU in about 1.5 min. I checked them and the figures separate cleanly. The blurred bands of the composites are forced to flat far.
- `anim/<id>.mp4`: parallax clips. All are h264, 1080x1920, 30 fps, crf 18, no audio. ffprobe: H is 3.000 s (90 frames); S1–S10 are each 5.000 s (150 frames). Total render time was 3 min 44 s.
- `anim/contact.jpg`: first, middle and last frame of each shot. I checked it and full-resolution crops of H, S6, S7 and S8, and found no tearing or edge artefacts.
- `agent3_fx.json`: grade and effects for each shot, applied with `fx.build_video_vf`. I test-rendered all 11 shots and every one rendered without errors.

## Moves
| Shot | Move | Notes |
|---|---|---|
| H | fast dolly-in with ease-out, 20% zoom, 5 px shake | moves from frame 1 |
| S1 | orbit right | |
| S2 | dolly-in | |
| S3 | orbit left | |
| S4 | dolly-in, 3 px shake | storm, rain and lightning |
| S5 | dolly-in | impact-shake accent at 0 s, name card |
| S6 | orbit right, 2.5 px shake | storm |
| S7 | dolly-in, 3.5 px shake | white flash cut, payoff of H |
| S8 | crane up, 1.2 px shake | |
| S9 | slow pull-out, no shake | night_blue grade with fire flicker and embers |
| S10 | slow linear push-in, 7% zoom | cold night_blue grade |

## Notes for the editor
- **UI crop on S2 and S5:** the shotlist's `phone_ui_crop` still contained the white app bar. I used y 280–1860 instead.
- **S1 and S9:** both sources are short, so the top 10% of each master is a blurred mirror extension.
- **Effects that drop a frame:** in `build_video_vf`, embers and rain lose the last frame. Append `,tpad=stop_mode=clone:stop=2` and set `-frames:v` to cap the length.
- **History rules:** the knights in H and S7 wear a black cross on white. The rules ask for a white cross on red, which cannot be fixed in a still image.
- **`pipeline/parallax.py`:** I added `--ep`, `ease`, `zoom_gain` and `dolly_out`. Episode 1 behaves as before.

All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
