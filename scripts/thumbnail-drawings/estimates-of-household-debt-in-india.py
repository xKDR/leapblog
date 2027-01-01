"""Thumbnail for "Estimates of household debt in India" (2019-03-29).

Shows: a shop and a bank's safe above one house. Five lines of credit come down from the shop and two
from the safe.

Yellow: borrowing from informal lenders. The article: "13% of all households have borrowed from formal
sources whereas 32% have borrowed from informal sources and 6.6% from semi-formal sources." It counts
as informal "money lenders, relatives and friends, employers, shops" and sources classed as other.

Illustrative: the shop stands for every informal lender. Five lines to two is 32 to 13 per cent,
rounded. Semi-formal lenders, such as self-help groups, are left out. The number of squares in a line
means nothing.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/03/estimates-of-household-debt-in-india"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A shop sends five yellow lines of credit down to a house, and a bank's safe sends two black ones."


def shop(b, top, body, sill, scallop):
    """body: from, to; sill: top of the window and of the counter."""
    b.box(5, body[0], 32, body[1] - body[0]); b.box(8, sill[0], 26, body[1] - sill[0], "s"); b.box(8, sill[1], 26, body[1] - sill[1])
    W = 35 / 9
    for i in range(9):
        k = "m" if i % 2 == 0 else "g"
        b.box(3.5 + i * W, top + 1, W, scallop - top - 1, k)
        b.dot(3.5 + (i + .5) * W, scallop, W / 2, k)
    b.box(3.5, top, 35, 1.5)


def lanes(b, y, n, step):
    for x, c in [(8.5 + i * 6.25 - .9, "y") for i in range(5)] + [(48 - .9, "m"), (56 - .9, "m")]:
        for j in range(n):
            b.box(x, y + j * step, 1.8, 1.8, c)


def square(b):
    shop(b, 5, (8, 23), (15, 20), 12)
    b.box(44, 5, 16, 16); b.box(46, 7, 12, 12, "s"); b.box(47, 8, 10, 10)       # the bank, as a safe
    b.dot(52, 13, 3, "g"); b.dot(52, 13, 1.6); b.box(46, 21, 3, 2); b.box(55, 21, 3, 2)
    lanes(b, 25.5, 4, 3.2)
    b.poly([(4, 48), (14, 39.5), (50, 39.5), (60, 48)]); b.box(8, 48, 48, 11)   # the household
    b.box(29, 50.5, 6, 8.5, "g")
    for x in (13, 21, 38, 46):
        b.box(x, 51, 5, 4, "g")


def wide(b):
    """The same parts in the same places from left to right, made lower."""
    shop(b, 1.6, (3, 14), (8.6, 11.8), 6.6)
    b.box(45.5, 1.6, 13, 11.2); b.box(47, 3.1, 10, 8.2, "s"); b.box(48, 4.1, 8, 6.2)
    b.dot(52, 7.2, 2.3, "g"); b.dot(52, 7.2, 1.2); b.box(47, 12.8, 2.4, 1.2); b.box(54.6, 12.8, 2.4, 1.2)
    lanes(b, 15.8, 3, 3)
    b.poly([(4, 28.6), (12, 24.6), (52, 24.6), (60, 28.6)]); b.box(8, 28.6, 48, 6.2)
    b.box(29, 29.8, 6, 5, "g")
    for x in (13, 21, 38, 46):
        b.box(x, 30.2, 5, 2.8, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    (square if shape == "square" else wide)(b)
    return b.image()
