"""Thumbnail for "Universal basic income in India: An idea whose time has not come" (2017-02-12).

Shows: four homes in a row, a hut, a small house, a villa and a block of flats, with a coin coming down on each.
Three of the coins are real. The fourth is only a dotted outline.

Yellow: the three coins there is money for.

Finding: paying everybody costs more than the whole revenue of the central government. The article: "If we
deliver $0.5/day to everyone in India, this is an expenditure of $238 billion/year at the current Indian
population of 1.3 billion. This is 11.9% of GDP/year. For a country where the total revenue of the central
government is 9% of GDP, this is completely out of reach." Nine is about three quarters of 11.9, so three coins
of four are there, even if the government spent on nothing else.

The real picture: a quarter anna of the East India Company, 1858, reverse, photograph by 5snake5, 18 November
2019, CC0, Wikimedia Commons. Cut out and recoloured; the same coin is used three times.
https://commons.wikimedia.org/wiki/File:East_India_Company,_One_Quarter_Anna_1858_-_reverse.jpg

Illustrative: the four homes stand for everybody, rich and poor, and which of them goes without means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/universal-basic-income-in-india-idea"
PAPER = "blush"
KIND = "real picture"
CREDIT = "A quarter anna coin of the East India Company, 1858. Photograph by 5snake5, 2019, CC0, via Wikimedia Commons, changed."
ALT = ("A hut, a small house, a villa and a block of flats in a row. A yellow coin is coming down on each of the first "
       "three, and over the last there is only the dotted outline of a coin.")

WORK = tl.CACHE / "universal-basic-income-in-india-idea"
S = tl.U * tl.SS
NAME = "East India Company, One Quarter Anna 1858 - reverse.jpg"
COIN = (641, 641, 596)                                           # its middle and radius on a copy 1280 wide


def picture():
    f = next(iter((WORK / "sources").glob("*anna-1858*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 1280)


def coin(b, cx, cy, r):
    """The quarter anna, r cells in radius, in yellow with its relief in black."""
    im = picture()
    q = im.size[0] / 1280
    x, y, c = (v * q for v in COIN)
    n = round(2 * r * S)
    im = im.crop((round(x - c), round(y - c), round(x + c), round(y + c))).resize((n, n), Image.LANCZOS)
    g = tl.lum(im)
    g = tl.soft(np.clip(.5 + (g - tl.soft(g, r * 8)) * 3.2, 0, 1), 2.2)
    p = b.p
    arr = tl.poster(g, (.36, .44), (p["m"], tl.mix(p["m"], p["y"], .6), p["y"]))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, n - 1, n - 1], fill=255)
    at = [round(v * S) for v in (cx - r, cy - r, cx + r, cy + r)]
    b.im.paste(Image.fromarray(arr), at[:2], mask)
    b.d.ellipse(at, outline=p["y"], width=round(.5 * S))


def homes(b, xs, y, z):
    """The four homes standing on y, each about 12 z wide, with its left side at xs."""
    R = lambda x, u, v, w, h, k="m": b.box(x + u * z, y - v * z, w * z, h * z, k)
    P = lambda x, pts, k="m": b.poly([(x + u * z, y - v * z) for u, v in pts], k)
    x = xs[0]                                                    # a hut: a deep roof of thatch on low walls
    R(x, 1.6, 5, 8.8, 5, "s"); R(x, 4.8, 3.8, 2.4, 3.8)
    P(x, [(0, 4.4), (2.6, 10.4), (9.4, 10.4), (12, 4.4)])
    x = xs[1]                                                    # a small house under a pitched roof
    R(x, 1, 7, 10, 7); P(x, [(0, 6.8), (6, 12.6), (12, 6.8)])
    R(x, 2.6, 5.4, 2.4, 2.4, "g"); R(x, 6.8, 5.4, 2.6, 5.4, "g")
    x = xs[2]                                                    # a villa with a terrace
    R(x, 0, 6.4, 12, 6.4); R(x, 3.4, 12, 8.6, 6); R(x, 2.8, 12.8, 9.8, 1)
    for u, v in ((4.9, 10.2), (8.3, 10.2)):
        R(x, u, v, 2.2, 2.6, "g")
    R(x, 1.3, 4.9, 2.2, 2.4, "g"); R(x, 5, 4.9, 2.2, 4.9, "g"); R(x, 8.6, 4.9, 2.2, 2.4, "g")
    x = xs[3]                                                    # a block of flats
    R(x, 1, 17.4, 10, 17.4)
    for r in range(5):
        for c in range(3):
            if (r, c) != (4, 1):
                R(x, 2.3 + c * 2.7, 16 - r * 3.3, 1.9, 1.9, "g")
    R(x, 5, 2.9, 1.9, 2.9, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        xs, y, z, r, cs = (5, 19, 33, 47), 55, 1, 5.6, (27.5, 19.5, 25.5, 17)
    else:
        xs, y, z, r, cs = (5.5, 20, 34.5, 49), 31.5, .8, 4.2, (14.2, 11.6, 13.2, 9)
    homes(b, xs, y, z)
    b.box(3, y, b.cols - 6, 1)
    t = .8 if shape == "square" else .65
    for i, (x, cy) in enumerate(zip(xs, cs)):
        cx = x + 6 * z
        if i < 3:
            coin(b, cx, cy, r)
        else:                                                    # the one there is no money for
            n = 22
            for j in range(n):
                a = 2 * np.pi * (j + .5) / n
                b.box(cx + (r - t / 2) * np.cos(a) - t / 2, cy + (r - t / 2) * np.sin(a) - t / 2, t, t)
            continue
        for u, n in ((-.5, 2), (0, 3), (.5, 2)):                 # its fall: a few squares in the air behind it
            for j in range(n):
                b.box(cx + u * r - t / 2, cy - r * (1 - u * u) ** .5 - (1.6 + j * 1.9) * t / .8 - t / 2, t, t, "y")
    return b.image()
