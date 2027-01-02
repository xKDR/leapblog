"""Thumbnail for "Questions of law in demonetisation" (2016-11-18).

Shows: a real old book of statutes, closed, with three page markers sticking out of it. Each marker carries a
question mark. A banknote is drawn on the cover.

Yellow: the three markers, the three questions of law that the debate had left out.

Finding: the debate on withdrawing the old notes was about economics and administration, and three questions of
law were left open. The article: "In addition, we feel there are three important questions of law which
deserve attention".

The real picture: "Statutes and orders of the most ancient and most noble Order of the Thistle", upper cover,
a 19th century binding, British Library, shelfmark C.64.h.4, CC0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Statutes_and_orders_of_the_most_ancient_and_most_noble_Order_of_the_Thistle,_-_Upper_cover_(C64h4).jpg

Illustrative: the book holds the statutes of a Scottish order and stands for law in general. The note and the
markers are drawn. Three markers are the three questions in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/questions-of-law-in-demonetisation"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Binding of Statutes and orders of the most ancient and most noble Order of the Thistle, 19th century, British Library, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old tooled law book with a banknote on its cover. Three yellow page markers stick out of it, each with a question mark."

WORK = tl.CACHE / "questions-of-law-in-demonetisation"
S = tl.U * tl.SS
COVER = (66, 52, 1578, 2438)                                              # the cover on the picture 1920 wide
ASK = (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#..")
# book: left, top, height; markers: how far they stick out, height, tops; size of a question mark's pixel
LAYOUT = {"square": dict(book=(10.6, 6.5, 51), out=10.6, tall=9.4, tops=(11.4, 27.3, 43.2), px=.95),
          "wide": dict(book=(19.5, 2.7, 30.6), out=6.8, tall=6, tops=(5.5, 15, 24.5), px=.6)}


def picture():
    """The photograph, from the cache when it is there: a redraw then needs no network."""
    kept = next((WORK / "sources").glob("commons-statutes-and-orders*"), None)
    return Image.open(kept).convert("RGB") if kept else tl.commons(
        "File:Statutes and orders of the most ancient and most noble Order of the Thistle, - Upper cover (C64h4).jpg", WORK, 1920)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, (x, y, h), px = b.p, at["book"], at["px"]
    w = h * (COVER[2] - COVER[0]) / (COVER[3] - COVER[1])
    im = picture().crop(COVER).resize((round(w * S), round(h * S)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2)
    tone = tl.poster(g, (.33, .47), (p["m"], tl.mix(p["m"], p["s"], .6), p["s"]))
    for top in at["tops"]:                                                # the markers, drawn first so that they come out from under the cover
        b.box(x + w - 2, top, at["out"] + 2, at["tall"], "y")
        left = x + w + at["out"] / 2 - 2.5 * px
        for j, row in enumerate(ASK):
            for i, ch in enumerate(row):
                if ch == "#":
                    b.box(left + i * px, top + at["tall"] / 2 + (j - 3.5) * px, px + .02, px + .02, "m")
    b.im.paste(Image.fromarray(tl.clean(tone, 5)), (round(x * S), round(y * S)))
    cx, cy, nw, nh = x + w * .523, y + h * .505, w * .44, w * .23          # the note, on the plain panel of the cover
    t = nh * .1
    b.box(cx - w * .25, cy - h * .34, w * .5, h * .68, "m")
    b.frame(cx - w * .25, cy - h * .34, w * .5, h * .68, "s", t * .5)
    b.box(cx - nw / 2, cy - nh / 2, nw, nh, "g")
    b.frame(cx - nw / 2 + t, cy - nh / 2 + t, nw - 2 * t, nh - 2 * t, "m", t * .8)
    b.dot(cx, cy, nh * .22, "m")
    for s in (-1, 1):
        b.box(cx + s * nw * .32 - t * .8, cy - t * .8, t * 1.6, t * 1.6, "m")
    return b.image()
