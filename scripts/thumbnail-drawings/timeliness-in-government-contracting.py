"""Thumbnail for "Timeliness in government contracting: Evidence from the country's largest metro-rail network" (2022-08-12).

Shows: an elevated metro line with one span still missing. A train of two cars stands at the gap,
under a clock.

Yellow: the clock and the missing span, the time lost in building. The article: "we find that DMRC
is prompt in stages of the contracting processes for which we are able to find evidence, but that the
overall project implementation suffers from time overruns." Its Table 2 gives the delays of the three
phases of the Delhi metro as 15, 32 and 102 months.

Illustrative: the gap is a sign for a late project and not a real place, and the hour on the clock, the
number of cars and the number of dots mean nothing. The picture does not show that contracts were
awarded and bills paid on time, which the article also finds.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/08/timeliness-in-government-contracting"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A metro train stopped on an elevated line where one span is still missing, with a large yellow clock above the gap."

# top of the deck; the ground; the clock: middle and size
LAYOUT = {"square": (31, 56, 46, 17, 1),
          "wide": (20.4, 33, 46, 10.2, .97)}


def train(b, x, y, n=2):
    """A metro train of n cars, seen from the side; y is the rail."""
    w, h = 15.6, 8.6
    for i in range(n):
        q = x + i * (w + .8)
        b.box(q, y - h - 1.2, w, h, "m")
        for j in range(3):
            b.box(q + 1.5 + j * 4.5, y - h + .5, 3.6, 2.8, "g")
        b.box(q, y - 3.7, w, .7, "s")
        for j in (2.2, 11):
            b.box(q + j, y - 1.2, 2.4, 1.2, "m")


def clock(b, cx, cy, k):
    b.dot(cx, cy, 8.6 * k, "m"); b.dot(cx, cy, 7.2 * k, "y")
    for i in range(12):
        a = math.radians(i * 30)
        q = (.45 if i % 3 else .6) * k
        b.box(cx + 5.7 * k * math.sin(a) - q / 2, cy - 5.7 * k * math.cos(a) - q / 2, q, q, "m")
    b.box(cx - .5 * k, cy - 4.6 * k, k, 5.1 * k, "m"); b.box(cx - .5 * k, cy - .5 * k, 4 * k, k, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    deck, foot, cx, cy, k = LAYOUT[shape]
    b.box(0, foot, 64, 1.2, "m")
    for x in (4, 20, 36, 56):                        # piers
        b.box(x - 2, deck + 6.2, 4, foot - deck - 6.2, "m")
        for j in range(3):
            b.box(x - 5 + j, deck + 3.8 + j * .8, 10 - 2 * j, .8, "m")
    b.box(0, deck, 37.6, 3.8, "m")
    b.box(54.4, deck, 9.6, 3.8, "m")
    for i in range(18):
        b.box(.9 + i * 2, deck + 1.5, 1, .8, "g")
    for i in range(4):
        b.box(56 + i * 2, deck + 1.5, 1, .8, "g")
    n, x0, x1, t = 8, 38.8, 53.2, 1.2                # the missing span: a dotted outline
    for i in range(n):
        x = x0 + i * (x1 - x0 - t) / (n - 1)
        b.box(x, deck, t, t, "y"); b.box(x, deck + 3.8 - t, t, t, "y")
    train(b, 2.6, deck, 2)
    clock(b, cx, cy, k)
    return b.image()
