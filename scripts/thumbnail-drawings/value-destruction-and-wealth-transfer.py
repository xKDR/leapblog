"""Thumbnail for "Value destruction and wealth transfer under IBC" (31 December 2018).

Shows: a real steamship, whole, with twelve coins; and the same ship cut in four, with nine coins and three
missing. Each coin is USD 10 of the article's example.

Yellow: the value of the firm. The article: "the expected going concern value of the company would be
... USD120" against "only USD90 if the company is liquidated", and "ideally the company should have been
sustained to get USD120". Both amounts are the article's hypothetical example, not data.

The real picture: side plan of the steamship Lady Cynthia, 1925, unknown author, public domain, Wikimedia
Commons, File:Lady Cynthia profile plan.jpg. The lettering is painted out and the hull and funnels are made
solid.

Illustrative: the ship stands for any firm, and the three cuts are drawn. The picture shows value
destruction and not the article's second point, wealth transfer."""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/12/value-destruction-and-wealth-transfer"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Side plan of the steamship Lady Cynthia, 1925, unknown author, public domain, via Wikimedia Commons, changed."
ALT = "A steamship, whole, with twelve yellow coins, and the same ship cut in four with nine coins and three missing."
WORK = tl.CACHE / "value-destruction-and-wealth-transfer"

# the ship, in the pixels of the full-size plan (3103 x 1155)
BOX = (222, 90, 2992, 962)
HULL = [(228, 738), (1100, 744), (2322, 744), (2336, 700), (2984, 652), (2984, 880), (2972, 918), (2940, 942), (2890, 950),
        (700, 950), (560, 912), (300, 852), (250, 826), (232, 790)]
HOUSE = [(240, 598), (1074, 604), (1074, 560), (1204, 558), (1204, 536), (1384, 520), (1980, 520), (1980, 560), (2136, 560),
         (2136, 470), (2300, 470), (2332, 524), (2336, 700), (2322, 744), (228, 738)]
FUNNELS = ([(1424, 312), (1532, 312), (1550, 560), (1446, 560)], [(1764, 308), (1872, 308), (1892, 560), (1784, 560)])
CUTS = (938, 1630, 2250)                               # where the breakers cut


def ship(p, w):
    """The real ship's side plan, w cells wide: hull and funnels solid, the decks as they were drawn. With its mask."""
    im = tl.commons("File:Lady Cynthia profile plan.jpg", WORK, None).convert("L")
    ink = im.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: 255 if v < 150 else 0)
    k = ImageDraw.Draw(ink)
    k.rectangle([0, 0, 228, 1155], fill=0)             # deck names, flag, frame numbers, notes
    k.polygon([(140, 430), (262, 590), (225, 620), (100, 620)], fill=0)
    k.rectangle([0, 952, 3103, 1155], fill=0); k.rectangle([2990, 0, 3103, 1155], fill=0)
    k.rectangle([2395, 560, 2625, 606], fill=0); k.rectangle([876, 110, 940, 142], fill=0)
    k.rectangle([0, 740, 268, 960], fill=0)
    art = Image.new("RGB", im.size, p["g"])
    mask = ink.copy()
    d, m = ImageDraw.Draw(art), ImageDraw.Draw(mask)
    d.polygon(HOUSE, fill=p["q"]); m.polygon(HOUSE, fill=255)
    art.paste(p["m"], (0, 0), ink)
    d.polygon(HULL, fill=p["m"]); m.polygon(HULL, fill=255)
    d.rectangle([276, 872, 362, 934], fill=p["m"]); m.rectangle([276, 872, 362, 934], fill=255)
    d.rectangle([362, 850, 420, 890], fill=p["m"]); m.rectangle([362, 850, 420, 890], fill=255)
    for f in FUNNELS:
        d.polygon(f, fill=p["m"]); m.polygon(f, fill=255)
        (x0, y0), (x1, _), *_ = f
        d.polygon([(x0 + 4, y0 + 50), (x1 + 4, y0 + 50), (x1 + 8, y0 + 104), (x0 + 8, y0 + 104)], fill=p["q"])
    for x in range(330, 2960, 92):
        if min(abs(x - c) for c in CUTS) > 24:
            d.ellipse([x - 13, 792, x + 13, 818], fill=p["q"])
    size = (w * tl.U * tl.SS, round(w * tl.U * tl.SS * (BOX[3] - BOX[1]) / (BOX[2] - BOX[0])))
    return art.crop(BOX).resize(size, Image.LANCZOS), mask.crop(BOX).resize(size, Image.LANCZOS)


def coin(b, x, y, there):
    if there:
        b.dot(x, y, 1.8, "y"); b.box(x - .5, y - .5, 1, 1, "m")
    else:
        for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
            b.box(x + 1.55 * np.cos(a) - .25, y + 1.55 * np.sin(a) - .25, .5, .5, "m")


# ship's width; middle of the ships; top of the whole ship and of the cut one
LAYOUT = {"square": (48, 32, 6.6, 35.6), "wide": (37, 24.5, 3.2, 20.2)}


def draw(shape):
    """A real ship whole, worth 12; the same ship cut in four, worth 9."""
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    w, mid, top, low = LAYOUT[shape]
    f = w / 48
    art, mask = ship(b.p, w)
    h = art.size[1] / S

    def money(which, y, n):
        for i in range(12):
            if shape == "square":                      # a row under the ship
                x, yy = 32 + (i - 5.5) * 4.5, y
            else:                                      # four rows of three beside it
                x, yy = 50.6 + (i % 3) * 4.4, which + (i // 3) * 3.9
            coin(b, x, yy, i < n)

    b.im.paste(art, (round((mid - w / 2) * S), round(top * S)), mask)
    left = mid - w / 2 - 2.6 * f
    b.box(left, top + h - 1.9 * f, w + 5.2 * f, 3 * f, "g")
    n = round((w + 5.2 * f) / (2 * f))
    for i in range(n):
        b.box(left + .1 * f + i * 2 * f, top + h - 1.9 * f, f, f, "s")
    money(3.2, top + h + 3.4, 12)

    y, gap = low, 1.9 * f
    k = w / (BOX[2] - BOX[0])
    edges = [0, *[(c - BOX[0]) * k for c in CUTS], w]
    for i, (a, c) in enumerate(zip(edges, edges[1:])):
        part = [round(a * S), 0, round(c * S), art.size[1]]
        b.im.paste(art.crop(part), (round((mid - w / 2 + a + (i - 1.5) * gap) * S), round(y * S)), mask.crop(part))
    b.box(left, y + h * 860 / 872, w + 5.2 * f, .9 * f)
    money(20.4, y + h + 4.6, 9)
    return b.image()
