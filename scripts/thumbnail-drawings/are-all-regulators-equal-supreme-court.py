"""Are all regulators equal? The Supreme Court doesn't think so.

Shows a courthouse cut open. Two regulators, electricity on the left and airports on the right, climb
the same first stair, to the appellate tribunal. On the right a second stair goes on, through an
opening, to the Supreme Court under the pediment. On the left the second stair ends under a closed
ceiling. Yellow: that closed ceiling.

Finding: for the same task, setting tariffs, the airport regulator may appeal to the Supreme Court and
the electricity regulators may not. "While GRIDCO casts doubts on an ERC's ability to file an appeal
against an adverse APTEL order [...] AERA can file appeals against TDSAT orders arising out of its
tariff determination orders."

Illustrative: the building is no real courthouse, and the numbers of steps and columns mean nothing. The
two sides share one middle floor, though the article names two different tribunals: APTEL for
electricity and TDSAT for airports. Drawn throughout; no picture was used.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/02/are-all-regulators-equal-supreme-court"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A courthouse cut open: from the electricity side the upper stair ends under a closed yellow ceiling, "
       "while from the airport side it goes on to the top floor.")

BOLT = ("..XX", ".XX.", "XXXX", "..XX", ".XX.", ".X..")
PLANE = ("...X...", "...X...", ".XXXXX.", "XXXXXXX", "...X...", "..XXX..")


def sign(b, x, y, rows):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "X":
                b.box(x + i, y + j)


def stair(b, x, floor, n, run):
    """n steps up from `floor`, each `run` wide and 2 high."""
    for i in range(n):
        b.box(x + i * run, floor - 2 * (i + 1), run, 4 if i else 2)


def square(b):
    b.box(6, 27, 52, 33, "q")
    for i in range(9):                                    # pediment
        b.box(30 - i * 3, 3 + i, 4 + i * 6, 1)
    b.box(6, 13, 52, 2)
    for i in range(7):                                    # the court's columns
        b.box(8 + i * 7.67, 15, 2, 10)
    b.box(6, 25, 52, 2); b.box(6, 42, 52, 2); b.box(4, 59, 56, 3)
    for x in (6, 31, 56):
        b.box(x, 25, 2, 36)
    for x0 in (8, 33):                                    # ground floor to the tribunal
        b.box(x0 + 13, 42, 8, 2, "q")
        stair(b, x0 + 5, 59, 8, 2)
        b.box(x0 + 21, 42, 2, 2)
    b.box(46, 25, 8, 2, "q")                              # the way up to the Supreme Court
    stair(b, 38, 42, 8, 2)
    stair(b, 13, 42, 7, 2)
    b.box(8, 24, 23, 5, "y")                              # and the way that is closed
    sign(b, 24, 51, BOLT)
    sign(b, 48, 52, PLANE)


def wide(b):
    b.box(4, 13, 56, 20, "q")
    for i in range(5):
        b.box(30 - i * 6.5, 1 + i, 4 + i * 13, 1)
    b.box(4, 7, 56, 1)
    for i in range(7):
        b.box(6 + i * 25 / 3, 8, 2, 5)
    b.box(4, 13, 56, 2); b.box(4, 23, 56, 2); b.box(2, 33, 60, 2)
    for x in (4, 31, 58):
        b.box(x, 13, 2, 20)
    for x0 in (6, 33):
        b.box(x0 + 9, 23, 5, 2, "q")
        stair(b, x0 + 2, 33, 5, 3)
    b.box(42, 13, 5, 2, "q")
    stair(b, 35, 23, 5, 3)
    stair(b, 8, 23, 3, 3)
    b.box(6, 12, 25, 5, "y")
    sign(b, 24, 26, BOLT)
    sign(b, 49, 26, PLANE)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (square if shape == "square" else wide)(b)
    return b.image()
