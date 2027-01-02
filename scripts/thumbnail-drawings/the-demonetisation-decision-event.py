"""The Demonetisation Decision: Event, Impact, Narrative and Meaning (2 December 2016).

Shows   A gullak, the round clay money pot in which households in India keep their savings, broken open from
        the side, with its coins spilling out over the floor.
Yellow  The coins: the cash of ordinary people, which the decision hit.
Finding The blow aimed at hidden wealth fell on everyone who lives by cash, and the harm is likely to be
        greater than the gain: "It seems that the economic costs of this decision are likely to outweigh its
        economic benefits." "Poor households have no black money and did nothing to deserve this."
Illustrative: the pot is a sign for household savings and is not in the article. The decision was about
notes, not coins. The number of coins counts nothing. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/12/the-demonetisation-decision-event"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "A round clay money pot with a slot at the top, its side broken open and yellow coins spilling out on the floor."

S = thumblib.U * thumblib.SS
# the right half of the pot's outline, from the knob down to the foot, in units of its largest half-width
SIDE = [(0, -1.16), (.07, -1.15), (.12, -1.08), (.10, -1.0), (.16, -.95), (.34, -.9), (.56, -.79), (.76, -.62), (.91, -.39), (.99, -.12),
        (1, .12), (.94, .36), (.82, .56), (.66, .73), (.52, .84), (.46, .9), (.46, .97), (0, .97)]
# the hole: a jagged ring round a point low on the right side
HOLE = [(.10, -.30), (.26, -.52), (.40, -.34), (.58, -.60), (.66, -.36), (1.3, -.42), (1.3, .5), (.84, .56), (.60, .78), (.44, .62), (.12, .60), (.20, .34), (-.06, .16), (.14, -.04)]
CRACKS = [[(.10, -.30), (-.04, -.44), (0, -.56), (-.06, -.7)], [(-.06, .16), (-.26, .1), (-.38, .26), (-.6, .22)], [(.12, .60), (-.04, .66), (-.1, .84)]]


def smooth(pts, n=10):
    """A soft curve through the points."""
    p = [np.array(q, float) for q in [pts[0]] + pts + [pts[-1]]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [pts[-1]]


def coin(b, x, y, r):
    b.dot(x, y, r); b.dot(x, y, r * .84, "y"); b.dot(x, y, r * .56); b.dot(x, y, r * .44, "y")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    cx, cy, R = (24, 34, 19) if shape == "square" else (22, 18.2, 13.4)
    k, floor = (1 if shape == "square" else .74), cy + .97 * R
    at = lambda pts, ox=cx, oy=cy, q=R: [(ox + u * q, oy + v * q) for u, v in pts]
    half = smooth(SIDE[:-2]) + SIDE[-2:]
    pot = at([(-u, v) for u, v in half[::-1]] + half)
    mask = lambda pts: np.asarray((lambda m: (ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in pts], fill=255), m)[1])(Image.new("L", b.im.size, 0))) > 127
    body, hole = mask(pot), mask(at(HOLE))
    im = np.array(b.im)
    im[body] = b.p["s"]
    light = mask([(x - R * .2, y - R * .1) for x, y in pot])
    light[round((cy + .5 * R) * S):] = True
    im[body & ~light] = thumblib.mix(b.p["s"], b.p["m"], .28)            # the side away from the light
    im[body & hole] = b.p["m"]
    b.ground(im)
    for t in CRACKS:
        b.line(at(t), .7 * k)
    b.box(cx - 5 * k, cy - .74 * R, 10 * k, 1.5 * k)                     # the slot for coins
    r = 3.2 * k
    for row in range(4):                                                 # the coins, in a heap against the pot
        for i in range((4 if shape == "square" else 5) - row):
            coin(b, cx + .6 * R + (2 * i + row) * (r + .15 * k), floor - r - row * (r * 1.76), r)
    b.box(4, floor, b.cols - 8, 1)
    return b.image()
