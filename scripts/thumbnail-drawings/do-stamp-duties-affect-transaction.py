"""Do stamp duties affect transaction volumes? A study of real estate transactions in Mumbai (23 May 2020).

Shows   Three real Indian duty stamps, for two, four and eight annas, each costing more than the last, with the
        same house on each. The wide picture sets them in rising steps.
Yellow  The houses: property sales, unchanged while the duty goes up.
Finding "We did not observe any immediate decreases in transaction volumes in Mumbai pursuant to increases in
        stamp duties." The article counts three relevant changes for sales, so three stamps.
Picture Special adhesive revenue stamps of two, four and eight annas, Government of India, 1868. Public domain,
        Wikimedia Commons: File:Five India 1868 Special Adhesive Revenue Stamps.jpg
Illustrative  The stamps are not Mumbai's of today and their values are not the article's rates: each step here
        doubles, and the real steps were small. Our house covers the head of Queen Victoria on each.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/05/do-stamp-duties-affect-transaction"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Special adhesive revenue stamps of two, four and eight annas, Government of India, 1868, public domain, via Wikimedia Commons, changed."
ALT = "Three old Indian duty stamps of rising value, each with the same house on a yellow disc."
WORK = tl.CACHE / "do-stamp-duties-affect-transaction"
S = tl.U * tl.SS
STAMPS = "File:Five India 1868 Special Adhesive Revenue Stamps.jpg"


def house(b, cx, top, k):
    """A plain house 9k wide and 9k tall, centred on cx: pixel roof in steps and one door."""
    for i in range(5):
        b.box(cx - (i + .5) * k, top + i * .9 * k, (2 * i + 1) * k, .92 * k, "m")
    b.box(cx - 3.7 * k, top + 4.4 * k, 7.4 * k, 4.6 * k, "m")
    b.box(cx - 1.05 * k, top + 5.8 * k, 2.1 * k, 3.2 * k, "y")


def stamps(w, p):
    """The two, four and eight anna stamps, each w cells wide, with their masks."""
    im = tl.commons(STAMPS, WORK, 1920)
    k = im.size[0] / 900
    boxes = [(8, 4, 440, 182), (466, 4, 892, 182), (8, 212, 436, 391)]
    arts = []
    for box, low in zip(boxes, (12, 4, 3)):
        part = im.crop(tuple(round(v * k) for v in box))
        g = tl.lum(part)
        solid = tl.soft((g > .36).astype(np.float32), 2) > .5
        m = Image.fromarray(((~solid) * 255).astype(np.uint8))
        m = Image.fromarray(np.pad(np.asarray(m), 2, constant_values=255)).copy()
        ImageDraw.floodfill(m, (0, 0), 90)
        m = np.asarray(m)[2:-2, 2:-2] != 90
        ys, xs = np.where(m)
        y0, y1 = np.percentile(ys, (.05, 99.95)); x0, x1 = np.percentile(xs, (.05, 99.95))
        c = (int(x0), int(y0), int(x1) + 1, int(y1) + 1)
        part, m = part.crop(c), Image.fromarray((m * 255).astype(np.uint8)).crop(c)
        size = (round(w * S), round(w * S * part.size[1] / part.size[0]))
        part, m = part.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
        g = tl.lum(part)
        lo, hi = np.percentile(g[np.asarray(m) > 200], (low, 97))
        g = np.clip((g - lo) / (hi - lo), 0, 1)
        m = m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 140 else 0)
        inner = np.asarray(m.resize((size[0] // 4, size[1] // 4)).filter(ImageFilter.MinFilter(9)).resize(size)) > 127
        g[~inner] = 1                                                # the white edge of the paper, clean of shadow
        arts.append((Image.fromarray(tl.ramp(tl.soft(g, 1), [(0, p["m"]), (.3, p["m"]), (.72, p["g"]), (1, p["g"])])), m))
    return arts


def draw(shape):
    b = tl.Board(shape, PAPER)
    b.box(0, 0, b.cols, b.rows, "s")
    w = 43.0 if shape == "square" else 29.0
    arts = stamps(w, b.p)
    hs = [a.size[1] / S for a, _ in arts]
    if shape == "square":                                             # one above the other
        gap = 2.3
        y = (64 - sum(hs) - 2 * gap) / 2
        spots = []
        for h in hs:
            spots.append(((64 - w) / 2, y)); y += h + gap
    else:                                                             # rising steps, left to right
        xs = (2.5, (64 - w) / 2, 64 - 2.5 - w)
        step = (36 - 3 - hs[0]) / 2
        spots = [(x, 36 - 1.5 - hs[0] - i * step) for i, x in enumerate(xs)]
        spots = [(x, y + (hs[0] - h) / 2) for (x, y), h in zip(spots, hs)]
    f = w / 43.0
    for (art, m), h, (x, y) in zip(arts, hs, spots):
        b.im.paste(art, (round(x * S), round(y * S)), m)
        cx, cy = x + w / 2, y + h / 2
        b.dot(cx, cy, 8.1 * f, "g"); b.dot(cx, cy, 7.5 * f, "y")
        house(b, cx, cy - 5.2 * f, 1.08 * f)
    return b.image()
