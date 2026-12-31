"""Rethinking innovation policy in India: Amplifying spillovers through contracting-out (2024-03-21)

Shows: NASA's own 1971 diagram of the Saturn V moon rocket, its three stages apart. Dotted lines join
each stage to a separate works outside the agency.
Yellow: the three works and their lines to the rocket: the work that was contracted out.
Finding: public money for innovation should buy more work from outside the state, because "the purpose
is to obtain greater capabilities in the society, not in the state". NASA is one of the four case
studies in the authors' paper.

Not from the article: the rocket itself. Three firms built its three stages for NASA: Boeing the first,
North American the second and Douglas the third (checked on 31 December 2026 against accounts of the
programme found by a web search, among them the Smithsonian's "We Built the Saturn V"). The works are
signs for the firms, not pictures of their buildings.

Picture from: "Diagram of Saturn V Launch Vehicle", NASA/MSFC, 1971, public domain, via Wikimedia
Commons: https://commons.wikimedia.org/wiki/File:Diagram_of_Saturn_V_Launch_Vehicle.jpg

Changed: recoloured, and the labels and the table of figures are taken out. In the wide picture the
rocket is turned to lie closer to level, so that all of it fits.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/03/rethinking-innovation-policy-in-india"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Diagram of the Saturn V launch vehicle, NASA/MSFC, 1971, public domain, via Wikimedia Commons."
ALT = "The Saturn V moon rocket with its three stages apart, each joined by a yellow dotted line to its own yellow factory."
WORK = thumblib.CACHE / "rethinking-innovation-policy-in-india"

# positions in the diagram, read off a copy 900 px wide
X0, Y0, SIDE = 14, 66, 572                                      # the square that holds the rocket
ROCKET = ((403, 88), (407, 92), (384, 150), (366, 180), (318, 272), (300, 272), (300, 290), (244, 392), (226, 398), (222, 400),
          (146, 540), (150, 604), (108, 618), (54, 612), (32, 574), (30, 522), (54, 516), (90, 516), (158, 386), (186, 374),
          (186, 350), (244, 264), (268, 262), (268, 238), (326, 162), (346, 146), (390, 96))
STAGES = ((352, 214), (282, 330), (206, 466))                   # third, second, first


def factory(b, x, y, k="y"):
    """A works: saw-tooth roof, chimney, three windows; 10 x 9 cells."""
    b.box(x, y + 4, 10, 5, k); b.box(x, y, 2, 4, k)
    for i in range(2):
        b.poly([(x + 3 + i * 3.5, y + 4), (x + 6.5 + i * 3.5, y + 1.4), (x + 6.5 + i * 3.5, y + 4)], k)
    for i in range(3):
        b.box(x + 1.4 + i * 2.9, y + 5.7, 1.5, 1.7, "m")


def outside(free):
    """The part of a true/false array that joins its top left corner through true cells."""
    seen = np.zeros_like(free); seen[0, 0] = free[0, 0]
    count = -1
    while seen.sum() != count:
        count = seen.sum()
        for turn in range(4):                                   # sweep right, then down, left and up
            f, s = np.rot90(free, turn), np.rot90(seen, turn)
            at = np.arange(f.shape[1], dtype=np.int32)[None]
            last = lambda q: np.maximum.accumulate(np.where(q, at, -1), axis=1)
            seen = np.rot90(f & (last(s) > last(~f)), -turn)
    return seen


def rocket(p, n):
    """The rocket alone, recoloured, on a square of n pixels: the picture and a mask of the rocket."""
    im = thumblib.commons("File:Diagram of Saturn V Launch Vehicle.jpg", WORK)
    f, k = im.width / 900, n / SIDE
    pic = im.crop([round(v * f) for v in (X0, Y0, X0 + SIDE, Y0 + SIDE)]).resize((n, n), Image.LANCZOS)
    m = Image.new("L", (n, n), 0)                               # no labels, no table
    ImageDraw.Draw(m).polygon([((x - X0) * k, (y - Y0) * k) for x, y in ROCKET], fill=255)
    paper = np.asarray(pic, np.float32).min(-1) > 205
    paper = np.asarray(Image.fromarray((paper * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(7))) > 127
    # only the paper outside the rocket goes: flood in from the edge
    solid = Image.fromarray(((~paper & (np.asarray(m) > 0)) * 255).astype(np.uint8))
    solid = solid.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(25))
    body = ~outside(np.asarray(solid) == 0)
    base = np.zeros((n, n, 3), np.uint8); base[:] = p["g"]
    tone = thumblib.ramp(np.clip(thumblib.lum(pic) * 1.05, 0, 1),
                         [(0, p["m"]), (.25, p["m"]), (.6, p["s"]), (.85, p["g"]), (1, (255, 255, 250))])
    base[body] = tone[body]
    out, c = Image.fromarray(base), n / 64
    d = ImageDraw.Draw(out)
    for x, y in ((29.1, 17.1), (33.3, 11.4), (20.9, 27.8), (13.2, 39.3)):    # the tips of the diagram's own label arrows
        d.rectangle([round(x * c), round(y * c), round((x + 2.05) * c) - 1, round((y + 1.4) * c) - 1], fill=p["g"])
    return out


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    n = 3200
    pic = rocket(b.p, n)
    if shape == "square":
        b.ground(pic)
        for (x, y), fy in zip(STAGES, (9.5, 26.5, 43.5)):
            x, y = (x - X0) / SIDE * 64, (y - Y0) / SIDE * 64
            fx, yy = 50, fy + 6.5
            xs = np.arange(x + .4, fx - .8, 1.9)
            for i, q in enumerate(xs):
                t = i / max(len(xs) - 1, 1)
                b.box(q, y + (yy - y) * (t * t * (3 - 2 * t)) - .5, 1, 1, "y")
            factory(b, fx, fy)
        return b.image()
    # wide: the rocket turned clockwise about (cx, cy) of the diagram, which lands on (px, py) of the board
    turn, zoom, (cx, cy), (px, py) = math.radians(TURN), ZOOM, (217, 353), PLACE
    c, s = math.cos(turn), math.sin(turn)
    cell = thumblib.U * thumblib.SS

    def at(x, y):
        """A position in the diagram, on the board."""
        u, v = (x - cx) * zoom, (y - cy) * zoom
        return px + u * c - v * s, py + u * s + v * c
    k = n / SIDE / (zoom * cell)                                # board pixels back to the rocket's square
    ox, oy = (cx - X0) * n / SIDE, (cy - Y0) * n / SIDE
    b.ground(pic.transform((b.w * thumblib.SS, b.h * thumblib.SS), Image.AFFINE,
                           (c * k, s * k, ox - (c * px + s * py) * cell * k, -s * k, c * k, oy - (-s * px + c * py) * cell * k),
                           Image.BICUBIC, fillcolor=b.p["g"]))
    for q, (fx, start) in zip(STAGES, WORKS):
        x, y = at(*q)
        fy = 25.4
        ys = np.arange(y + start, fy - .3, 1.9)
        end = fx + 5
        for i, v in enumerate(ys):
            t = i / max(len(ys) - 1, 1)
            b.box(x + (end - x) * (t * t * (3 - 2 * t)) - .5, v, 1, 1, "y")
        factory(b, fx, fy)
    return b.image()


# the wide picture: degrees turned, cells per pixel of the 900 px diagram, where the rocket's middle sits,
# and for the third, second and first stage the left edge of its works and how far below the stage its line starts
TURN, ZOOM, PLACE, WORKS = 48, .093, (31.8, 10.2), ((49, 2), (31.5, 2), (14, 2))
