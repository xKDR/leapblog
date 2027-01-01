"""Management takeover under SARFAESI Act: a zombie law (13 September 2021).

Shows   A real pile of old law books under a drawn cobweb. One book is bright.
Yellow  The old law that is still live.
Finding "This provision lives on in the statute book only as a zombie law."
Picture Canadian law books, photograph by David Whelan, 2016, CC0, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:Canadian_law_books_(31460630695).jpg
Changed The pile is cut out and put in flat tones, and the titles are painted out.
Illustrative  The books are Canadian law reports, not Indian statutes. The picture says old law, not banks or
        companies.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/09/zombie-laws"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Canadian law books. Photograph by David Whelan, 2016, CC0, via Wikimedia Commons, changed."
ALT = "A pile of old law books under a cobweb, with one book in yellow."
WORK = tl.CACHE / "zombie-laws"
S = tl.U * tl.SS


# the three near books, in the photograph's own pixels: the spine, then the gold bands that cross it
SPINES = [([(130, 455), (1130, 497), (1130, 690), (130, 645)], (320, 440, 611, 737)),
          ([(103, 635), (1020, 707), (1010, 905), (96, 822)], (266, 376, 532, 648)),
          ([(62, 805), (745, 935), (715, 1000), (54, 1000)], (174, 256, 366, 447))]
NEAR = [(130, 455), (335, 404), (1262, 440), (1256, 590), (1280, 630), (1280, 800), (1240, 862), (1210, 1000), (50, 1000), (62, 805), (98, 795), (104, 635), (132, 640)]


def web(b, cx, cy, r, k, angles=(0, 22, 45, 68, 90), rows=(.22, .4, .6, .82), w=.4, t=.55, gap=1.15):
    """A cobweb hung in a corner: clean threads, and rows of square dots that sag between them."""
    at = lambda d, e: (cx + r * e * math.cos(math.radians(d)), cy + r * e * math.sin(math.radians(d)))
    for d in angles[1:-1]:
        b.line([(cx, cy), at(d, 1)], w, k)
    for f in rows:
        for p, q in zip(angles, angles[1:]):
            b.curve(at(p, f), at((p + q) / 2, f * .84), at(q, f), k, t=t, gap=gap)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    # the pile runs off the foot of the picture: its scale, left and top; the cobweb's reach
    X0, (k, left, top, reach) = 50, {"square": (1.14, 100, 940, 34), "wide": (.96, 370, 350, 22)}[shape]
    im = tl.commons("File:Canadian law books (31460630695).jpg", WORK, 1280)
    im = im.crop((X0, 400, 1280, 980))
    size = (round(im.width * k * 2), round(im.height * k * 2))
    im = im.resize(size, Image.LANCZOS)
    P = lambda pts: [((x - X0) * k * 2, (y - 400) * k * 2) for x, y in pts]
    g = tl.soft(tl.lum(im), 4)
    art = Image.fromarray(tl.poster(g, (.2, .4, .62), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])))
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(P(NEAR), fill=255)
    d = ImageDraw.Draw(art)
    for i, (q, bands) in enumerate(SPINES):              # the spines are laid flat, and their titles go
        (ax, ay), (bx, by), (cx, cy), (dx, dy) = q
        d.polygon(P(q), fill=p["y"] if i == 0 else p["m"])
        for x in bands:
            f = (x - ax) / (bx - ax)
            up, low = ay + (by - ay) * f, dy + (cy - dy) * f
            d.polygon(P([(x - 7, up), (x + 7, up), (x + 5, low), (x - 9, low)]), fill=p["m"] if i == 0 else p["s"])
    web(b, 0, 0, reach, "m")
    b.im.paste(art, (left * 2, top * 2), m)
    return b.image()
