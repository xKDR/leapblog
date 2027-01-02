"""Regulatory Policy in India: Moving towards regulatory governance (25 May 2017).

Shows   The plan of a football field with two teams of counters on it. A referee's whistle lies in the
        middle, and its cord runs to one of the players.
Yellow  The whistle and the player who owns it: the State, which is referee and player at once.
Finding Where the State owns firms and also regulates the market, its interests conflict: "The state's dual
        role as an active investor and referee has meant that the government is uniquely positioned to shape
        the applicable legal regime with its interests as shareholder in mind."
Illustrative: five counters a side is a choice made for the picture, not a count from the article, and the
field is not to scale. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/05/regulatory-policy-in-india-moving"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A football field from above with two teams of counters. A large yellow whistle lies in the middle, and its "
       "dotted cord leads to one player, who is yellow too.")

# field: x, y, width, height. whistle: centre of its round end, scale. cord: start, bend, end at the player
# dark, pale: the other players, four and five of them. r: size of a counter
LAYOUT = {
    "square": dict(field=(7, 10, 50, 44), whistle=(36.4, 31.4, 1.34), r=1.9,
                   cord=((47.6, 31.4), (51.4, 47.4), (39.8, 47.4)), player=(36.4, 47.4),
                   dark=((11.7, 32), (19.5, 16), (19.5, 47.4), (27.9, 16)),
                   pale=((52.3, 32), (36.4, 16), (44.9, 16), (27.9, 47.4), (52.3, 47.4))),
    "wide": dict(field=(7, 5, 50, 26), whistle=(34.9, 17.2, .9), r=1.3,
                 cord=((42.5, 17.3), (45.6, 27.4), (37.6, 27.4)), player=(35, 27.4),
                 dark=((11.9, 18), (19, 8.6), (19, 27.4), (27, 8.6)),
                 pale=((52.1, 18), (37, 8.6), (45, 8.6), (27, 27.4), (51, 27.4))),
}


def ring(b, cx, cy, r, w, k):
    for t in np.radians(np.linspace(0, 360, 900)):
        b.dot(cx + r * np.cos(t), cy + r * np.sin(t), w / 2, k)


def field(b, x, y, w, h, t=.5):
    b.box(x - 3, y - 3, w + 6, h + 6, "s")
    b.frame(x, y, w, h, "g", t)
    b.box(x + w / 2 - t / 2, y, t, h, "g")
    for deep, tall in ((.15, .56), (.05, .26)):                           # the two boxes before each goal
        for left in (x, x + w - deep * w):
            b.frame(left, y + h * (1 - tall) / 2, deep * w, tall * h, "g", t)
    ring(b, x + w / 2, y + h / 2, h * .2, t, "g")


def whistle(b, cx, cy, k):
    """A pea whistle from the side, its mouthpiece to the left."""
    at = lambda pts: [(cx + k * u, cy + k * v) for u, v in pts]
    turn = [(5 * np.cos(t), 5 * np.sin(t)) for t in np.radians(np.linspace(-90, 180, 120))]
    body = at([(-13, -5)] + turn + [(-5.6, -.9), (-13, -1.4)])
    b.line(body + body[:1], 1.5 * k, "m")
    ring(b, cx + 6.7 * k, cy - .6 * k, 1.35 * k, .75 * k, "m")
    b.poly(body, "y")
    b.poly(at([(-7, -5.6), (-3.2, -5.6), (-5.3, -2.7)]), "m")             # the slot
    ring(b, cx, cy, 2.5 * k, .6 * k, "m")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    r = at["r"]
    field(b, *at["field"])
    for k, team in (("m", at["dark"]), ("g", at["pale"])):
        for x, y in team:
            b.dot(x, y, r, k)
    b.curve(*at["cord"], "m", .62, 1.3)
    b.dot(*at["player"], r + .45, "m")
    b.dot(*at["player"], r - .15, "y")
    whistle(b, *at["whistle"])
    return b.image()
