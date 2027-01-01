"""Thumbnail for "Exchange Market Pressure: Data release version 2.1" (23 June 2021).

Shows: an old steam pressure gauge with a coin at its centre and its needle in the high part of the scale.

Yellow: the high part of the scale, and the coin that is under pressure. The article: "They defined it as the
measure of total pressure on exchange rate, some part of which is resisted through central bank
interventions, while some is indicated in exchange rate changes."

The real picture: steam gauge, figure 7 in Andrew Cassius West, Practical Stationary Engineering, 1909, in
a copy retouched by a Commons user. Public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:West_-_Practical_stationary_engineering_-_Figure_7.png

Changed: the maker's name, the sizes and the needle are painted out; a new needle, the coin and the yellow
part of the scale are drawn.

Illustrative: the reading is made up, and the numbers on the dial measure steam, not currencies.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/06/exchange-market-pressure-data-release"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Steam gauge, figure 7 in Andrew Cassius West, Practical Stationary Engineering, 1909. Public domain, via Wikimedia "
          "Commons, changed.")
ALT = "An old pressure gauge with a yellow coin at its centre and its needle in the yellow high part of the scale."

WORK = tl.CACHE / "exchange-market-pressure-data-release"
S = tl.U * tl.SS


def coin(b, cx, cy, r):
    """A plain coin, face on."""
    b.dot(cx, cy, r, "m"); b.dot(cx, cy, r * .93, "y")
    b.ring(cx, cy, r * .78, 20, r * .045 if r <= 9 else r * .034, "m")
    b.dot(cx, cy, r * .53, "m"); b.dot(cx, cy, r * .46, "y")
    b.box(cx - r * .18, cy - r * .18, r * .36, r * .36, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    z = {"square": 1, "wide": .63}[shape]        # size of the gauge
    im = tl.commons("File:West - Practical stationary engineering - Figure 7.png", WORK, 1280).convert("L").crop((640, 660, 1280, 1301))
    d = ImageDraw.Draw(im)
    f = lambda *pts: [(x * .4, y * .4) for x, y in pts]
    for box in ((722, 1005, 965, 1128), (790, 1190, 868, 1262), (735, 1300, 922, 1402)):        # the maker's name and sizes
        d.rectangle([v * .4 for v in box], fill=255)
    d.polygon(f((980, 470), (1060, 470), (1085, 512), (1068, 540), (1064, 552), (1030, 600), (900, 800), (890, 880), (760, 1090), (700, 1140),
                (660, 1200), (618, 1212), (612, 1180), (640, 1020), (790, 850), (795, 790), (850, 780)), fill=255)    # its needle
    n = round(2760 * z)
    odd = max(3, round(9 * z) // 2 * 2 + 1)
    big = im.resize((n, n), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3.2 * z))
    ink = np.clip((158 - np.asarray(big, np.float32)) / 50, 0, 1)
    k = n / 1600
    hull = Image.fromarray(((ink < .5) * 255).astype(np.uint8))
    hull = hull.filter(ImageFilter.MinFilter(odd))
    pad = Image.new("L", (n + 2, n + 2), 255); pad.paste(hull, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 90)
    solid = Image.fromarray(((np.asarray(pad)[1:-1, 1:-1] != 90) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(odd))
    art = Image.new("RGB", (n, n), b.p["q"])
    a = ImageDraw.Draw(art)
    oval = lambda cx, cy, rx, ry: [(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k]
    a.ellipse(oval(853, 823, 543, 590), fill=b.p["g"])
    # from the long mark at 180 to the end of the scale
    c = (842, 826)
    zone = Image.new("L", (n, n), 0)
    zd = ImageDraw.Draw(zone)
    zd.ellipse(oval(853, 823, 543, 590), fill=255); zd.ellipse(oval(834, 806, 414, 434), fill=0)
    wedge = Image.new("L", (n, n), 0)
    far = lambda x, y: ((c[0] + (x - c[0]) * 3) * k, (c[1] + (y - c[1]) * 3) * k)
    ImageDraw.Draw(wedge).polygon([(c[0] * k, c[1] * k), far(1242, 488), far(1600, 500), far(1500, 1500), far(1120, 1332)], fill=255)
    zone = Image.fromarray(np.minimum(np.asarray(zone), np.asarray(wedge)))
    art.paste(b.p["y"], (0, 0), zone)
    art = (np.asarray(art) * (1 - ink[..., None]) + np.array(b.p["m"]) * ink[..., None]).astype(np.uint8)
    if shape == "square":
        x0 = (3200 - n) // 2
        y0 = x0 + 6
    else:                        # the middle of the drawn gauge, not of its crop, goes to the middle of the picture
        x0, y0 = round(1600 - .501 * n), round(900 - .515 * n)
    b.im.paste(Image.fromarray(art), (x0, y0), solid)
    b.d = ImageDraw.Draw(b.im)
    at = lambda x, y: ((x * k + x0) / S, (y * k + y0) / S)
    (cx, cy), (tx, ty) = at(*c), at(1262, 708)
    L = math.hypot(tx - cx, ty - cy); ux, uy = (tx - cx) / L, (ty - cy) / L
    w, head = 1.05 * z, 3 * z
    b.poly([(cx - uy * w, cy + ux * w), (cx + ux * (L - head) - uy * w, cy + uy * (L - head) + ux * w), (tx, ty),
            (cx + ux * (L - head) + uy * w, cy + uy * (L - head) - ux * w), (cx + uy * w, cy - ux * w)], "m")
    if shape == "square":
        coin(b, cx, cy, 6.8)
    else:
        r = 6.8 * z
        b.dot(cx, cy, r, "m"); b.dot(cx, cy, r * .93, "y")
        b.ring(cx, cy, r * .78, 20, r * .045, "m")
        b.dot(cx, cy, r * .53, "m"); b.dot(cx, cy, r * .46, "y")
        b.box(cx - r * .18, cy - r * .18, r * .36, r * .36, "m")
    return b.image()
