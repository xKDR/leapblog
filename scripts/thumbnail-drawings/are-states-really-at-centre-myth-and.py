"""Thumbnail for "Are states really at the centre? Myth and reality" (2017-01-29).

Shows: an old Indian coin cut like a cake. A wedge of 42 per cent has been drawn out of it: the part of the
shared taxes that goes to the states. A thin slice at its edge is new. Beside it, along the rim, are seven
small squares for the rest of the jump, which was no gain.

Yellow: the thin slice, 3 per cent, which is all that the Finance Commission really added.

Finding: the states' share looked as if it jumped from 32 to 42 per cent, but other grants were folded into
it, so the real rise is small. The article: "Indeed, 42% tax devolution, as compared to the 32% recommended by
the previous Commission, looks a quantum jump." And, after counting the grants that were folded in (5.5 and
1.5 per cent of the divisible pool): "Thus, the increase actually is from 39% to 42%!"

The angles are drawn to these figures: 58 per cent stays, 39 per cent was the states' share before, and 3 per
cent is new. The seven squares are the seven points of other grants that were folded in, one square for each
point, standing over the same part of the rim.

The real picture: a quarter anna coin of British India, 1862, reverse, photograph by 5snake5, 28 December
2019, CC0, Wikimedia Commons. Recoloured and cut.
https://commons.wikimedia.org/wiki/File:India_-_British,_One_Quarter_Anna_1862_-_reverse.jpg
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/are-states-really-at-centre-myth-and"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A quarter anna coin of British India, 1862. Photograph by 5snake5, 2019, CC0, via Wikimedia Commons, changed."
ALT = ("An old Indian coin with a large wedge, a little under half of it, pulled out to the right. One thin slice at the "
       "edge of the wedge is yellow, and seven small squares follow it along the rim.")

WORK = tl.CACHE / "are-states-really-at-centre-myth-and"
S = tl.U * tl.SS
NAME = "India - British, One Quarter Anna 1862 - reverse.jpg"
COIN = (514, 498, 481)                                           # its middle and radius on a copy 1014 wide


def picture():
    f = next(iter((WORK / "sources").glob("*anna-1862-reverse*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 1014)


def coin(r, tones, cuts=(.42, .58)):
    """The coin, r cells in radius, as a square picture in the given tones."""
    im = picture()
    q = im.size[0] / 1014
    x, y, c = (v * q for v in COIN)
    n = round(2 * r * S)
    im = im.crop((round(x - c), round(y - c), round(x + c), round(y + c))).resize((n, n), Image.LANCZOS)
    g = tl.lum(im)
    g = np.clip(.5 + (g - tl.soft(g, r * 9)) * 2.2, 0, 1)        # what is lighter than its surroundings is the relief
    return tl.poster(tl.soft(g, 2), cuts, tones)


def wedge(b, im, cx, cy, r, a, z):
    """The part of the coin between two angles (degrees, clockwise from the top)."""
    n = im.shape[0]
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).pieslice([0, 0, n - 1, n - 1], a - 90, z - 90, fill=255)
    b.im.paste(Image.fromarray(im), (round((cx - r) * S), round((cy - r) * S)), mask)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    cx, cy, r, out, far = (30.6, 33, 23.5, 3.2, 4.2) if shape == "square" else (30.6, 18.8, 14, 2.4, 2.8)
    dark = coin(r, (p["m"], tl.mix(p["m"], p["s"], .45), p["s"]))
    mid = coin(r, (tl.mix(p["m"], p["s"], .5), p["s"], p["q"]))
    lit = coin(r, (tl.mix(p["m"], p["y"], .35), p["y"], p["y"]), (.16, .3))
    a0 = 90 - .42 * 180                                          # the wedge lies to the right, its middle at three o'clock
    new, old = (a0, a0 + .03 * 360), (a0 + .03 * 360, a0 + .42 * 360)
    wedge(b, dark, cx, cy, r, a0 + .42 * 360, a0 + 360)
    u, v = np.sin(np.radians(90)) * out, -np.cos(np.radians(90)) * out
    wedge(b, mid, cx + u, cy + v, r, *old)
    t = np.radians(sum(new) / 2)
    wedge(b, lit, cx + u + np.sin(t) * far, cy + v - np.cos(t) * far, r, *new)
    d = 1.1 if shape == "square" else .7
    for i in range(7):                                           # the other seven points of the jump
        t = np.radians(a0 + 3.6 * (3.9 + i))
        x, y = cx + u + np.sin(t) * (r + 1.9 * r / 23.5), cy - np.cos(t) * (r + 1.9 * r / 23.5)
        b.box(x - d / 2, y - d / 2, d, d)
    return b.image()
