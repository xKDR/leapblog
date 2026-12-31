"""Get them to the court on time: a clock with three quarters of its face gone before the trial.

Shows     A clock and a small courthouse. In the square the courthouse stands in the clock's last quarter, the trial;
          in the wide picture it stands beside the clock, and that quarter is left open.
Yellow    The three quarters of the time that go before trial.
Finding   Table 2: 9.5 months before trial and 4 in trial for motor accident claims, 12 and 3.5 for cheque bouncing
          cases. "Most of the delay in matters is in the pre-trial stage where the court is waiting for parties to
          appear".
Rounded   Three quarters: it is 70 per cent for motor accident claims and 77 per cent for cheque bouncing cases.
"""
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/06/get-them-to-court-on-time-bumps-in-road"
PAPER = "sage"
KIND = "object"
CREDIT = ""
ALT = "A clock with three quarters of its face in yellow and one quarter left clear, with a small black courthouse."


def court(b, cx, y, w, h, colw, rows=4):
    """A courthouse front with four columns and two steps."""
    half, rh, z = w / 2, h * .28, w / 13
    step = rh / rows
    for j in range(rows):
        r = round((z + (half - 2 * z) * j / (rows - 1)) / step) * step
        b.box(cx - r, y + j * step, 2 * r, step)
    b.box(cx - half + .5 * z, y + rh + h * .02, w - z, h * .07)
    top, sh = y + h * .41, h * .06
    foot = y + h - 2 * sh - .4 * z
    x0, x1 = cx - half + 2 * z, cx + half - 2 * z
    for i in range(4):
        b.box(x0 + (x1 - x0 - colw) * i / 3, top, colw, foot - top - h * .02)
    for i in range(2):
        b.box(cx - half + (1 - i) * .8 * z, foot + i * (sh + .4 * z), w - (1 - i) * 1.6 * z, sh)


def clock(b, cx, cy, r):
    """A clock at nine o'clock; the first three quarters of its face are yellow."""
    z = r / 27
    b.dot(cx, cy, r, "m"); b.dot(cx, cy, r - 3 * z, "g")
    R = r - 4.2 * z
    b.poly([(cx, cy)] + [(cx + R * math.sin(a), cy - R * math.cos(a)) for a in np.linspace(0, 1.5 * math.pi, 200)], "y")
    for i in range(1, 9):
        a = i * math.pi / 6
        x, y = cx + (R - 3 * z) * math.sin(a), cy - (R - 3 * z) * math.cos(a)
        b.box(x - .9 * z, y - .9 * z, 1.8 * z, 1.8 * z)
    b.box(cx - 1.1 * z, cy - R + 1.5 * z, 2.2 * z, R - .4 * z)
    b.box(cx - R + 6 * z, cy - 1.1 * z, R - 4.9 * z, 2.2 * z)
    b.dot(cx, cy, 2.3 * z)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        clock(b, 32, 32, 27)
        court(b, 22.4, 14.8, 13, 12.5, 1.3)
    else:
        clock(b, 18.5, 18, 16)
        court(b, 49, 6.5, 24, 23, 2.4)
    return b.image()
