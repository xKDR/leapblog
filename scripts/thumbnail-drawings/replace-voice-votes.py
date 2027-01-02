"""Replace voice votes (11 April 2017).

Shows   The seats of a legislature from above, round the Speaker's table. Every seat shows its own vote: a
        tick for aye, a cross for no, and a dotted ring where the member was absent.
Yellow  The seats that voted aye. With the black and the dotted ones, each vote can be read seat by seat,
        which a shout cannot give.
Finding When a bill is passed by shouting, nobody can know who voted for it. Electronic voting would record
        every member's vote. The article: "In a voice vote system, it is impossible to record individual
        votes of legislators. ... He is clueless about which way his elected representative voted, or
        whether that representative voted at all."
Illustrative: the votes and the number of seats are invented and are no real house or vote. In the square
        there are 39 seats: 22 for, 15 against, 2 absent. In the wide picture there are 27: 16 for, 9
        against, 2 absent. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/04/replace-voice-votes"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("The seats of a legislature from above, curved round a table. Yellow seats carry a tick, black seats a "
       "cross, and two seats are only dotted rings.")

# One string a row, from the inner row out, each read from left to right: a aye, n no, - absent
SEATS = {"square": ("aaanaannan", "aaana-aannnan", "aaaaanaaan-annnn"), "wide": ("aaanan", "aaana-nan", "aaa-aanaannn")}
# centre of the curve; radius of each row; radius of a seat; rows of seats below the curve on each side; the table
LAYOUT = {"square": dict(c=(32, 36.9), r=(11.4, 18.3, 25.2), seat=2.75, legs=2, step=7, table=(11, 6, 46.4)),
          "wide": dict(c=(32, 29.6), r=(10.8, 17.5, 24.2), seat=2.65, legs=0, step=0, table=(10, 4.4, 27.85))}


def places(row, r, x0, y0, legs, step):
    """Where the seats of one row stand: up the left side, round the curve, down the right side."""
    n = len(row) - 2 * legs
    for i in range(legs):
        yield x0 - r, y0 + (legs - i) * step
    for i in range(n):
        a = np.pi + np.pi * i / (n - 1)
        yield x0 + r * np.cos(a), y0 + r * np.sin(a)
    for i in range(legs):
        yield x0 + r, y0 + (i + 1) * step


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    (x0, y0), h = at["c"], at["seat"]
    for row, r in zip(SEATS[shape], at["r"]):
        for vote, (x, y) in zip(row, places(row, r, x0, y0, at["legs"], at["step"])):
            if vote == "-":
                b.ring(x, y, h - .3, 14, .34)
                continue
            b.dot(x, y, h, "y" if vote == "a" else "m")
            if vote == "a":
                b.line([(x - h * .48, y + h * .04), (x - h * .12, y + h * .4), (x + h * .5, y - h * .36)], .72, "m")
            else:
                k = h * .36
                b.line([(x - k, y - k), (x + k, y + k)], .72, "g")
                b.line([(x - k, y + k), (x + k, y - k)], .72, "g")
    w, d, y = at["table"]
    b.box(x0 - w / 2, y, w, d)
    b.box(x0 - w / 2 + 1, y + 1, w - 2, .7, "g")
    return b.image()
