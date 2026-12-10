# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""EP01 v5 masters (2160x3840) from the Drive panel set.

Inputs (gitignored, private): production/ep01/src/
  NN.jpg            Drive panels 01-19 (ep_fixed versions for 07, 08, 09, 15, 18, resized to the
                    original panel size so the agent4 crop boxes stay valid)
  N1..N4 *.jpg      the four new 1510 panels (fleet, defence council, sea-gate assault, Tajura)
Outputs: production/ep01/frames/{OPEN_A,OPEN_B,S1..S10}.jpg + _crops.json
Run: python3 production/ep01/make_masters_v5.py
"""
import json, os, sys
from PIL import Image, ImageFilter

EP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(EP, '..', 'ep02'))
from make_masters import landscape_fill, W, H   # noqa: E402  same look as ep02

S = lambda n: os.path.join(EP, 'src', n)
# v4 -> v5 panel map. 08/09/15 (and 07/18) replaced by ep_fixed; S1/S2 now use the new 1510 panels
# instead of the seated/beach Khidr panels (17, 19).
PORTRAIT = {          # shot: (file, crop [x0,y0,x1,y1] in the original-size panel)
    'S3': ('07.jpg', [80, 0, 840, 1494]),     # hero, camp at night (07_fixed)
    'S4': ('15.jpg', [96, 0, 867, 1541]),     # Aruj in boat, three-crescent flag (15_fixed)
    'S5': ('18.jpg', [290, 0, 682, 1212]),    # Khidr reaching to the young sailor (18_fixed)
    'S7': ('08.jpg', [230, 0, 825, 1466]),    # hero shouting, Hospitaller flag torn (08_fixed)
    'S8': ('13.jpg', [110, 0, 866, 1539]),    # Aruj sword raised
    'S9': ('12.jpg', [112, 0, 856, 1522]),    # Aruj twin scimitars, three-crescent flag
    'S10': ('09.jpg', [180, 0, 825, 1466]),   # hero arms crossed, burning fort (09_fixed)
}
LAND = {              # shot: (file, fg_h, fx, top)
    'OPEN_A': ('N1_fleet.jpg', 0.46, 0.36, 0.30),     # Spanish fleet off Tripoli, 1510
    'OPEN_B': ('N2_council.jpg', 0.46, 0.50, 0.30),   # defence council in the Saraya
    'S1': ('N3_assault.jpg', 0.52, 0.45, 0.20),       # sea-gate assault
    'S2': ('N4_tajura.jpg', 0.52, 0.62, 0.20),        # survivors gather at Tajura, city burning
    'S6': ('04.jpg', 0.55, 0.42, 0.145),              # ship under three crescents, storm
}


def main():
    out = os.path.join(EP, 'frames'); os.makedirs(out, exist_ok=True)
    meta = {}
    for k, (f, c) in PORTRAIT.items():
        im = Image.open(S(f)).convert('RGB').crop(tuple(c))
        im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 3))
        im.save(os.path.join(out, f'{k}.jpg'), quality=93)
        meta[k] = dict(src=f, crop=c)
    for k, (f, fg_h, fx, top) in LAND.items():
        im, crop, band = landscape_fill(S(f), fg_h, fx, top)
        im.save(os.path.join(out, f'{k}.jpg'), quality=93)
        meta[k] = dict(src=f, crop=crop, band=[round(b, 3) for b in band])
    json.dump(meta, open(os.path.join(out, '_crops.json'), 'w'), indent=1)
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
