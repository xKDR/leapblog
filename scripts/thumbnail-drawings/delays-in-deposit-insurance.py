"""Thumbnail for "Delays in deposit insurance" (2019-04-09).

Shows: a bank with its shutter down and locked. Five black steps lead to the dotted outline of a
banknote, where the money was due, and twenty yellow steps more lead to the banknote itself. Each
step is a month.

Yellow: the twenty extra months, and the money at the end of them. The article: "it took an average of
2.10 years for the disbursement of the amount by DICGC. This is five times the statutory limit of five
months." Five black and twenty yellow make 25 months, which is 2.10 years rounded.

Illustrative: the bank and the banknote are general ones, and the turns of the path mean nothing.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/04/delays-in-deposit-insurance"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A locked bank, a short run of black steps to an empty banknote, and a long run of yellow steps to the real one."


def note(b, x, y, w, h, solid=True):
    """A banknote, or the dotted outline of one that did not come."""
    if not solid:
        n, m = round(w / 2), round(h / 2)
        for i in range(n):
            b.box(x + i * (w - 1) / (n - 1), y, 1, 1); b.box(x + i * (w - 1) / (n - 1), y + h - 1, 1, 1)
        for j in range(1, m - 1):
            b.box(x, y + j * (h - 1) / (m - 1), 1, 1); b.box(x + w - 1, y + j * (h - 1) / (m - 1), 1, 1)
        return
    b.box(x, y, w, h, "m")
    b.box(x + 1.2, y + 1.2, w - 2.4, h - 2.4, "y")
    b.dot(x + w / 2, y + h / 2, h * .2, "m")
    for i in (x + 2.6, x + w - 4.2):
        b.box(i, y + h / 2 - .8, 1.6, 1.6, "m")


def bank(b, dy):
    """The bank, shut: a flat-roofed building with its shutter down and a padlock on it."""
    b.box(4, 10 + dy, 16, 2.5); b.box(5, 12.5 + dy, 14, 13.5); b.box(3, 26 + dy, 18, 1.5)
    b.box(7, 15.5 + dy, 10, 10.5, "s")
    b.dot(12, 12.8 + dy, 1.7, "g"); b.dot(12, 12.8 + dy, .7)      # a coin over the door: a bank
    for i in range(4):
        b.box(7, 17.4 + dy + i * 2.4, 10, .6, "m")
    b.frame(10.25, 17.2 + dy, 3.5, 4, "g", .9)
    b.box(9, 19.8 + dy, 6, 5, "g"); b.box(11.4, 21.5 + dy, 1.2, 1.8, "m")


# the bank's shift; the five months: row; the dotted note; the path: rows, and squares on the last one; the money
LAYOUT = {"square": (0, 18, (46, 14.5, 15, 10), (28.5, 33.5, 38.5, 43.5, 48.5), 7, (42, 44, 19, 12)),
          "wide": (-8.5, 8, (46, 4.5, 15, 10), (None, 16.5, 20.5, 24.5, 28.5), 8, (46, 25.5, 15, 9))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    dy, month, empty, rows, last, money = LAYOUT[shape]
    bank(b, dy)
    for i in range(5):                                            # the five months the law allows
        b.box(23 + i * 4.6, month, 3, 3)
    note(b, *empty, solid=False)                                  # the money that should have come then
    down = [(52, y) for y in rows[:2] if y is not None]
    back = [(52 - 5 * i, rows[2]) for i in range(10)]
    sq = down + back + [(7, rows[3])] + [(7 + 5 * i, rows[4]) for i in range(last)]
    assert len(sq) == 20
    for x, y in sq:
        b.box(x, y, 3, 3, "y")
    note(b, *money)
    return b.image()
