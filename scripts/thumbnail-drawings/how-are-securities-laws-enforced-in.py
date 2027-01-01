"""Thumbnail for "How are securities laws enforced in India: Some facts from a new data-set of SEBI orders"
(2022-09-22).

Shows: an old Indian share certificate with an official seal set over it. The seal carries a gavel.

Yellow: the seal, which is the regulator's order on a security. The article studies SEBI's enforcement
orders and finds that "securities law enforcement is largely undertaken in India through monetary
penalties". No number is drawn.

The real picture: a share certificate of the Bombay Electric Supply and Tramways Company. Photograph by
BOMBMAN, 2006, CC BY 2.0, first posted to Flickr, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Best_share_certificate.jpg

Illustrative: the company has nothing to do with the orders in the article; its certificate stands for
securities in general. The seal is ours and is not SEBI's own. SEBI's officers decide these cases, not a
judge, so the gavel is only a sign. The photograph is small, so the print is a little soft, and it cuts the
last letter of "and" in the company's name.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/09/how-are-securities-laws-enforced-in"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A share certificate of the Bombay Electric Supply and Tramways Company. Photograph by BOMBMAN, 2006, CC BY 2.0, "
          "via Wikimedia Commons, changed.")
ALT = "An old share certificate of a Bombay company with a large yellow seal over one corner that carries a gavel."

WORK = tl.CACHE / "how-are-securities-laws-enforced-in"
S = tl.U * tl.SS
# the certificate's left, top and width, in cells; the seal's centre and its size beside the square's
LAYOUT = {"square": (4, 7.2, 56, 42.5, 43, 1), "wide": (4, 2.6, 41.2, 48.5, 22.8, .82)}


def gavel(b, cx, cy, u):
    """A gavel about 19 units across and 17 high about (cx, cy): the head up to the left, over its block."""
    c, s = math.cos(math.radians(-38)), math.sin(math.radians(-38))
    hx, hy = cx - 2.6 * u, cy - 3 * u                                  # the middle of the head
    at = lambda x, y: (hx + (x * c - y * s) * u, hy + (x * s + y * c) * u)
    R = lambda x0, y0, x1, y1: b.poly([at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)], "m")
    R(-3, -4, 3, 4)
    R(-4.2, -6.4, 4.2, -4.7); R(-4.2, 4.7, 4.2, 6.4)                   # the two rims
    R(-1.6, -5, 1.6, 5)
    b.line([at(2, 0), at(13.6, 0)], 1.9 * u, "m")
    b.box(cx - 9.5 * u, cy + 6.6 * u, 11 * u, 1.8 * u, "m")


def draw(shape):
    x0, y0, width, cx, cy, z = LAYOUT[shape]
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Best share certificate.jpg", WORK, 1920).crop((2, 4, 626, 470))
    w = round(width * S)
    h = round(w * im.height / im.width)
    g = np.clip((tl.soft(tl.lum(im.resize((w, h), Image.LANCZOS)), 4 * width / 56) - .22) / .55, 0, 1)
    art = tl.ramp(g, ((0, p["m"]), (.45, p["s"]), (.8, p["q"]), (1, tl.mix(p["q"], p["g"], .5))))
    b.box(x0 - .6, y0 - .6, width + 1.2, h / S + 1.2, "m")
    b.im.paste(Image.fromarray(art), (round(x0 * S), round(y0 * S)))
    n = 24                                                             # points of the seal

    def star(r):
        edge = lambda i: z * (r if i % 2 else r - 1.4)
        return [(cx + edge(i) * math.cos(math.pi * i / n), cy + edge(i) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    b.poly(star(14.6), "g"); b.poly(star(13.8), "y")
    b.ring(cx, cy, 11 * z, 36, .32 * z)
    gavel(b, cx - .2 * z, cy + .2 * z, .7 * z)
    return b.image()
