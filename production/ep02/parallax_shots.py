# All rights reserved © Qumt Foundation - Dr. Rajab Al-Barbar
"""EP02 parallax shot table for pipeline/parallax.py (--ep ep02).
python3 pipeline/parallax.py --ep ep02 --all   |   --ep ep02 --shot H --preview"""
import json, os

EP = os.path.dirname(os.path.abspath(__file__))
SECONDS = {"H": 3.0}          # others 5.0


def shots():
    faces = json.load(open(os.path.join(EP, "frames", "_faces.json")))
    F = lambda k, rx=0.13, ry=0.08: (faces[k][0], faces[k][1], rx, ry)
    f = lambda k: tuple(faces[k])
    return {
        # HOOK: fast push from frame 1 (ease-out), big zoom, storm shake
        "H": dict(move="dolly_in", strength=2.2, zoom_gain=0.20, ease="out", focus=f("H"),
                  face=F("H", 0.10, 0.06), shake=5.0,
                  sky=dict(y1=0.30, amp=1.4, dmax=0.30)),
        # Barbarossa sends the hero's commander: calm deck, sea shimmer
        "S1": dict(move="orbit_right", strength=1.0, focus=f("S1"), face=F("S1", 0.10, 0.06),
                   sky=dict(y1=0.30, amp=0.7, dmax=0.25),
                   water=dict(y0=0.45, y1=0.80, amp=0.9, dmax=0.30)),
        "S2": dict(move="dolly_in", strength=1.0, focus=f("S2"), face=F("S2", 0.16, 0.10),
                   sky=dict(y1=0.40, amp=0.6, dmax=0.30)),      # camp smoke behind
        "S3": dict(move="orbit_left", strength=1.1, focus=f("S3"), face=F("S3"),
                   sky=dict(y1=0.40, amp=0.9, dmax=0.25),       # fort smoke
                   water=dict(y0=0.45, y1=0.95, amp=0.8, dmax=0.30)),
        # storm galley (blurred-fill plate band 0.145-0.695)
        "S4": dict(move="dolly_in", strength=1.5, focus=f("S4"), shake=3.0,
                   sky=dict(y1=0.33, amp=1.3, dmax=0.95),
                   water=dict(y0=0.42, y1=0.70, amp=1.5, dmax=0.95)),
        "S5": dict(move="dolly_in", strength=1.2, focus=f("S5"), face=F("S5", 0.16, 0.10)),
        "S6": dict(move="orbit_right", strength=1.4, focus=f("S6"), face=F("S6", 0.10, 0.06),
                   shake=2.5, sky=dict(y1=0.30, amp=1.2, dmax=0.25),
                   water=dict(y0=0.55, y1=1.0, amp=1.2, dmax=0.60)),
        # payoff: wider, other side of the hook image
        "S7": dict(move="dolly_in", strength=1.8, focus=f("S7"), face=F("S7", 0.08, 0.05),
                   shake=3.5, sky=dict(y1=0.30, amp=1.3, dmax=0.30)),
        "S8": dict(move="crane_up", strength=1.2, focus=f("S8"), face=F("S8", 0.10, 0.06),
                   shake=1.2, sky=dict(y1=0.35, amp=1.1, dmax=0.25),
                   water=dict(y0=0.50, y1=0.85, amp=0.8, dmax=0.30)),
        # mourning: slow pull-out, no shake
        "S9": dict(move="dolly_out", strength=0.9, focus=f("S9"), face=F("S9", 0.10, 0.06),
                   ease="linear", sky=dict(y1=0.35, amp=0.6, dmax=0.30),
                   water=dict(y0=0.40, y1=0.70, amp=0.7, dmax=0.35)),
        # cliffhanger: slow ominous push-in
        "S10": dict(move="dolly_in", strength=1.0, zoom_gain=0.07, ease="linear", focus=f("S10"),
                    face=F("S10", 0.12, 0.07),
                    sky=dict(y1=0.30, amp=0.5, dmax=0.25),
                    water=dict(y0=0.35, y1=0.55, amp=0.6, dmax=0.30)),
    }
