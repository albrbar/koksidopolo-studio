# /// script
# requires-python = ">=3.10"
# dependencies = ["diffusers>=0.35", "transformers", "accelerate", "ftfy", "imageio[ffmpeg]", "huggingface_hub", "sentencepiece"]
# ///
"""Image -> 5 s vertical clip with Wan 2.2 I2V (Apache-2.0 weights).

UNTESTED ON GPU YET. Run on a rented GPU (>= 80 GB VRAM), e.g. Hugging Face Jobs:

    hf jobs uv run --flavor a100-large --secrets HF_TOKEN \
        gpu/i2v_wan.py --jobs episodes/ep01/shots.json --out-repo <your-private-dataset>

shots.json: [{"id": "07-boarding", "image": "<url or path>", "prompt": "..."}]
Outputs <id>.mp4 (720x1280, 16 fps, 81 frames ~ 5 s); upload goes to a PRIVATE dataset repo.

All rights reserved (c) Qumt Foundation - Dr. Rajab Al-Barbar
"""
import argparse, json, os
import torch
from diffusers import WanImageToVideoPipeline
from diffusers.utils import export_to_video, load_image

MODEL = os.environ.get("WAN_MODEL", "Wan-AI/Wan2.2-I2V-A14B-Diffusers")
NEG = ("text, watermark, subtitles, deformed face, extra fingers, blurry, static, "
       "different person, changed clothes")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--outdir", default="out")
    ap.add_argument("--out-repo", default=None, help="private HF dataset repo to upload results")
    ap.add_argument("--steps", type=int, default=40)
    a = ap.parse_args()

    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, torch_dtype=torch.bfloat16).to("cuda")
    os.makedirs(a.outdir, exist_ok=True)
    for j in json.load(open(a.jobs)):
        img = load_image(j["image"]).resize((720, 1280))
        frames = pipe(image=img, prompt=j["prompt"], negative_prompt=NEG,
                      height=1280, width=720, num_frames=81,
                      num_inference_steps=a.steps, guidance_scale=3.5).frames[0]
        p = os.path.join(a.outdir, f'{j["id"]}.mp4')
        export_to_video(frames, p, fps=16)
        print("wrote", p, flush=True)

    if a.out_repo:
        from huggingface_hub import HfApi
        api = HfApi()
        api.create_repo(a.out_repo, repo_type="dataset", private=True, exist_ok=True)
        api.upload_folder(folder_path=a.outdir, repo_id=a.out_repo, repo_type="dataset")


if __name__ == "__main__":
    main()
