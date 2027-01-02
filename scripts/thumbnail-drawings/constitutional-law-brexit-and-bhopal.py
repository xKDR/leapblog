"""Thumbnail for "Constitutional law, Brexit and the Bhopal encounter" (2016-11-05).

Shows: the Houses of Parliament in London in 1852. A marked ballot paper is on its way to them and is stopped
by a lowered barrier.

Yellow: the ballot paper, the vote of the majority in the referendum of June 2016.

Finding: a majority cannot set aside a law that Parliament has made; only Parliament can. The article: "Both the
executive and the majority cannot override a law made in Parliament by the elected representatives."

The real picture: "The New Houses of Parliament", lithograph by Thomas Picken after Edmund Walker, printed by Day
& Son, 1852, British Museum 1880,1113.5915, public domain, Wikimedia Commons. The palace is cut out of its sky and
river and recoloured.
https://commons.wikimedia.org/wiki/File:The_New_Houses_of_Parliament_(BM_1880,1113.5915).jpg

Illustrative: the ballot paper is drawn and copies no real one. The barrier stands for the law.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/constitutional-law-brexit-and-bhopal"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The New Houses of Parliament, lithograph by Thomas Picken after Edmund Walker, 1852, public domain, via Wikimedia Commons, "
          "changed.")
ALT = "The Houses of Parliament in London in an old print. Below them a marked yellow ballot paper is stopped by a lowered barrier."

WORK = tl.CACHE / "constitutional-law-brexit-and-bhopal"
S = tl.U * tl.SS
PART = (212, 375, 1656, 922)                                              # the palace on the picture 1920 wide
# palace: left, top, width; barrier: left, top, width, height; ballot: left, top, width, height
LAYOUT = {"square": dict(house=(4, 5.2, 56), bar=(3.4, 30.4, 57.2, 3.4), paper=(19.5, 41, 25, 18.4)),
          "wide": dict(house=(3.4, 9.6, 35), bar=(41.2, 5.5, 2.6, 25), paper=(49.6, 12, 11.6, 12))}


def picture():
    """The print, from the cache when it is there: a redraw then needs no network."""
    kept = next((WORK / "sources").glob("commons-the-new-houses*"), None)
    return Image.open(kept).convert("RGB") if kept else tl.commons("File:The New Houses of Parliament (BM 1880,1113.5915).jpg", WORK, 1920)


def palace(p, w):
    """The palace w cells wide, in flat tones, with the sky cut away."""
    im = picture().crop(PART)
    g = tl.lum(im)
    edge = tl.soft(g, 1) - tl.soft(g, 40) < -.05                           # the lines of the print, darker than what is round them
    m = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(13))
    a = np.asarray(m) > 0
    a[-3:] = True
    m = Image.fromarray((a * 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(m, (2, m.size[1] - 1), 99)                         # only what stands on the ground: specks in the sky go
    a = np.asarray(m) == 99
    a = np.maximum.accumulate(a, axis=0)                                   # everything below the roof line is the building
    m = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    size = round(w * S), round(w * S * im.size[1] / im.size[0])
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize(size, Image.LANCZOS), np.float32) / 255
    g = tl.soft(.55 + (g - tl.soft(g, 90)) * 1.5 + (tl.soft(g, 90) - g.mean()) * .6, 2)
    tone = tl.poster(g, (.43, .60), (p["m"], tl.mix(p["m"], p["s"], .7), p["q"]))
    return Image.fromarray(tl.clean(tone, 5)), m.resize(size, Image.LANCZOS).point(lambda v: 255 if v > 120 else 0)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    x, y, w = at["house"]
    im, mask = palace(b.p, w)
    b.im.paste(im, (round(x * S), round(y * S)), mask)
    foot = y + im.size[1] / S
    b.box(x - .6, foot - .1, w + 1.2, 1, "m")
    x, y, w, h = at["bar"]                                                 # the barrier: a striped pole between two posts
    b.box(x, y, w, h, "m")
    n = 13
    if w > h:
        u = (w - 2) / n
        for i in range(1, n, 2):
            b.poly([(x + 1 + i * u + .7, y + .6), (x + 1 + (i + 1) * u + .7, y + .6), (x + 1 + (i + 1) * u - .7, y + h - .6), (x + 1 + i * u - .7, y + h - .6)], "g")
    else:
        u = (h - 2) / n
        for i in range(1, n, 2):
            b.poly([(x + .5, y + 1 + i * u + .5), (x + w - .5, y + 1 + i * u - .5), (x + w - .5, y + 1 + (i + 1) * u - .5), (x + .5, y + 1 + (i + 1) * u + .5)], "g")
    for i in range(3):                                                     # the way it was going
        if shape == "square":
            b.box(31.4, 34.9 + i * 2.05, 1.2, 1.2, "y")
        else:
            b.box(44.9 + i * 1.6, 17.55, .9, .9, "y")
    x, y, w, h = at["paper"]                                               # the ballot: two choices, the first one marked
    b.box(x, y, w, h, "y")
    c = h * .3
    for i in range(2):
        top = y + h * .5 - c - h * .06 + i * (c + h * .12)
        left = x + w - c - h * .14
        b.box(x + h * .14, top + c * .22, w - c - h * .42, c * .22, "m")
        b.box(x + h * .14, top + c * .62, (w - c - h * .42) * .62, c * .22, "m")
        b.frame(left, top, c, c, "m", c * .1)
        if i == 0:
            u = c * .12
            for j in range(-2, 3):
                for q in (j, -j):
                    b.box(left + c / 2 + (j - .5) * u, top + c / 2 + (q - .5) * u, u * 1.02, u * 1.02, "m")
    return b.image()
