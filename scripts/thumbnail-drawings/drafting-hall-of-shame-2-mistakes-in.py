"""Drafting hall of shame #2: Mistakes in the Insolvency and Bankruptcy Code (18 November 2016).

Shows   Two pages of a law, with threads pinned from clauses on the first to the clauses on the second that
        they refer to. One thread forks to two clauses, one ends at a clause, and the last ends at a clause
        that is not there.
Yellow  The last thread and the empty place it is pinned to.
Finding One part of section 240 of the Code sends the reader to a clause that does not exist: "However,
        sub-section (2) of section 208 does not even have a clause (f)!" The forked thread is the unclear
        reference, which could mean either of two sub-sections of section 196.
Illustrative: the pages are drawn and hold no real text. The number of lines on them counts nothing. No
picture was fetched.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/11/drafting-hall-of-shame-2-mistakes-in"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Two pages of a law joined by threads from clause to clause. One thread, in yellow, runs to a dotted empty space where "
       "a clause should be.")


def page(b, x, y, w, h):
    b.box(x, y, w, h); b.box(x + .8, y + .8, w - 1.6, h - 1.6, "g")


def clause(b, x, y, w, k="s", rows=3, gap=2, t=1):
    """A clause: a short mark in the margin and lines of text beside it."""
    b.box(x, y, 1.6, t, k)
    for i in range(rows):
        b.box(x + 2.8, y + i * gap, (w - 2.8) * (.62 if i == rows - 1 else 1), t, k)


def pin(b, x, y, k="m", r=1.5):
    b.dot(x, y, r + .5, "g"); b.dot(x, y, r, k)


def empty(b, x, y, w, h, k="y", t=.9):
    """The dotted outline of something that is not there."""
    nx, ny = round(w / (2 * t)), round(h / (2 * t))
    for i in range(nx + 1):
        for v in (y, y + h - t):
            b.box(x + i * (w - t) / nx, v, t, t, k)
    for j in range(1, ny):
        for u in (x, x + w - t):
            b.box(u, y + j * (h - t) / ny, t, t, k)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        A, B, y, h, w = 5, 35, 7, 50, 24
        rows, gap, t, step, top, r, tw = 3, 2.2, 1.1, 11.4, 12.2, 1.7, .8
    else:
        A, B, y, h, w = 4, 36, 2.5, 31, 24
        rows, gap, t, step, top, r, tw = 2, 2, 1, 7.1, 5.9, 1.4, .7
    b.box(A, y, w, h)                                                    # the page that refers, and the page referred to
    b.box(B, y, w, h); b.box(B + 1, y + 1, w - 2, h - 2, "g")
    tall = (rows - 1) * gap + t
    for i in range(4):
        clause(b, A + 3, top + i * step, w - 7.5, "s" if i == 2 else "g", rows, gap, t)
        if i < 3:
            clause(b, B + 4.5, top + i * step, w - 7.5, "s", rows, gap, t)
    empty(b, B + 3.4, top + 3 * step - 1.5, w - 6.4, tall + 3, t=1)
    mid = lambda i: top + i * step + tall / 2
    a, c, q = A + w - 1.5, B + .5, B + 3.4 + (w - 6.4) / 2
    for i, j in ((0, 0), (0, 1), (1, 2)):                                # the unclear reference and the wrong one
        b.line([(a, mid(i)), (c, mid(j))], tw + .8, "g"); b.line([(a, mid(i)), (c, mid(j))], tw)
    b.line([(a, mid(3)), (q, mid(3))], 1.5, "y")                         # the one that leads to nothing
    for u, v in ((a, mid(0)), (a, mid(1)), (c, mid(0)), (c, mid(1)), (c, mid(2))):
        pin(b, u, v, r=r)
    for u in (a, q):
        b.dot(u, mid(3), r + .5, "y")
    return b.image()
