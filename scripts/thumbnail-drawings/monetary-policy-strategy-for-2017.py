"""Thumbnail for "Monetary policy strategy for 2017" (2017-02-16).

Shows: a staircase going down. Its first three steps are small, and a dotted trail passes over them. Then
comes one very deep step, and at its foot stands a large percent sign, the mark of an interest rate. Its two
rings are real half rupee coins.

Yellow: the percent sign and the long fall to it, the large cut in the interest rate that is needed.

Finding: small cuts do little in India, so the cut has to be a large one. The article: "Mere 25 bps changes
have little impact. When monetary policy in India has to move, large moves are required. We feel that
substantial reductions of the short rate are required in 2017 in order to stay at the inflation target of
4%."

The real picture: a half rupee of British India, 1945, reverse, photograph by 5snake5, 28 December 2019, CC0,
Wikimedia Commons. Cut out and recoloured; the same coin is used twice.
https://commons.wikimedia.org/wiki/File:India_-_British,_Half_Rupee_1945_-_reverse.jpg

Illustrative: the heights of the steps are not rates, and the article gives no size for the large cut.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/monetary-policy-strategy-for-2017"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A half rupee coin of British India, 1945. Photograph by 5snake5, 2019, CC0, via Wikimedia Commons, changed.")
ALT = ("A staircase with three small steps and then one very deep one. A dotted trail runs down it to a large yellow "
       "percent sign, made of two coins and a bar, standing at the bottom.")

WORK = tl.CACHE / "monetary-policy-strategy-for-2017"
S = tl.U * tl.SS
NAME = "India - British, Half Rupee 1945 - reverse.jpg"
COIN = (332, 326, 308)                                           # its middle and radius on the picture, 664 wide

# steps: (left, right, top) of each tread; base: foot of the stairs; sign: centre and height of the percent sign
LAYOUT = {"square": dict(steps=((6, 13, 13), (13, 20, 15.5), (20, 27, 18), (27, 58, 51)), base=55, sign=(44.2, 36.2, 26.5)),
          "wide": dict(steps=((5, 13, 7), (13, 21, 9), (21, 29, 11), (29, 59, 29.5)), base=32.5, sign=(46, 17, 20.5))}


def picture():
    f = next(iter((WORK / "sources").glob("*half-rupee-1945*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 664)


def coin(b, cx, cy, r):
    """The half rupee, r cells in radius, in yellow with its relief in black."""
    im = picture()
    q = im.size[0] / 664
    x, y, c = (v * q for v in COIN)
    n = round(2 * r * S)
    im = im.crop((round(x - c), round(y - c), round(x + c), round(y + c))).resize((n, n), Image.LANCZOS)
    g = tl.lum(im)
    g = tl.soft(np.clip(.5 + (g - tl.soft(g, r * 9)) * 2.6, 0, 1), 1.8)
    p = b.p
    arr = tl.poster(g, (.28, .40), (p["m"], tl.mix(p["m"], p["y"], .6), p["y"]))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, n - 1, n - 1], fill=255)
    b.im.paste(Image.fromarray(arr), (round((cx - r) * S), round((cy - r) * S)), mask)
    b.d.ellipse([round((cx - r) * S), round((cy - r) * S), round((cx + r) * S), round((cy + r) * S)], outline=p["y"], width=round(.55 * S))


def percent(b, cx, cy, h):
    """A percent sign h cells high: two coins and a bar."""
    r = h * .235
    for sx, sy in ((-1, -1), (1, 1)):
        coin(b, cx + sx * h * .275, cy + sy * (h / 2 - r), r)
    w, a = h * .055, h * .34
    b.poly([(cx + a - w, cy - h / 2), (cx + a + w, cy - h / 2), (cx - a + w, cy + h / 2), (cx - a - w, cy + h / 2)], "y")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    steps, base = at["steps"], at["base"]
    e = 1.3 if shape == "square" else 1.1
    for x0, x1, y in steps:
        b.box(x0, y, x1 - x0, base - y, "s")
    low = base
    for x0, x1, y in steps[::-1]:                                # a black edge along every tread and down every step
        b.box(x0, y, x1 - x0, e); b.box(x1 - e, y, e, low - y + (e if low < base else 0))
        low = y
    b.box(steps[0][0], steps[0][2], e, base - steps[0][2]); b.box(steps[0][0], base - e, steps[-1][1] - steps[0][0], e)
    t, up = .95, 2.6
    for x0, x1, y in steps[:-1]:                                 # the trail over the small steps
        for i in range(3):
            b.box(x0 + (i + .5) * (x1 - x0) / 3 - t / 2, y - up, t, t)
    n = round((steps[-1][2] - 1.6 - (steps[-2][2] - up)) / 2.4)
    for i in range(n + 1):                                       # and the long fall
        b.box(steps[-1][0] + .75, steps[-2][2] - up + i * (steps[-1][2] - 1.75 - steps[-2][2] + up) / n, t, t, "y")
    percent(b, *at["sign"])
    return b.image()
