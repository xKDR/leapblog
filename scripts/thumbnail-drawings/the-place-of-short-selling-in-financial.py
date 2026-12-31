"""The place of short selling in the financial markets (18 April 2023).

Shows   A share price climbs far above its fair value, the dotted line, and then comes back down to it.
Yellow  The fall back to fair value, which is the work short sellers do.
Finding "We argue that short seller activism improves market quality."; and trading on forecasts, buying and selling
        alike, continuously pushes "prices towards fair value".
Illustrative  The prices. The article has no such series.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/04/the-place-of-short-selling-in-financial"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A black share price line climbs far above a dotted line for fair value, and a yellow arrow brings it back down to that line."

# fair   height of the dotted line           up, fall  corners of the price
# axis   top of the upright, top of the foot, left edge and width of the foot
LAYOUT = {"square": (45, [(9, 45), (13, 39), (17, 42), (23, 30), (27, 34), (34, 12), (37, 12)], [(37, 12), (42, 24), (45, 21), (52, 37)],
                     (8, 54, 5, 54)),
          "wide": (26, [(7, 26), (13, 21), (18, 23), (26, 14), (31, 17), (39, 4), (42, 4)], [(42, 4), (47, 12), (50, 10), (54, 18)],
                   (3, 31, 3, 58))}


def steps(points):
    """The price at every step across."""
    out = {}
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        for x in range(x0, x1 + 1):
            out[x] = round(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return out


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    fair, up, fall, (top, foot, left, width) = LAYOUT[shape]
    first = up[0][0]
    tx, ty = fall[-1]
    up, fall = steps(up), steps(fall)
    for x, y in {**up, **fall}.items():                    # the overpricing
        if y < fair:
            b.box(x, y, 1, fair - y, "q")
    for line, k in ((up, "m"), (fall, "y")):
        prev = None
        for x in sorted(line):
            y0, y1 = (line[x],) * 2 if prev is None else sorted((prev, line[x]))
            b.box(x - 1, y0 - 1, 3, y1 - y0 + 3, k)
            prev = line[x]
    for i in range(6):                                     # arrow head, ending on fair value
        b.box(tx - 6 + i, ty - 1 + i, 13 - 2 * i, 1, "y")
    b.box(tx - 1, ty + 5, 3, 1, "y")
    b.box(tx, ty + 6, 1, 1, "y")
    for x in range(first, left + width + 1 - (shape == "wide"), 3):
        b.box(x, fair, 1.6, 1, "m")
    b.box(left, top, 2, foot + 2 - top, "m")
    b.box(left, foot, width, 2, "m")
    return b.image()
