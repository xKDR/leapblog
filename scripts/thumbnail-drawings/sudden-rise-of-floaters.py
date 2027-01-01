"""Thumbnail for "Sudden rise of the floaters" (9 August 2021).

Shows: a real old bond certificate afloat on drawn water, and thirteen other bonds lying on the bottom. One
bond in fourteen floats, which is about 7 per cent.

Yellow: the floating bond. The article: "Over the three-month period from April to June 2021, about 7 percent
of the total corporate bond issuance of Rs 1.02 trillion consisted of floating rate bonds."

The real picture: a consolidation bond of the State of South Carolina, 1873, as reproduced in Roland Mulville
Smythe, Obsolete American Securities and Corporations, 1911. Public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:South_Carolina_consolidation_bond.jpg

Changed: put in yellow and black, and two small engraved figures painted out.

Illustrative: the certificate is an American state bond that paid a fixed 6 per cent, as its lettering says.
It stands for a bond, not for an Indian company's floating rate bond. The water is drawn.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/08/sudden-rise-of-floaters"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Consolidation bond of the State of South Carolina, 1873, reproduced in Roland Mulville Smythe, Obsolete American "
          "Securities and Corporations, 1911. Public domain, via Wikimedia Commons, changed.")
ALT = "A yellow bond certificate floats on water while thirteen other bonds lie on the bottom."

WORK = tl.CACHE / "sudden-rise-of-floaters"
S = tl.U * tl.SS

# the certificate's width and middle height, the water's top, its two pale lines, the sunken bonds' top
LAYOUT = {"square": (50, 24.5, 31.5, (38, 44.5), 52), "wide": (32, 13, 17.5, (21.5, 25.2), 28.5)}


def waves(b, y, k, t, n=4, up=1.2, phase=0.):
    """A band of water from a wavy top at y down to y + t, in stepped pixels."""
    for x in range(b.cols):
        v = round((y + up * math.sin(2 * math.pi * (x - 32) / (64 / n) + phase)) * 2) / 2
        b.box(x, v, 1, t, k)


def draw(shape):
    b = tl.Board(shape, PAPER)
    width, mid, water, lines, bottom = LAYOUT[shape]
    f = width / 50
    im = tl.commons("File:South Carolina consolidation bond.jpg", WORK, 960).convert("L").crop((7, 9, 952, 588))
    d = ImageDraw.Draw(im)
    for box in ((31, 360, 121, 515), (826, 363, 909, 515)):             # two small engraved figures are left out
        d.rectangle(box, fill=190)
    w = round(width * S)
    h = round(w * im.height / im.width)
    big = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.2 * f))
    g = np.asarray(big, np.float32)
    near = np.asarray(big.filter(ImageFilter.GaussianBlur(90 * f)), np.float32)      # the scan is darker in places
    ink = np.clip((near * .84 + 4 - g) / 34, 0, 1)
    ink = np.maximum(ink, np.clip((84 - g) / 30, 0, 1))[..., None]
    art = (np.array(b.p["y"]) * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
    art = Image.fromarray(art).convert("RGBA").rotate(6, Image.BICUBIC, expand=True)
    b.im.paste(art, (round(32 * S - art.width / 2), round(mid * S - art.height / 2)), art)
    b.d = ImageDraw.Draw(b.im)
    waves(b, water, "s", 40, 4)
    for y in lines:
        waves(b, y, "g", 1.2, 4)
    for i in range(13):
        x = 32 + (i - 6) * 4.4 - 1.7
        b.box(x, bottom, 3.4, 5, "m")
        b.box(x + .8, bottom + 1.1, 1.8, .6, "s"); b.box(x + .8, bottom + 2.4, 1.8, .6, "s")
    return b.image()
