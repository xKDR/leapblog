"""Threats to legal certainty in government contracting by electricity distribution companies (10 June 2022).

Shows   A wind turbine sends its power to the grid. Six coins should come back for it. Three are there, and
        three are only dotted outlines.
Yellow  The money that was paid, which is less than was agreed.
Finding State electricity companies in Andhra Pradesh tried to cut the price they had agreed to pay for wind
        and solar power: "These attempts at reneging on contracts, by the state, go against basic notions of
        sanctity of contracting and legal certainty." While the case ran, the High Court "directed the Discoms
        to pay an interim tariff (lower than the tariffs under the PPAs)". It later held that the agreed
        price cannot be renegotiated.
Illustrative: three coins of six. The article says that a lower price was paid and gives no figure for it.
The number of squares in the line of power means nothing. All is drawn here, and no picture was fetched.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2022/06/a-battle-in-andhra-pradesh-2018-2022"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A wind turbine sends power to a pylon, and below them stand six places for coins, of which three are filled "
       "in yellow and three are only dotted.")

# ground   x, y, width, height of the line they stand on
# mill     foot x, height of the tower, length of a blade, thickness; pylon: foot x, height, thickness
# power    first square x, how many, distance, size, middle y; then x of the arrow head and its scale
# coins    first centre x, centre y, radius, distance between centres, dots in an empty one
LAYOUT = {"square": dict(ground=(5, 42, 54, 1.4), mill=(15, 23, 11.5, 1.15), pylon=(49, 34, 1),
                         power=(21.5, 4, 2.8, 1.4, 30), head=(32.7, 1), coins=(8.7, 53, 3.7, 9.32, .42)),
          "wide": dict(ground=(4, 23.8, 56, 1.3), mill=(13, 14, 7.3, .85), pylon=(51.6, 21.4, .8),
                       power=(20, 7, 2.8, 1.4, 15.6), head=(39.6, .9), coins=(7.3, 30.1, 3.3, 9.88, .4))}


def turbine(b, x, y, h, r, t, turn=90):
    """A wind turbine: foot at (x, y), h tall, blades r long."""
    b.poly([(x - t * .9, y), (x + t * .9, y), (x + t * .45, y - h), (x - t * .45, y - h)])
    hx, hy = x, y - h
    for i in range(3):
        a = math.radians(turn + 120 * i)
        ux, uy = math.cos(a), -math.sin(a)
        nx, ny = -uy, ux
        b.poly([(hx + nx * t * .3, hy + ny * t * .3), (hx + ux * r * .25 + nx * t * .95, hy + uy * r * .25 + ny * t * .95),
                (hx + ux * r, hy + uy * r), (hx - nx * t * .4, hy - ny * t * .4)])
    b.dot(hx, hy, t * .95)


def pylon(b, x, y, h, t):
    """A lattice tower: foot at (x, y), h tall."""
    w = h * .25
    L = lambda a, c: b.line([a, c], t)
    L((x - w, y), (x - w * .28, y - h * .62)); L((x + w, y), (x + w * .28, y - h * .62))
    L((x - w * .28, y - h * .62), (x, y - h)); L((x + w * .28, y - h * .62), (x, y - h))
    L((x - w, y), (x + w * .62, y - h * .31)); L((x + w, y), (x - w * .62, y - h * .31))
    L((x - w * .62, y - h * .31), (x + w * .28, y - h * .62)); L((x + w * .62, y - h * .31), (x - w * .28, y - h * .62))
    for f, r in ((.62, 1.15), (.8, .8)):
        L((x - w * r, y - h * f), (x + w * r, y - h * f))
        for s in (-1, 1):
            b.box(x + s * w * r - t / 2, y - h * f, t, h * .07)


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    b.box(*at["ground"])
    y = at["ground"][1]
    x, h, r, t = at["mill"]
    turbine(b, x, y, h, r, t)
    x, h, t = at["pylon"]
    pylon(b, x, y, h, t)
    x, n, step, u, mid = at["power"]                     # power, all of it, to the right
    for i in range(n):
        b.box(x + i * step, mid - u / 2, u, u)
    x, k = at["head"]
    for i, t in enumerate((7, 4.2, 1.4)):
        b.box(x + i * 1.4 * k, mid - t * k / 2, 1.42 * k, t * k)
    x, y, r, step, dot = at["coins"]                     # money, from the right
    for i in range(6):
        cx = x + i * step
        if i < 3:
            b.ring(cx, y, r - .4, 12, dot)
        else:
            for q, c in ((r, "m"), (r - .7, "y"), (1.9 * r / 3.7, "m"), (1.3 * r / 3.7, "y")):
                b.dot(cx, y, q, c)
    return b.image()
