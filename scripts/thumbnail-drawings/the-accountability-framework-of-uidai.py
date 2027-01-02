"""Thumbnail for "The accountability framework of UIDAI: Concerns and solutions" (2017-08-20).

Shows: A real thumb print under a magnifying glass. In the glass is a form with three boxes, none of them
ticked.

Yellow: the glass with the empty form: the checks on the authority's own work that the law does not ask for.
The article: "there is nothing in the law requiring the UIDAI to set performance standards for itself or
account for core responsibilities such as number of people enrolled and not enrolled, number of
authentication failures or number of data and security breaches"

The real picture: Acht vingerafdrukken (eight fingerprints), maker unknown, about 1893 to 1903, Rijksmuseum.
CC0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Acht_vingerafdrukken,_RP-F-2001-7-117-26.jpg

Illustrative or chosen: The magnifying glass and the form are drawn. The three boxes stand for the three
things in the line quoted: enrolment, failures and breaches. The print is an old one from a French book on
police photography and has nothing to do with Aadhaar.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/08/the-accountability-framework-of-uidai"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A thumb print from a book page of eight fingerprints. Maker not known, about 1893 to 1903, Rijksmuseum, CC0, via "
          "Wikimedia Commons, changed.")
ALT = "A large black thumb print under a magnifying glass whose yellow lens shows a form with three empty boxes."
WORK = tl.CACHE / "the-accountability-framework-of-uidai"
S = tl.U * tl.SS


def fingerprint(b, cx, cy, h):
    """The thumb print, h cells tall, turned so that its tip is up."""
    im = tl.commons("File:Acht vingerafdrukken, RP-F-2001-7-117-26.jpg", WORK, 3840)
    im = im.crop((2236, 1690, 2610, 2040)).rotate(-90, expand=True)
    size = (round(h * S * im.size[0] / im.size[1]), round(h * S))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), h * .16)
    ink = g - tl.soft(g, h * 1.6) < -.012
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((size[0] * .13, size[1] * .045, size[0] * .955, size[1] * .985), size[0] * .4, fill=255)
    mask = Image.fromarray(((ink & (np.asarray(m) > 0)) * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(9))
    b.im.paste(b.p["m"], (round(cx * S - size[0] / 2), round(cy * S - size[1] / 2)), mask)


def lens(b, cx, cy, r, grip):
    """A magnifying glass, and in it a form with nothing filled in."""
    t = r * .15
    a = np.radians(48)
    at = lambda d, s: (cx + d * np.cos(a) - s * np.sin(a), cy + d * np.sin(a) + s * np.cos(a))
    bar = lambda d0, d1, s, k: b.poly([at(d0, -s), at(d1, -s), at(d1, s), at(d0, s)], k)
    b.dot(cx, cy, r + t + .9, "g")
    bar(r, r + t + 4, r * .2, "g"); bar(r + t + 2.4, r + t + grip + .9, r * .24 + .9, "g")
    b.dot(cx, cy, r + t); b.dot(cx, cy, r, "y")
    bar(r + t - .5, r + t + 4, r * .11, "m"); bar(r + t + 3.3, r + t + grip, r * .24, "m")
    u = r / 14.5
    for i in (-1, 0, 1):
        x, y = cx - 9 * u, cy + i * 7.2 * u
        b.frame(x, y - 2.3 * u, 4.6 * u, 4.6 * u, "m", .8 * u)
        b.path([(x + 7.4 * u, y - .5 * u), (x + 17 * u, y - .5 * u)], "m", u, 2.1 * u)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        fingerprint(b, 24, 32, 56)
        lens(b, 33, 29, 14.5, 18)
    else:
        fingerprint(b, 25.5, 18, 31)
        lens(b, 33.5, 16, 9, 12)
    return b.image()
