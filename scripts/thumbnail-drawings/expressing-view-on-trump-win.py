"""Thumbnail for "Expressing a view on a Trump win" (2016-11-07).

Shows: the White House in about 1901. Above it a price line runs to a fork, the day of the vote. From there one
branch goes up and a dotted one goes down.

Yellow: the branch that rises, the dollar and gold if Donald Trump wins.

Finding: a trader who expects a Trump win should expect the dollar and gold to rise and Indian shares to fall. The
article: "A Trump win could boost the USD due a 'safe haven' effect", "A Trump win will likely lead to a rise in
Gold prices", and with more uncertainty "flows into EMs will go down, and that's bad for Nifty".

The real picture: "The White House, Washington c1901 (panorama)", joined from three photographs by the Detroit
Publishing Co., about 1901, Library of Congress, public domain, Wikimedia Commons. The house is cut out and
recoloured, its windows are darkened and the garden in front is left out.
https://commons.wikimedia.org/wiki/File:The_White_House,_Washington_c1901_(panorama).jpg

Illustrative: the lines are not real prices. The article was written the day before the vote and gives views, not
results.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/expressing-view-on-trump-win"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The White House, Washington, about 1901, from photographs by the Detroit Publishing Co., Library of Congress, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "The White House in an old photograph. Above it a black line forks into a yellow arrow going up and a dotted arrow going down."

WORK = tl.CACHE / "expressing-view-on-trump-win"
S = tl.U * tl.SS
PART = (1350, 200, 2500, 900)                                             # the house on the picture 3840 wide
# the outline of the house, in the pixels of that part
HOUSE = [(170, 441), (170, 244), (162, 240), (162, 233), (168, 201), (392, 197), (392, 158), (419, 158), (419, 195), (446, 195), (456, 184),
         (456, 153), (532, 153), (612, 125), (694, 153), (768, 153), (768, 184), (780, 195), (800, 195), (800, 159), (827, 159), (827, 197),
         (1048, 202), (1056, 234), (1056, 241), (1049, 245), (1049, 441)]
WINDOWS = (217.5, 286, 355, 426, 528, 695, 798, 867.5, 935.5, 1003)
LAYOUT = {"square": dict(house=(3.5, 55.4, 57), past=[(6, 22), (10.5, 18.5), (14, 21), (19, 15.5), (23, 19.5), (27.5, 15), (32, 18)],
                         up=[(32, 18), (36.5, 12.5), (41, 15), (47, 8.5), (50.5, 11), (57, 5)], down=[(32, 18), (57, 27)], t=1.2, r=1.9),
          "wide": dict(house=(3.4, 32, 36), past=[(4, 9.6), (8.5, 6.6), (12.5, 9), (17, 5.4), (21, 8.4), (25.5, 4.6), (30, 9.6), (34, 6.8), (38.5, 11.5)],
                       up=[(38.5, 11.5), (42.5, 7.6), (46, 10), (51, 5.4), (54, 7.6), (59.4, 3.4)], down=[(38.5, 11.5), (59.4, 25)], t=1.1, r=1.7)}


def picture():
    """The photograph, from the cache when it is there: a redraw then needs no network."""
    kept = next((WORK / "sources").glob("commons-the-white-house*"), None)
    return Image.open(kept).convert("RGB") if kept else tl.commons("File:The White House, Washington c1901 (panorama).jpg", WORK, 3840)


def head(b, a, z, r, k):
    """An arrowhead at z on a line that comes from a."""
    v = np.array(z, float) - a
    v /= np.hypot(*v)
    n = np.array([-v[1], v[0]])
    b.poly([tuple(z + v * r * 1.5), tuple(z - v * r * .6 + n * r * 1.35), tuple(z - v * r * .6 - n * r * 1.35)], k)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, (x, foot, w) = b.p, at["house"]
    left, right, low = 162, 1056, 439
    k = w / (right - left) * S
    im = picture().crop(PART)
    im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.BICUBIC)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon([(u * k, v * k) for u, v in HOUSE], fill=255)
    d = ImageDraw.Draw(im)
    for u in WINDOWS:                                                      # the windows again, all of them dark
        for v0, v1 in ((278, 326), (370, 431)):
            if not (v0 == 278 and u in (528, 695)):
                d.rectangle([(u - 11.5) * k, v0 * k, (u + 11.5) * k, v1 * k], fill=(0, 0, 0))
                d.rectangle([(u - 11.5) * k, ((v0 + v1) / 2 - 1) * k, (u + 11.5) * k, ((v0 + v1) / 2 + 1) * k], fill=(120, 120, 120))
    g = tl.soft(tl.lum(im), 3)
    tone = tl.poster(g, (.36, .62, .84), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"]))
    b.im.paste(Image.fromarray(tl.clean(tone, 7)), (round(x * S - left * k), round(foot * S - low * k)), mask)
    b.box(x - .8, foot - .1, w + 1.6, 1.1, "m")
    t, r = at["t"], at["r"]
    b.line(at["past"], t, "m")
    b.line(at["up"], t * 1.25, "y")
    head(b, at["up"][-2], at["up"][-1], r, "y")
    (x0, y0), (x1, y1) = at["down"]
    n = round(np.hypot(x1 - x0, y1 - y0) / (t * 1.75))
    for i in range(1, n):
        b.box(x0 + (x1 - x0) * i / n - t / 2, y0 + (y1 - y0) * i / n - t / 2, t, t, "m")
    head(b, at["down"][0], at["down"][1], r, "m")
    b.dot(x0, y0, t * 1.15, "m")
    return b.image()
