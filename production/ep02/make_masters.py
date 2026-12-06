# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""EP02 masters (2160x3840) + depth maps. Run: python3 production/ep02/make_masters.py [masters|depth]"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

EP = os.path.dirname(os.path.abspath(__file__))
W, H = 2160, 3840
SL = json.load(open(os.path.join(EP, "shotlist.json")))
IMG = {s["id"]: s["img"] for s in SL["shots"]}

# Portrait shots: crop [x0,y0,x1,y1] in the ORIGINAL file (UI removed, 9:16).
# The shotlist phone_ui_crop [0,240,1080,1710] still includes a white app bar
# (y 240-279); the real picture runs y 280-~2010 with a "1/3" page pill at
# y ~1870-1955, so the usable band is y 280-1860.
def c916(x_center, y0, h, src_w):
    w = round(h * 9 / 16)
    x0 = int(round(min(max(x_center - w / 2, 0), src_w - w)))
    return [x0, y0, x0 + w, y0 + h]

PORTRAIT = {
    "S1": c916(0.60 * 1080, 280, 1380, 1080),   # face ~0.28 of frame
    "S3": c916(0.50 * 1080, 280, 1580, 1080),
    "S4": c916(0.50 * 1080, 0, 1522, 1080),
    "S5": c916(0.47 * 1080, 0, 1539, 1080),
    "S6": c916(0.55 * 1080, 0, 1466, 1080),
    "S8": c916(0.50 * 1080, 0, 1541, 1080),
    "S9": c916(0.52 * 1080, 0, 1537, 1080),
    "S10": c916(0.55 * 1051, 0, 1494, 1051),
}
# Landscape blurred-fill: fg band height (fraction of H), source x centre, band top (fraction of H)
LAND = {
    "H":  dict(fg_h=0.70, fx=0.455, top=0.112),   # tight on central knight mid-swing
    "S7": dict(fg_h=0.46, fx=0.62, top=0.166),    # wider, right side: knight vs corsair + crescent flag
    "S2": dict(fg_h=0.55, fx=0.42, top=0.145),    # galley + three-crescent flag
}


def landscape_fill(src, fg_h, fx, top):
    """fx.build_landscape_fill variant with a band-top parameter (same look)."""
    im = Image.open(src).convert("RGB")
    sw, sh = im.size
    s = max(W / sw, H / sh)
    bg = im.resize((math.ceil(sw * s), math.ceil(sh * s)), Image.LANCZOS)
    bx = int(min(max(fx * bg.width - W / 2, 0), bg.width - W))
    bg = bg.crop((bx, (bg.height - H) // 2, bx + W, (bg.height - H) // 2 + H))
    bg = bg.filter(ImageFilter.GaussianBlur(84))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    fh = int(H * fg_h)
    fw = round(sw * fh / sh)
    fg = im.resize((fw, fh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 3))
    x0 = int(min(max(fx * fw - W / 2, 0), fw - W))
    fg = fg.crop((x0, 0, x0 + W, fh))
    feather = max(16, fh // 10)
    mask = Image.new("L", (W, fh), 255)
    for i in range(feather):
        v = int(255 * (i / feather) ** 1.5)
        for yy in (i, fh - 1 - i):
            mask.paste(v, (0, yy, W, yy + 1))
    y0 = int(top * H)
    bg.paste(fg, (0, y0), mask)
    crop = [round(x0 * sw / fw), 0, round((x0 + W) * sw / fw), sh]
    return bg, crop, (y0 / H, (y0 + fh) / H)


def masters():
    os.makedirs(os.path.join(EP, "frames"), exist_ok=True)
    meta = {}
    for k, c in PORTRAIT.items():
        im = Image.open(IMG[k]).convert("RGB").crop(tuple(c))
        im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 3))
        im.save(os.path.join(EP, "frames", f"{k}.jpg"), quality=93)
        meta[k] = dict(crop=c, scale=round(H / (c[3] - c[1]), 2))
    for k, p in LAND.items():
        im, crop, band = landscape_fill(IMG[k], **p)
        im.save(os.path.join(EP, "frames", f"{k}.jpg"), quality=93)
        meta[k] = dict(crop=crop, band=[round(b, 3) for b in band], **p)
    json.dump(meta, open(os.path.join(EP, "frames", "_crops.json"), "w"), indent=1)
    print(json.dumps(meta))


def depth():
    import torch, cv2
    from transformers import AutoImageProcessor, AutoModelForDepthEstimation
    mid = "depth-anything/Depth-Anything-V2-Small-hf"
    proc = AutoImageProcessor.from_pretrained(mid)
    model = AutoModelForDepthEstimation.from_pretrained(mid).eval()
    meta = json.load(open(os.path.join(EP, "frames", "_crops.json")))
    out = os.path.join(EP, "anim", "depth"); os.makedirs(out, exist_ok=True)
    for k in meta:
        im = Image.open(os.path.join(EP, "frames", f"{k}.jpg")).convert("RGB").resize((432, 768), Image.LANCZOS)
        with torch.no_grad():
            pd = model(**proc(images=im, return_tensors="pt")).predicted_depth[0].numpy()
        d = cv2.resize(pd, (432, 768), interpolation=cv2.INTER_CUBIC)
        lo, hi = np.percentile(d, 1), np.percentile(d, 99)
        d = np.clip((d - lo) / (hi - lo + 1e-6), 0, 1)
        if "band" in meta[k]:          # blurred-fill: bands outside the plate = flat far
            b0, b1 = meta[k]["band"]
            v = np.arange(768, dtype=np.float32)[:, None] / 768
            m = np.clip((v - b0) / 0.02, 0, 1) * np.clip((b1 - v) / 0.04, 0, 1)
            d = d * m + 0.05 * (1 - m)
        cv2.imwrite(os.path.join(out, f"{k}.png"), (d * 65535).astype(np.uint16))
        print(k, "depth ok", flush=True)


if __name__ == "__main__":
    what = sys.argv[1:] or ["masters", "depth"]
    if "masters" in what: masters()
    if "depth" in what: depth()
