"""The rise of government-funded health insurance in India (21 January 2019).

Shows   A hospital in Calcutta under a large umbrella, the usual sign for insurance, with one square for each of the
        48 schemes: in two rows below it (square), or in a block beside it (wide).
Yellow  The umbrella: the insurance that government now pays for.
Finding "By early 2018, there were 48 Government Funded Health Insurance Schemes."
Picture "New Eden Hospital for Women and Children, Calcutta", engraving, 1882, artist unknown, public domain, via
        Wikimedia Commons. Cut out, put in flat tones, a passer-by painted out. The cross and umbrella are drawn.
Limits  The hospital is from British rule and is not one of those the schemes pay. Its right side runs off the
        engraving, so in both shapes it runs off the picture there.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/01/the-rise-of-government-funded-health"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("New Eden Hospital for Women and Children, Calcutta. Engraving, 1882, artist unknown, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An engraving of a Calcutta hospital under a large yellow umbrella, with forty-eight small squares."

WORK = tl.CACHE / "the-rise-of-government-funded-health"
S = tl.U * tl.SS
HOSPITAL = 'File:"New Eden Hospital for Women and Children, Calcutta," an engraving, 1882.jpg'
WALLS = [(22, 195), (25, 125), (55, 125), (60, 103), (100, 106), (102, 133), (125, 120), (145, 133), (148, 99), (190, 97), (195, 120),
         (228, 118), (230, 106), (310, 98), (312, 132), (345, 120), (362, 105), (395, 105), (425, 138), (430, 106), (475, 104), (478, 158),
         (512, 163), (515, 115), (555, 115), (560, 96), (600, 93), (660, 96), (664, 118), (685, 120), (688, 96), (765, 93), (768, 114),
         (812, 113), (815, 96), (895, 98), (905, 116), (935, 113), (965, 123), (970, 100), (1032, 100), (1035, 122), (1085, 118), (1090, 140),
         (1130, 102), (1280, 100), (1280, 690), (1110, 708), (1080, 712), (1080, 760), (765, 806), (560, 791), (500, 768), (495, 698),
         (330, 706), (230, 710), (45, 665), (20, 345)]


def umbrella(b, cx, top, rx, ry, k="y", t=.7):
    """A canopy rx wide each way and ry high, with a scalloped edge and three ribs."""
    base = top + ry
    im = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(im)
    d.pieslice([(cx - rx) * S, top * S, (cx + rx) * S, (top + 2 * ry) * S], 180, 360, fill=255)
    w = rx / 2
    for i in range(4):
        x = cx - rx + i * w
        d.ellipse([x * S, (base - w * .2) * S, (x + w) * S, (base + w * .2) * S], fill=0)
    b.im.paste(Image.new("RGB", b.im.size, b.col(k)), (0, 0), im)
    b.box(cx - 1, top - 2.2, 2, 3, "m")
    for u in (-rx / 2, 0, rx / 2):
        b.line([(cx + u * math.sin(a), base - ry * math.cos(a)) for a in np.linspace(0, math.pi / 2, 90)], t, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    sq = shape == "square"
    im = tl.commons(HOSPITAL, WORK, 1280)
    x0 = 20
    # the picture's left edge, its width and the ground line, in cells
    left, wide, ground = (0, 64, 54.6) if sq else (27.2, 36.8, 32.6)
    k = wide * S / 1260
    size = (round(wide * S), round(960 * k))
    g = tl.soft(tl.lum(im.crop((x0, 0, 1280, 960)).resize(size, Image.LANCZOS)), 3.2 * wide / 64)
    art = tl.clean(tl.poster(g, (.33, .55, .74), (b.p["m"], b.p["s"], b.p["q"], b.p["g"])), 9 if sq else 5)
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([((x - x0) * k, y * k) for x, y in WALLS], fill=255)
    art = Image.fromarray(art)
    ImageDraw.Draw(art).rectangle([(568 - x0) * k, 748 * k, (592 - x0) * k, 800 * k], fill=b.p["m"])      # a passer-by
    b.im.paste(art, (round(left * S), round(ground * S - 806 * k)), m)
    b.box(0, ground, 64, .8, "m")
    plus = lambda cx, cy, s: (b.box(cx - s / 2, cy - s * .17, s, s * .34, "g"), b.box(cx - s * .17, cy - s / 2, s * .34, s, "g"))
    if sq:
        umbrella(b, 32, 5, 26, 12.6)
        b.box(25, 31, 14, 14, "g"); b.box(26, 32, 12, 12, "m"); plus(32, 38, 8.4)
        for i in range(48):
            b.box(4 + (i % 24) * 2.374, 57.4 + (i // 24) * 2.5, 1.4, 1.4, "m")
    else:
        cx = left + wide / 2
        umbrella(b, cx, 3.4, 17, 8.4, t=.55)
        b.box(cx - 4.5, 18.5, 9, 9, "g"); b.box(cx - 3.8, 19.2, 7.6, 7.6, "m"); plus(cx, 23, 5.4)
        for i in range(48):                                   # six across, eight down, standing on the ground line
            b.box(5 + (i % 6) * 3, 9.3 + (i // 6) * 2.9, 1.8, 1.8, "m")
    return b.image()
