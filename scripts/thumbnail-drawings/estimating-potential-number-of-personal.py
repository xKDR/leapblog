"""Estimating the potential number of personal insolvency cases in India (December 2017).

Shows   A crowd of dots pressing towards one narrow door, which is open only a crack. One dot is about a
        thousand cases.
Yellow  The cases still to come: 26 dots.
Finding The debt recovery tribunals were to hear personal insolvency cases, and they were full already:
        "the DRTs will get overwhelmed with cases from individual insolvency".
Numbers The 110 black dots are the "109,518 cases pending at the DRTs as of 30 June 2017". The 26 yellow dots
        are the article's own low estimate for the 20 districts with the most personal loan accounts: 1 per
        cent of accounts default (Table 2, which adds up to 263,060 accounts) and a tenth of those come to
        the law, so about 26,300 cases. The sum over the 20 districts is ours. Not all of those districts
        have a tribunal.
All is drawn here, and no picture was fetched. The door is invented.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/12/estimating-potential-number-of-personal"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A tall double door open only a crack, and a large crowd of dots pressing towards it. The last two rows of the crowd are yellow."

PENDING, NEW = 110, 26
# door    top, foot and width; rows: dots in each row; fan: top and foot of the crowd, and how much larger the last dots are
LAYOUT = {"square": dict(door=(8.6, 26.2, 13), rows=(2, 5, 7, 9, 10, 11, 12, 13, 13, 14, 14, 13, 13), fan=(28.2, 60, 3.1)),
          "wide": dict(door=(6.4, 16.2, 8), rows=(4, 8, 12, 17, 21, 23, 25, 26), fan=(18.2, 32.7, 1.35))}


def crowd(counts, y0, y1, grow, gap=.2):
    """Rows of dots from the height y0 to y1, growing towards the viewer, with gaps in proportion."""
    r = np.linspace(1, grow, len(counts))
    r *= (y1 - y0) / (2 * r.sum() + gap * 2 * r[:-1].sum())
    y = y0 + np.cumsum(2 * r * (1 + gap)) - r * (1 + 2 * gap)
    return [(x, cy, q) for c, cy, q in zip(counts, y, r) for x in (np.arange(c) - (c - 1) / 2) * 2 * q * (1 + gap)]


def door(b, cx, top, foot, w):
    h, gap = foot - top, w * .17
    leaf = (w - gap) / 2
    b.box(cx - w / 2 - 3.6, top - 3.9, w + 7.2, 1.9)
    b.box(cx - w / 2 - 2.4, top - 2, w + 4.8, h + 2)
    b.box(cx - w / 2, top, w, h, "s")
    b.box(cx - gap / 2, top, gap, h, "g")
    for x in (cx - w / 2, cx + gap / 2):
        for i in range(3):
            b.box(x + leaf * .2, top + h * .065 + i * h * .31, leaf * .6, h * .25, "q")


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    door(b, 32, *at["door"])
    b.box(3, at["door"][1], 58, .8)
    dots = crowd(at["rows"], *at["fan"])
    assert len(dots) == PENDING + NEW
    for i, (x, y, r) in enumerate(dots):
        b.dot(32 + x, y, r, "y" if i >= PENDING else "m")
    return b.image()
