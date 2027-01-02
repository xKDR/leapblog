"""Intrusive detail in the rules associated with de-monetisation (30 November 2016).

Shows   A cash machine with one banknote half out of its slot. Four bands of tape are wound round the
        machine, across its screen, its keys and its slot.
Yellow  The tape: the rules on taking out one's own money. There are four bands because the article lists
        four changes of the rules in November 2016, on the 13th, 14th, 21st and 28th.
Finding The rules on taking out cash went into ever finer detail and changed every few days, until the
        authorities were caught in them: "Once government embarks on intrusive involvement in society,
        there is a high likelihood of the authorities tying themselves into knots."
Illustrative: the machine, the note and the tape are drawn here and copy no real machine or note. No
picture was fetched.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/11/intrusive-detail-in-rules-associated"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "A cash machine with a banknote half out of its slot, wound round with four crossing bands of yellow tape."


def band(b, x0, y0, x1, y1, w=2.9):
    """One straight band of tape from the left edge of the machine to the right, with a dark line on each side."""
    for t, c in ((w + 1, "m"), (w, "y")):
        b.poly([(x0, y0 - t / 2), (x1, y1 - t / 2), (x1, y1 + t / 2), (x0, y0 + t / 2)], c)


def note(b, x, y, w, h):
    """A banknote standing out of the slot, its lower edge showing."""
    b.box(x - .5, y, w + 1, h + .5); b.box(x, y, w, h, "g")
    b.box(x + 1, y + h - 1.6, w - 2, .6, "s")
    for u in (x + 1, x + w - 1.6):
        b.box(u, y, .6, h - 1, "s")
    b.dot(x + w / 2, y + h / 2 - .4, min(h, w) * .26, "s")
    for u in (x + 2.6, x + w - 4):
        b.box(u, y + h / 2 - 1.1, 1.4, 1.4, "s")


def machine(b, x, y, w, h):
    """The machine: a dark case with a screen, keys, a card slot and the slot for notes. Returns the slot."""
    b.box(x, y + 1, w, h - 1); b.box(x + 1, y, w - 2, 1)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        b.box(6, 56, 52, 1)
        x, y, w, h = 13, 6, 38, 50
        machine(b, x, y, w, h)
        b.box(x + 4, y + 4, w - 8, 18, "s"); b.box(x + 5, y + 5, w - 10, 16, "q")
        for i in range(3):                                               # the keys
            for j in range(3):
                b.box(x + 5 + i * 3.2, y + 25.4 + j * 2.9, 2.2, 1.9, "s")
        b.box(x + 21, y + 25.6, 12, 1.4, "s")                            # the card slot
        b.box(x + 21, y + 29, 12, 5, "s"); b.box(x + 22, y + 30, 10, 3, "q")
        b.box(x + 4, y + 37, w - 8, 2.2, "s"); b.box(x + 5, y + 37.6, w - 10, 1, "m")
        note(b, x + 8, y + 38.2, 22, 7.6)
        L, R = x - 1, x + w + 1
        for ya, yb in ((10, 24), (30, 11.5), (23, 37), (47.4, 37.6)):
            band(b, L, ya, R, yb)
    else:
        b.box(4, 32.5, 56, .8)
        x, y, w, h = 14, 3, 36, 29.5
        machine(b, x, y, w, h)
        b.box(x + 3, y + 3, 18, 14, "s"); b.box(x + 3.8, y + 3.8, 16.4, 12.4, "q")
        for i in range(3):
            for j in range(3):
                b.box(x + 24 + i * 3.1, y + 3.4 + j * 2.8, 2.2, 1.9, "s")
        b.box(x + 24, y + 13.4, 8.4, 1.3, "s")
        b.box(x + 3, y + 19.2, w - 6, 1.8, "s"); b.box(x + 4, y + 19.7, w - 8, .8, "m")
        note(b, x + 8, y + 20.2, 20, 6)
        L, R = x - 1, x + w + 1
        for ya, yb in ((6, 14.5), (17.5, 6), (13, 22.5), (29, 22.3)):
            band(b, L, ya, R, yb, 2.2)
    return b.image()
