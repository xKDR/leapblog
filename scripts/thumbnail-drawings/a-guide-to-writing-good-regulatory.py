"""A guide to writing good regulatory orders (13 March 2025).

Shows   A typewriter of 1890 with an order in four parts, each part ticked. In the square the order
        comes out of the machine; in the wide picture the finished order stands beside it.
Yellow  The four ticks, one for each set of requirements.
Finding "we identify four sets of requirements for better order writing: informational, structural,
        substantive, and stylistic."
Picture The Remington Standard Typewriter, from an advertisement in the Century Magazine, June 1890.
        Public domain (unknown artist, published 1890), Wikimedia Commons:
        File:Remington Standard Typewriter 1890.png
Note    The machine is American and is not in the article: it stands for writing. The order and its
        lines are drawn; they are not a copy of any order.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/03/a-guide-to-writing-good-regulatory"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Remington Standard typewriter, from an advertisement in the Century Magazine, June 1890, public domain, via Wikimedia Commons, changed."
ALT = "An old typewriter with an order in four parts, each part marked with a yellow tick."
WORK = tl.CACHE / "a-guide-to-writing-good-regulatory"

# the machine only: the shaded floor around it goes white
MACHINE = [(136, 100), (200, 100), (260, 100), (625, 100), (630, 72), (700, 72), (720, 135), (850, 140), (862, 125), (905, 148), (905, 232),
           (800, 236), (800, 400), (816, 410), (816, 520), (806, 575), (712, 690), (606, 776), (70, 744), (70, 660), (150, 545), (128, 492),
           (118, 300), (90, 298), (90, 275), (112, 225), (145, 210), (128, 185), (140, 135)]


def tick(b, x, y, s):
    """A yellow square with a tick on it."""
    b.box(x, y, s, s, "y")
    b.line([(x + s * .22, y + s * .52), (x + s * .43, y + s * .74), (x + s * .8, y + s * .28)], s * .14, "m")


def typewriter(k):
    """The machine at k times its size, as darkness from 0 to 1."""
    im = tl.commons("File:Remington Standard Typewriter 1890.png", WORK, 1920).convert("L")
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon(MACHINE, fill=255)
    im = Image.composite(im, Image.new("L", im.size, 255), keep).crop((66, 60, 910, 780))
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2 * k / 2.95))
    return np.clip((0.62 - np.asarray(im, np.float32) / 255) / .3, 0, 1)[..., None]


def stamp(b, ink, x0, y0):
    arr = np.asarray(b.im).copy()
    part = arr[y0:y0 + ink.shape[0], x0:x0 + ink.shape[1]]
    part[:] = (part * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
    b.ground(arr)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        k = 2.95
        ink = typewriter(k)
        x0, y0 = (3200 - ink.shape[1]) // 2, 3200 - ink.shape[0] - 130
        roll = (y0 + 48 * k) / 50                           # the top of the roller, in cells
        left, w, top = (x0 + (262 - 66) * k) / 50, 360 * k / 50, 2.6
        b.box(left, top, w, roll - top + 1, "m")
        b.box(left + .8, top + .8, w - 1.6, roll - top + 1, "g")
        step = (roll - top - 1.6) / 4
        for i in range(4):
            y = top + 2 + i * step
            tick(b, left + 2.3, y, step * .72)
            b.box(left + 7.6, y + .3, w - 10.4, 1.05, "m")
            b.box(left + 7.6, y + 2.2, w - 14.4, 1.05, "m")
        stamp(b, ink, x0, y0)
    else:
        ink = typewriter(2.05)
        stamp(b, ink, 110, 1800 - ink.shape[0] - 160)
        left, top, w, h = 40, 2.6, 21, 30.8
        b.box(left, top, w, h, "m")
        b.box(left + .8, top + .8, w - 1.6, h - 1.6, "g")
        for i in range(4):
            y = top + 2.75 + i * 6.9
            tick(b, left + 2.4, y, 4.6)
            b.box(left + 8.6, y + .7, 9.9, 1.15, "m")
            b.box(left + 8.6, y + 2.9, 6.3, 1.15, "m")
    return b.image()
