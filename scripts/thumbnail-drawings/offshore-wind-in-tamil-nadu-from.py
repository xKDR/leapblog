"""Offshore wind in Tamil Nadu: From potential to reality (13 January 2024).

Shows   The real coast of southern Tamil Nadu and the real sea bed beside it. Three turbines stand at sea, joined by
        dotted cables to Thoothukudi, the port the article names. The land at the right is Sri Lanka.
Yellow  The turbines that could stand in this windy water.
Finding "Tamil Nadu is a hot spot for offshore wind in India." No bids are known for the sea bed lease tender of
        September 2023, so the turbines are a possibility, not something built.
Picture Heights and depths from Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM. Open data. Black land is
        above 300 m; the sea has cuts at 50 m and 1,000 m. No border is drawn.
Checked The port of Thoothukudi, at 8.756 N, 78.178 E in OpenStreetMap; the option had it 4 km off, half a cell.
Illustrative  The number, size and places of the turbines, and the routes of the cables.
Changed from the picked option  The right-hand turbine stood in the middle of the Gulf of Mannar, near 8.5 N, 79.05 E,
        and may have been by the maritime boundary with Sri Lanka. The article is about wind off Tamil Nadu's own coast
        and a tender "for the sea bed off the coast of Tamil Nadu", so the turbine was moved to about 25 km off that
        coast, near 8.95 N, 78.8 E, in both shapes.
Not verified  The article gives no positions for the blocks on offer. All three turbines are inside the windy Indian waters
        of its first figure (01-wind-speeds-off-the-indian-coast.png), read by eye.
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
import thumblib

FOLDER = "2024/01/offshore-wind-in-tamil-nadu-from"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data. The coast of southern Tamil Nadu and the Gulf of Mannar."
ALT = "A map of the coast of southern Tamil Nadu with three yellow wind turbines standing in the sea, joined by dotted lines to the port of Thoothukudi."
WORK = thumblib.CACHE / "offshore-wind-in-tamil-nadu-from"
PORT = (78.178, 8.756)


def turbine(b, x, base, H, turn, w=.8):
    """A wind turbine: H is the height of the hub above base."""
    hy = base - H
    b.poly([(x - w * .55, hy), (x + w * .55, hy), (x + w * 1.1, base), (x - w * 1.1, base)], "y")
    for i in range(3):
        a = math.radians(turn - 90 + i * 120)
        c, s = math.cos(a), math.sin(a)
        at = lambda u, v: (x + u * c - v * s, hy + u * s + v * c)
        L = H * .52
        b.poly([at(0, -w * .4), at(L * .2, -w * 1.15), at(L, -w * .12), at(L, w * .2), at(0, w * .5)], "y")
    b.dot(x, hy, w * 1.15, "y")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, mix = b.p, thumblib.mix
    where = {"square": (78.45, 8.75, 3.5), "wide": (78.2, 8.7, 5)}[shape]
    t = thumblib.terrain(*where, shape, WORK)
    el = b.fit(thumblib.soft((np.clip(t.el, -3000, 2000) + 3000) / 5000, 2)) * 5000 - 3000
    base = np.zeros(el.shape + (3,), np.uint8)
    base[:] = mix(p["g"], p["q"], .9)
    base[el > -1000] = mix(p["g"], p["q"], .4)
    base[el > -50] = p["g"]
    land = thumblib.soft((b.fit(t.el) > 1).astype(np.float32), 4) > .5
    base[land] = mix(p["s"], p["m"], .72)
    base[land & (el > 300)] = p["m"]
    b.ground(thumblib.clean(base, 9))
    port = t.to(*PORT)
    # foot of each turbine, height of its hub, turn of the blades; then the cables: from, bend, to
    if shape == "square":
        mills = ((33, 50, 14, 10), (38.5, 28.3, 12, 45), (19, 61.5, 11.5, 70))
        cables = (((30.6, 50.6), (30, 50.6), (27.4, 50.6)), ((38.5, 28.9), (33, 29.2), (port[0] + 2.7, port[1] - .4)), ((19, 61.5), (30, 52), port))
    else:
        mills = ((35.8, 30.4, 9.5, 10), (39.7, 14.8, 9.5, 45), (24, 32.6, 9.5, 70))
        cables = (((33.4, 31), (31, 31), (29, 31)), ((39.7, 15.4), (36, 15.4), (port[0] + 2.7, port[1])),
                  ((24, 33.2), (33, 31), port))
    for c in cables:
        b.curve(*c, "m", .7, 1.5)
    for x, y, H, turn in mills:
        turbine(b, x, y, H, turn)
        b.box(x - 2, y, 4, 1.2, "m")
    b.box(port[0] - 1.7, port[1] - 1.7, 3.4, 3.4, "g")
    b.box(port[0] - 1.2, port[1] - 1.2, 2.4, 2.4, "m")
    return b.image()
