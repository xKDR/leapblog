"""Thumbnail for "IBC (Amendment) Bill, 2019: Implications for judicial review of resolution plans" (2019-08-07).

Shows: a real steel works with a court's gavel raised over it. The article discusses the resolution of
Essar Steel, and the appeal tribunal's judgment in it.

Yellow: the head of the gavel, for the court's review of the plan. The article: "judicial review is
necessary primarily for restructuring (non-cash) transactions; not so much for sale (cash) transactions."

The real picture: Carrie Furnace No. 7, Homestead Works, Pennsylvania, photographed by Martin Stupich,
1989, for the Historic American Engineering Record, Library of Congress, public domain, via Wikimedia
Commons. Sky, trees and the river wall are cleared.

Illustrative: the works is in the United States and is not Essar's. The picture shows the court and the
firm, not the difference between payment in cash and in shares."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/08/ibc-amendment-bill-2019-implications"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Carrie Furnace No. 7, Homestead Works, Pennsylvania. Photograph by Martin Stupich, 1989, Historic American Engineering Record, Library of Congress, public domain, via Wikimedia Commons, changed."
ALT = "A steel works with a court's gavel, its head yellow, raised beside the tall chimney."

WORK = tl.CACHE / "ibc-amendment-bill-2019-implications"

def turn(pts, cx, cy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def gavel(b, cx, cy, z=1.0, deg=-28, head="y", dark="m", dotted=None):
    """A gavel with its head at (cx, cy), the handle to the right. dotted: only its outline, in small squares."""
    R = lambda *r: turn([(x * z, y * z) for x, y in rect(*r)], cx, cy, deg)
    if dotted:
        out = [(-3, -5), (3, -5), (3, -1), (17, -1), (17, 1), (3, 1), (3, 5), (-3, 5), (-3, -5)]
        out = turn([(x * z, y * z) for x, y in out], cx, cy, deg)
        t, gap = .8, 1.55
        for p, q in zip(out, out[1:]):
            d = math.dist(p, q); n = max(1, round(d / gap))
            for i in range(n):
                x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
                b.box(x - t / 2, y - t / 2, t, t, dotted)
        return
    b.poly(R(2, -1, 17, 1), dark)
    b.poly(R(15, -1.4, 18, 1.4), dark)
    b.poly(R(-3, -5, 3, 5), head)
    b.poly(R(-3.7, -6.4, 3.7, -4.2), dark); b.poly(R(-3.7, 4.2, 3.7, 6.4), dark)

NAME = ("File:Carrie Furnace No. 7, U.S. Steel Homestead Works, Blast Furnace Plant, Along Monongahela River, "
        "Homestead (Allegheny County, Pennsylvania).jpg")

def works(p, px):
    """The steel works in flat tones, px pixels square, with what is not the works cleared."""
    side = 1380
    im = tl.commons(NAME, WORK, 1280).crop((0, 0, 1280, 1372))
    g = np.ones((side, side), np.float32)
    a = tl.lum(im)
    sky = Image.new("L", im.size, 0)                                # what is not the works: sky, trees, clouds
    ImageDraw.Draw(sky).polygon([(0, 0), (1280, 0), (1280, 780), (1196, 800), (1196, 560), (1150, 508), (700, 640), (672, 640), (672, 30),
                                 (574, 30), (574, 900), (500, 890), (492, 600), (330, 585), (200, 655), (248, 690), (235, 880),
                                 (60, 1322), (0, 1322)], fill=255)
    a = np.where((np.asarray(sky) > 0) & (a > .36), 1, a)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).polygon([(0, 1100), (165, 1060), (62, 1318), (0, 1318)], fill=255)
    a[np.asarray(m) > 0] = 1
    a[:200, :560] = 1; a[:200, 700:] = 1                            # the dark corners of the old lens
    top = 10
    g[top:top + 1362, 100:] = a[:1362]
    big = Image.fromarray((g * 255).astype(np.uint8)).resize((px, px), Image.LANCZOS)
    g = tl.soft(np.asarray(big, np.float32) / 255, 3)
    return Image.fromarray(tl.clean(tl.poster(g, (.2, .33, .47, .66), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), 9))

def draw(shape):
    """The court's gavel over the works; in the wide one the works stands on the right and the gavel beside it."""
    b = tl.Board(shape, PAPER)
    if shape == "square":
        b.ground(works(b.p, b.w * tl.SS))
        b.box(0, 61.3, 64, 2.7, "g")
        b.box(0, 60.6, 64, 1)
        gavel(b, 21.2, 14, 1.05, 200)
    else:
        px = 1720                                         # the whole works, its foot on the floor line
        art = works(b.p, px)
        floor = 33.2
        b.im.paste(art, (b.im.width - px, round(floor * 50) - round(px * 1515 / 1600)))
        b.box(0, floor + .7, 64, 2.3, "g")
        b.box(0, floor, 64, 1)
        gavel(b, 25, 14.5, 1.3, 200)
    return b.image()
