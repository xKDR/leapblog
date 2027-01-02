"""Thumbnail for "Surgical strike on old Rs.500,1000 notes" (2016-11-09).

Shows: a real surgeon's scalpel cutting a banknote in two. The cut is open behind the blade, and dotted where it
has still to go.

Yellow: the old note.

Finding: withdrawing the old notes hurts people who hold piles of them, and does little to black money or
corruption. The article: "This is a surgical strike against the people who have inventories of the old notes
that can't be shown to the authorities."

The real picture: "Steel and ivory amputation set, London, England, 1866-1871", made by Arnold & Sons, photograph
by the Science Museum, London, Wellcome Collection L0057275, CC BY 4.0, Wikimedia Commons. Only the small scalpel
beside the case is used, cut out, recoloured and given an outline.
https://commons.wikimedia.org/wiki/File:Steel_and_ivory_amputation_set,_London,_England,_1866-1871_Wellcome_L0057275.jpg

Illustrative: the note is drawn and copies no real one. The scalpel is far larger than it would be beside a note.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/surgical-strike-on-old-rs5001000-notes"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A scalpel from an amputation set by Arnold and Sons, London, 1866-71, Science Museum, London, Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "An old surgeon's scalpel cutting a yellow banknote in two. A dotted line shows where the cut will go."

WORK = tl.CACHE / "surgical-strike-on-old-rs5001000-notes"
S = tl.U * tl.SS
PART, POINT = (420, 890, 860, 1440), (446, 1417)                          # the scalpel, and its point, on the picture 3840 wide
# note: left, top, width, height; cut: where it runs across; tip: how far down the point has come; k: cells for 1000 pixels of the picture; turn
LAYOUT = {"square": dict(note=(6, 27, 50, 28), cut=29, tip=42.5, k=75, turn=0),
          "wide": dict(note=(7, 11, 36, 20), cut=24, tip=21.5, k=62, turn=-24)}


def picture():
    """The photograph, from the cache when it is there: a redraw then needs no network."""
    kept = next((WORK / "sources").glob("commons-steel-and-ivory*"), None)
    return Image.open(kept).convert("RGB") if kept else tl.commons(
        "File:Steel and ivory amputation set, London, England, 1866-1871 Wellcome L0057275.jpg", WORK, 3840)


def scalpel(b, x, y, k, turn):
    """The scalpel with its point at x, y."""
    im = picture().crop(PART)
    f = k / 1000 * S
    im = im.resize((round(im.size[0] * f), round(im.size[1] * f)), Image.BICUBIC)
    px, py = (POINT[0] - PART[0]) * f, (POINT[1] - PART[1]) * f
    pad = round(18 * S)
    big = Image.new("RGB", (im.size[0] + 2 * pad, im.size[1] + 2 * pad), (0, 0, 0))
    big.paste(im, (pad, pad))
    big = big.rotate(turn, Image.BICUBIC, center=(px + pad, py + pad))
    g = tl.soft(tl.lum(big), 6)
    a, mx, my = np.radians(turn), .5 * im.size[0] - px, .46 * im.size[1] - py
    on = px + pad + mx * np.cos(a) + my * np.sin(a), py + pad - mx * np.sin(a) + my * np.cos(a)    # a place on the handle
    m = Image.fromarray(((g > .17) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 120 else 0)
    hole = m.copy()
    ImageDraw.floodfill(hole, (0, 0), 90)                                  # the dark collar between blade and handle is part of it
    m = Image.fromarray(((np.asarray(hole) != 90) * 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(m, tuple(round(v) for v in on), 120)               # this scalpel alone: a bigger knife lies beside it
    m = Image.fromarray(((np.asarray(m) == 120) * 255).astype(np.uint8))
    rim = m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 if v > 22 else 0)
    p = b.p
    tone = tl.poster(g, (.34, .52, .74), (p["m"], tl.mix(p["m"], p["s"], .6), p["s"], p["g"]))
    at = round(x * S - px - pad), round(y * S - py - pad)
    b.im.paste(p["m"], at, rim)
    b.im.paste(Image.fromarray(tl.clean(tone, 9)), at, m)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h = at["note"]
    cut, tip = at["cut"], at["tip"]
    t = h * .07
    b.box(x, y, w, h, "y")
    b.frame(x + t, y + t, w - 2 * t, h - 2 * t, "m", t * .8)
    b.dot(cut, y + h / 2, h * .24, "m"); b.dot(cut, y + h / 2, h * .15, "y")
    for s in (0, 1):                                                       # the two squares that stand for the value
        u = x + h * .24 + s * (w - h * .48 - h * .14)
        b.box(u, y + h * .43, h * .14, h * .14, "m")
    gap = h * .055
    b.poly([(cut - gap * 1.5, y - .1), (cut + gap * 1.5, y - .1), (cut + .15, tip), (cut - .15, tip)], "g")
    d = h * .045
    for i in range(3):                                                     # where the cut has still to go
        b.box(cut - d / 2, y + h * (.765 + i * .075), d, d, "m")
    b.box(cut - d / 2, y + h - t * 1.8 - .02, d, t * .8 + .04, "y")
    scalpel(b, cut, tip, at["k"], at["turn"])
    return b.image()
