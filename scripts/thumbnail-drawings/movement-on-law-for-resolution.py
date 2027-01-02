"""Movement on the law for the Resolution Corporation (19 June 2017).

Shows   A bank's safe going down in deep water, with bubbles rising from it. On the surface a lifebuoy
        holds up the savings that were in it.
Yellow  The depositors' money, which stays afloat though the bank fails.
Finding The bill does not save every bank. It lets one fail in good order: "An orderly failure is one where
        a) the consumers either get their money back quickly or continue to get services without any
        significant inconvencience, and b) the stability of the financial system is not threatened."
Illustrative: the coins are not counted from the article. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/06/movement-on-law-for-resolution"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "Stacks of yellow coins float in a lifebuoy on the sea while a heavy black safe sinks below them."

S = tl.U * tl.SS
# sea: y of the surface. ring: centre x, y, half-width, half-height, thickness. stacks: x and number of coins
# safe: centre x, y, half-size and turn. bubbles: x, y, radius
LAYOUT = {
    "square": dict(sea=30.3, ring=(32, 29, 21, 5, 2.9), coin=(4.6, 1.35, 1.75),
                   stacks=((22.6, 27.6, 5), (41.4, 27.6, 7), (32, 29, 10)),
                   safe=(32, 49.6, 8.6, -14), bubbles=((45.5, 43.5, .9), (47.6, 39.6, .65), (19.4, 44.4, .65), (17.2, 40.2, .9))),
    "wide": dict(sea=17.3, ring=(22.5, 16.4, 15.3, 3.4, 2.1), coin=(3.5, 1.05, 1.35),
                 stacks=((15.4, 15.4, 4), (29.6, 15.4, 5), (22.5, 16.4, 8)),
                 safe=(49, 26.2, 6, -14), bubbles=((40.6, 24.6, .65), (39.2, 21.6, .9), (58, 21.4, .65))),
}


def ellipse(cx, cy, rx, ry, a=0, z=360, n=90):
    return [(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.radians(np.linspace(a, z, n))]


def stack(b, x, y, n, rx, ry, h):
    """n coins lying on each other, the lowest with its face at y."""
    for i in range(n):
        v = y - i * h
        b.poly(ellipse(x, v + h, rx + .25, ry + .25, 0, 180) + ellipse(x, v, rx + .25, ry + .25, 180, 360), "m")
        b.poly(ellipse(x, v + h - .3, rx, ry, 0, 180) + [(x - rx, v), (x + rx, v)], "y")
    b.poly(ellipse(x, v, rx + .25, ry + .25), "m")
    b.poly(ellipse(x, v, rx - .1, ry - .08), "y")
    b.poly(ellipse(x, v, rx * .62, ry * .58), "m")
    b.poly(ellipse(x, v, rx * .62 - .3, ry * .58 - .2), "y")


def half(b, cx, cy, rx, ry, r, front):
    """The far or the near half of a lifebuoy lying on the water: a tube of radius r, pale with four dark bands."""
    a, z = (0, 180) if front else (180, 360)
    for grow, paint in ((.4, False), (0, True)):
        over = 20 if front and paint else 0                               # paint past the ends, so no seam shows
        for t in np.linspace(a - over, z + over, 500):
            band = min(abs((t - m + 180) % 360 - 180) for m in (35, 145, 215, 325)) < 11
            b.dot(cx + rx * np.cos(np.radians(t)), cy + ry * np.sin(np.radians(t)), r + grow, "m" if band or not paint else "g")


def safe(b, cx, cy, r, turn):
    c = tl.Board("square", b.paper)
    key = (255, 0, 255)
    c.im.paste(key, (0, 0, *c.im.size))
    k = r / 10
    q = lambda x, y, w, h, col: c.box(32 + x * k, 32 + y * k, w * k, h * k, col)
    q(-7.6, 9.6, 3.6, 2, "m"); q(4, 9.6, 3.6, 2, "m")
    q(-10, -10, 20, 20, "m"); q(-8, -8, 16, 16, "s"); q(-7.3, -7.3, 14.6, 14.6, "m")
    for v in (-5.4, 2.6):
        q(-9.4, v, 2.6, 2.8, "s")
    for i in range(3):                                                    # the wheel
        t = np.radians(60 * i + 30)
        c.line([(32 + k * (1 + 4.6 * np.cos(t)), 32 + 4.6 * k * np.sin(t)), (32 + k * (1 - 4.6 * np.cos(t)), 32 - 4.6 * k * np.sin(t))], .75 * k, "s")
    c.dot(32 + k, 32, 3.3 * k, "s"); c.dot(32 + k, 32, 2.4 * k, "m"); c.dot(32 + k, 32, 1.1 * k, "s")
    im = c.im
    mask = Image.fromarray(((np.asarray(im).astype(int) - key != 0).any(-1) * 255).astype(np.uint8))
    im, mask = im.rotate(turn, Image.NEAREST, fillcolor=key), mask.rotate(turn, Image.NEAREST)
    b.im.paste(im, (round((cx - 32) * S), round((cy - 32) * S)), mask)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    sea, (cx, cy, rx, ry, r) = at["sea"], at["ring"]
    half(b, cx, cy, rx, ry, r, False)
    b.poly(ellipse(cx, cy, rx - r, ry - r * .35), "s")                    # the water inside the ring
    for x, y, n in at["stacks"]:
        stack(b, x, y, n, *at["coin"])
    half(b, cx, cy, rx, ry, r, True)
    xs, w = np.linspace(0, b.cols, 1600), rx + r                          # the sea, which hides the foot of the ring
    top = [sea + (ry * np.sqrt(1 - ((x - cx) / w) ** 2) if abs(x - cx) < w else 0) + .3 * np.sin(x * 1.15) for x in xs]
    b.poly(list(zip(xs, top)) + [(b.cols, b.rows), (0, b.rows)], "s")
    safe(b, *at["safe"])
    for x, y, r in at["bubbles"]:
        b.box(x - r, y - r, 2 * r, 2 * r, "g")
    return b.image()
