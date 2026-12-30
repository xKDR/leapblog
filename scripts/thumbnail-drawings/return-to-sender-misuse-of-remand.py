"""Return to sender: The misuse of remand orders by appellate tribunals.

Shows: five appeals against a regulator's order, each an envelope at the end of its
dotted way to the tribunal. Four are decided there. The fifth has gone all the way and
come back to where it started. In the square the appeals travel across; in the wide one
they travel down. The envelope is the same in both, 13 cells by 9.
Yellow: the envelope that came back, and its way back.
Finding: "919 cases disposed of by the the Appellate Tribunal for Electricity (APTEL)
from 2013 - 22 reveals that 200 cases (21.7%) resulted in a remand", which the article
calls "a staggering one in five" (index.qmd).
Illustrative: which of the five comes back. At the Securities Appellate Tribunal the
share is one in ten, which the picture does not show.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2025/10/return-to-sender-misuse-of-remand"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Five envelopes at the ends of dotted lines; four have arrived, "
       "and one, in yellow, has been sent back to where it started.")

BACK = 3                                                        # the one of the five that is sent back


def envelope(a, x, y, fill="g"):
    """13 by 9 cells, the flap a V from the two top corners."""
    a.box(x, y, 13, 9)
    a.box(x + 1, y + 1, 11, 7, fill)
    for i, j in ((1, 1), (2, 2), (3, 3), (4, 3), (5, 4), (6, 5)):
        a.box(x + i, y + j)
        a.box(x + 12 - i, y + j)


def across(a):
    for n in range(5):
        y = 6 + n * 11
        if n != BACK:
            for x in range(5, 44, 2):
                a.box(x, y + 4)
            envelope(a, 46, y)
            continue
        envelope(a, 5, y, "y")
        for x in range(21, 58, 2):                              # the way out
            a.box(x, y + 1)
        for v in (1, 3, 5):
            a.box(59, y + v)
        for x in range(54, 25, -4):                             # and the way back
            a.box(x, y + 5, 2, 2, "y")
        a.box(20, y + 5, 1, 2, "y")
        a.box(21, y + 4, 2, 4, "y")
        a.box(23, y + 3, 1, 6, "y")


def down(a):
    a.shift = (1, 1)                                            # half a cell, to centre the picture
    for n in range(5):
        x = 4 + n * 15
        c = x + 6
        if n != BACK:
            for y in range(4, 31, 2):
                a.box(c, y)
            envelope(a, x, 33)
            continue
        envelope(a, x, 4, "y")
        for y in range(15, 40, 2):                              # the way out
            a.box(c - 4, y)
        for u in (-4, -2, 0):
            a.box(c + u, 41)
        for y in range(37, 20, -4):                             # and the way back
            a.box(c, y, 2, 2, "y")
        a.box(c, 15, 2, 1, "y")
        a.box(c - 1, 16, 4, 2, "y")
        a.box(c - 2, 18, 6, 1, "y")


def draw(shape):
    tools = thumblib.drawing_tools()
    if shape == "square":
        a = tools.Pixel(shape, PAPER)
        across(a)
    else:                                                       # finer cells, so that five envelopes stand side by side
        a = tools.Fine(shape, PAPER)
        down(a)
    return a.image()
