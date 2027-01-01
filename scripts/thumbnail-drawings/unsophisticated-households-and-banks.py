"""Unsophisticated households and banks versus securities (22 April 2019).

Shows: a ten rupee note of the Bank of Bengal, 1857, and below it a share-price chart of eight candles whose
next price, in two dotted boxes, may be high or low.
Yellow: the band of the note that carries "I promise to pay the bearer on demand". A bank makes a promise
and a share does not.
Finding: "A key difference on the stock market or the bond market is the lack of a promise."
The real picture: "Bank of Bengal, 10 rupees, 1857", public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Bank_of_Bengal,_10_rupees,_1857.jpg
Illustrative: the article is about bank deposits and this is a bank note. The chart is made up. The note's
corner is cut away in the original; its engraved figures are part of the note.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/04/unsophisticated-households-and-banks"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Ten rupee note of the Bank of Bengal, Calcutta, 1857, public domain, via Wikimedia Commons, changed."
ALT = "An old ten rupee note of the Bank of Bengal with its promise to pay in yellow, above a share-price chart."
WORK = tl.CACHE / "unsophisticated-households-and-banks"


# the note's left, top and width; the chart's top and how much its heights are squeezed; the side of a dot of the
# boxes, the step between their rows, and the two boxes' tops below the chart's top
LAYOUT = {"square": (5, 5, 54, 45.5, 1, .6, 1.25, (.1, 7.9)),
          "wide": (13.5, 1.8, 37, 26.6, .62, .5, .82, (0, 4.6))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S, p = tl.U * tl.SS, b.p
    left, top0, across, base, sy, dot, rise, boxes = LAYOUT[shape]
    im = tl.commons("File:Bank of Bengal, 10 rupees, 1857.jpg", WORK, None)
    W = round(across * S)
    H = round(W * im.size[1] / im.size[0])
    k = W / im.size[0]
    im = im.resize((W, H), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2)
    paper = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W // 8, H // 8)).filter(ImageFilter.MaxFilter(41))
                       .filter(ImageFilter.GaussianBlur(14)).resize((W, H)), np.float32) / 255
    t = np.clip(g / paper, 0, 1)
    note = tl.ramp(t, [(.22, p["m"]), (.5, tl.mix(p["m"], p["s"], .6)), (.74, p["s"]), (.9, p["q"])])
    # the band that carries the words "I promise to pay the bearer on demand"
    y0, y1 = round(247 * k), round(413 * k)
    note[y0:y1] = tl.ramp(t[y0:y1], [(.18, p["m"]), (.36, tl.mix(p["m"], p["y"], .3)), (.56, p["y"])])
    cut = Image.new("L", im.size, 255)                    # the corner that was cut off when the note was cancelled
    ImageDraw.Draw(cut).polygon([(x * k, y * k) for x, y in ((543, 604), (552, 575), (572, 545), (590, 522), (612, 506), (660, 494), (760, 492), (1001, 491), (1001, 604))], fill=0)
    b.im.paste(Image.fromarray(note), (round(left * S), round(top0 * S)), cut)
    b.d = ImageDraw.Draw(b.im)
    # the chart: nobody promises the next price
    rows = ((8, 2), (5.6, 3.4), (7.2, 2.6), (3.4, 4.4), (1.2, 3.6), (3, 4.8), (6.4, 3), (4, 3.6))
    w, step = 3.6, 6.3
    for i, (top, h) in enumerate(rows):
        x, y = 5 + i * step, base + top * sy
        b.box(x + w / 2 - .3, y - 1.7 * sy, .6, (h + 3.4) * sy, "m")
        b.box(x, y, w, h * sy, "m")
    for off in boxes:                                     # the next price: it may be high, it may be low
        for j in range(4):
            for c in range(4):
                if j in (0, 3) or c in (0, 3):
                    b.box(5 + 8 * step + c * (w - .6) / 3, base + off + j * rise, .6, dot, "m")
    return b.image()
