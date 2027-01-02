"""Essar Steel v. RBI: What lies ahead? (6 July 2017).

Shows   A steelmaker's converter, cut open and tipped, pouring its steel. All of it lands on the first of a
        row of sixteen squares.
Yellow  The steel, and the month it lands on: March 2016. The squares are the months from March 2016 to
        June 2017, when the Reserve Bank picked its cases.
Finding The bank judged accounts in June 2017 by how they stood in March 2016, and did not say why: "why did
        RBI in June 2017 choose to classify accounts based on their non-performing status as on March 31,
        2016? This lack of explanation in RBI's Press Release gave Essar the opportunity to argue that RBI
        is acting arbitrarily."
The count of sixteen months, both ends included, is from the article's two dates. Illustrative: a converter
stands for steel and is not a picture of the company's works. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/essar-steel-v-rbi-what-lies-ahead"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A steel converter, cut open and tipped over, pours yellow molten steel onto the first of a row of sixteen "
       "squares. The other fifteen are black.")

# the converter lying on its side, mouth to the left: distance along, and half its height, outside and inside
OUTSIDE = [(-19, 5), (-16.5, 5.9), (-12, 7.9), (-6, 10.2), (0, 11.3), (6, 11.4), (10.5, 10.3), (13.6, 7.9), (15, 5.2)]
INSIDE = [(-19, 2.7), (-16.5, 3.4), (-12, 5.3), (-6, 7.5), (0, 8.6), (5.5, 8.7), (9.2, 7.7), (11.5, 5.7), (12.2, 3.4)]

# centre: where the pivot stands, k: scale, floor: y of the ground. row: left, top, size and step of the months
LAYOUT = {"square": dict(centre=(36.2, 23), k=1.22, floor=46.8, row=(7.4, 52, 2.6, 3.11)),
          "wide": dict(centre=(35.6, 11.6), k=.78, floor=25.2, row=(7.4, 28.4, 2.6, 3.11))}


def smooth(pts, n=16):
    """A soft curve through the points."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - s) * t * t + (3 * q - o - 3 * r + s) * t ** 3)
                             for o, q, r, s in zip(a, b, c, d)))
    return out + [pts[-1]]


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    (cx, cy), k, floor = at["centre"], at["k"], at["floor"]
    left, top, size, step = at["row"]
    put = lambda pts: [(cx + k * x, cy + k * y) for x, y in pts]
    over, hollow = smooth(OUTSIDE), smooth(INSIDE)
    both = lambda half: [(x, -y) for x, y in half] + half[::-1]
    # the stand it turns on, and the ground
    b.poly([(cx + k * 1, cy), (cx + k * 5, cy), (cx + k * 11.5, floor), (cx + k * 7.5, floor), (cx + k * 3, cy + k * 8),
            (cx - k * 1.5, floor), (cx - k * 5.5, floor)], "m")
    b.box(cx - k * 9, floor, k * 24, .9)
    # the wind box at its foot
    b.poly(put([(14.5, -6.2), (16.2, -6.2), (16.2, 6.2), (14.5, 6.2)]), "m")
    b.poly(put([(16, -3.6), (18, -3.6), (18, 3.6), (16, 3.6)]), "m")
    # shell, brick lining, hollow
    shell = put(both(over))
    for x, y in shell[::2]:
        b.dot(x, y, .75 * k, "m")
    b.line(shell + shell[:1], 1.5 * k, "m")
    b.poly(shell, "s")
    for i in range(0, len(over), 8):                                      # the joints between the bricks
        j = min(len(hollow) - 1, i)
        for s in (1, -1):
            (x0, y0), (x1, y1) = over[i], hollow[j]
            b.line(put([(x0, s * y0), (x1, s * y1)]), .22 * k, "m")
    for y in (-3.1, 0, 3.1):
        b.line(put([(12, y), (15, y)]), .22 * k, "m")
    b.line(put(both(hollow)), .7 * k, "m")
    dark = tl.mix(b.p["m"], b.p["s"], .22)
    b.poly(put(both(hollow)), dark)
    # the steel: level inside, over the lip, down to the first month
    level = 1.0
    pool = [(x, max(level, y)) for x, y in hollow if y > level]
    b.poly(put([(-19, level)] + pool + [(12.35, level)]), "y")
    mid, wide = left + size / 2, size
    lip, head = cx - k * 19, cy + k * level
    foot = cy + k * 2.75
    down = top + size
    t = np.linspace(0, np.pi / 2, 40)
    outer = [(lip - (lip - (mid - wide / 2)) * np.sin(u), head + (lip - (mid - wide / 2)) * (1 - np.cos(u))) for u in t]
    inner = [(lip - (lip - (mid + wide / 2)) * np.sin(u), foot + (lip - (mid + wide / 2)) * (1 - np.cos(u))) for u in t]
    b.poly([(lip + .1, head)] + outer + [(mid - wide / 2, down), (mid + wide / 2, down)] + inner[::-1] + [(lip + .1, foot)], "y")
    for u, v, r in ((-20.6, -1.6, .8), (-22.4, -3.6, .6), (-20.9, -5.4, .6), (-24.1, -1.2, .6), (-24.4, -5.6, .8), (-22.6, -7.8, .6)):
        b.box(cx + k * u - r * k / 2, cy + k * v - r * k / 2, r * k, r * k, "y")                # sparks
    for i in range(1, 16):
        b.box(left + i * step, top, size, size)
    return b.image()
