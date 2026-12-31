"""Solarisation in agriculture in Tamil Nadu (15 January 2024).

Shows   Real farm fields near Gobichettipalayam in Erode, the district the article studies, seen from a satellite.
        On them, three solar panels wired to a transmission tower.
Yellow  The farmers' panels, whose surplus goes to the grid.
Finding "If the discom is able to sell this energy at the (high) prices that are charged to the commercial and
        industrial customers, then the corner solution is financially efficient for the grid."
Picture Sentinel-2, 13 December 2026, scene S2C_43PGN_20261213_0_L2A. Copernicus Sentinel data, free to use and
        change. The view is centred about 4 km north of the town (near 11.49 N, 77.44 E). It is later than the article.
Checked The place: OpenStreetMap puts Gobichettipalayam at 11.455 N, 77.435 E, and the centre of the view in its taluk.
Illustrative  The panels, the wires and the tower are drawn; none is claimed to stand there. Three is not a count.
        The two tones of the fields are bare ground against green, cut by us.
Not shown  That the result turns on the price at which the surplus is sold.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
import thumblib

FOLDER = "2024/01/solarisation-in-agriculture-in-tamil"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Contains modified Copernicus Sentinel data 2026. Fields near Gobichettipalayam, Erode district, Tamil Nadu."
ALT = "Farm fields in Erode district seen from a satellite, with three yellow solar panels wired by dotted lines to a black transmission tower."
WORK = thumblib.CACHE / "solarisation-in-agriculture-in-tamil"


def pylon(b, x, base, H):
    """A lattice transmission tower: x is its centre, base its foot, H its height, in cells."""
    w, foot, neck = max(.35, H * .022), H * .17, H * .045
    half = lambda f: foot + (neck - foot) * min(1, f / .5)
    for s in (-1, 1):
        b.line([(x + s * foot, base), (x + s * neck, base - H * .5), (x + s * neck, base - H * .95)], w)
    for f0, f1 in ((0, .2), (.2, .36), (.36, .5)):
        for s in (-1, 1):
            b.line([(x - s * half(f0), base - f0 * H), (x + s * half(f1), base - f1 * H)], w * .7)
    b.poly([(x - neck - w / 2, base - H * .95), (x, base - H * 1.02), (x + neck + w / 2, base - H * .95)])
    for f, L in ((.58, .225), (.75, .185), (.92, .145)):
        y = base - f * H
        b.poly([(x - L * H, y), (x - neck, y - H * .05), (x + neck, y - H * .05), (x + L * H, y),
                (x + neck, y + H * .014), (x - neck, y + H * .014)])
        for s in (-1, 1):
            b.box(x + s * L * H - w * .6, y, w * 1.2, H * .05)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, mix = b.p, thumblib.mix
    im = thumblib.satellite(77.43, 11.45, 6, WORK, "2025-12-31", "2026-12-31", cloud=5)
    hw, hh, blur = {"square": (170, 170, 5), "wide": (256, 144, 4)}[shape]
    a = np.asarray(b.cover(im.crop((690 - hw, 190 - hh, 690 + hw, 190 + hh))), np.float32) / 255
    bare = thumblib.soft(np.clip((a[..., 0] - a[..., 1]) * 4 + .45, 0, 1), blur)   # red over green: bare fields against crops
    b.ground(thumblib.clean(thumblib.poster(bare, np.percentile(bare, (12, 45)),
                                            (mix(p["s"], p["m"], .12), p["s"], mix(p["g"], p["q"], .55))), 11))
    if shape == "square":
        spots, plate, tower = ((8, 12), (8, 27), (8, 42)), (38, 13, 20, 40), (48, 50, 34)
        wires = [[(22, y + 5), (31, y + 5), (31, 32), (39, 32)] if y != 27 else [(22, 32), (39, 32)] for _, y in spots]
    else:                                                 # side by side, each hanging from one wire to the tower
        spots, plate, tower = ((2.8, 7), (17.2, 7), (31.6, 7)), (45.7, 2, 16.3, 32), (54.1, 32, 28)
        wires = [[(9.45, 18), (9.45, 26), (45.7, 26)], [(23.85, 18), (23.85, 26)], [(38.25, 18), (38.25, 26)]]
    for pts in wires:
        for q, r in zip(pts, pts[1:]):
            b.line([q, r], 1.5, "g")
    for pts in wires:
        b.path([(u - .4, v - .4) for u, v in pts], "m", .8, 1.6)
    for x, y in spots:
        b.box(x - .8, y - .8, 14.9, 11.6, "g")
        b.box(x, y, 13.3, 10, "m")
        for i in range(3):
            for j in range(2):
                b.box(x + .8 + i * 4.05, y + .8 + j * 4.4, 3.6, 4, "y")
    b.box(*plate, "g")
    pylon(b, *tower)
    half = 8 if shape == "square" else 6.6
    b.box(tower[0] - half, tower[1], 2 * half, 1)
    return b.image()
