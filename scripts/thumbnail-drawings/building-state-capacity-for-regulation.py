"""Thumbnail for "Building State capacity for regulation in India" (2018-07-17).

Shows: one large gear with seven small gears in mesh around it.

Yellow: the seven small gears, for the seven elements of the design of a regulator. The article sets
them out (clarity of purpose, the board, the legislative, executive and judicial processes, reporting
and the role of the department) and says: "These seven elements need to be coded into the Parliamentary
law."

Illustrative: the gears are a sign for parts that must all be there and fit. The number of teeth and
the order of the gears mean nothing.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/07/building-state-capacity-for-regulation"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "A large black gear with seven small yellow gears in mesh around it."

# the middle, and the size of everything against the square
LAYOUT = {"square": (32, 32, 1), "wide": (32, 18, .65)}


def gear(b, cx, cy, n, m, turn, k):
    """A gear of n teeth; m is its module, so two gears with the same m mesh."""
    r, pts = n * m / 2, []
    step = 2 * math.pi / n
    for j in range(n):
        t = turn + j * step
        for d, q in ((-.29, r - 1.1 * m), (-.17, r + .9 * m), (.17, r + .9 * m), (.29, r - 1.1 * m)):
            pts.append((cx + q * math.cos(t + d * step), cy + q * math.sin(t + d * step)))
    b.poly(pts, k)


def draw(shape):
    b = tl.Board(shape, PAPER)
    cx, cy, s = LAYOUT[shape]
    big, small, m = 28, 14, .9 * s
    R, r = big * m / 2, small * m / 2
    gear(b, cx, cy, big, m, -math.pi / 2, "m")
    b.dot(cx, cy, R * .56, "g"); b.dot(cx, cy, R * .30)
    for i in range(3):
        t = -math.pi / 2 + i * 2 * math.pi / 3
        b.line([(cx, cy), (cx + R * .7 * math.cos(t), cy + R * .7 * math.sin(t))], 2 * s, "m")
    b.dot(cx, cy, 1.3 * s, "g")
    for i in range(7):
        t = -math.pi / 2 + i * 2 * math.pi / 7
        x, y = cx + (R + r + .12 * s) * math.cos(t), cy + (R + r + .12 * s) * math.sin(t)
        gear(b, x, y, small, m, t + math.pi - (math.pi - big * (t + math.pi / 2)) / small, "y")
        b.dot(x, y, 2.1 * s); b.dot(x, y, .8 * s, "y")
    return b.image()
