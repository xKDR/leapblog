"""Problematic terms in the demonetisation debate (25 November 2016).

Shows   An open dictionary. The left page has neat entries. A thumb index is cut into its edge. The right page has one large entry with a small
        banknote as its picture, and the space for its meaning holds only rows of dots.
Yellow  The empty meaning: what the word for this act on banknotes really stands for.
Finding The debate used the Government's words without asking what they mean, and the first of them hides the
        act it names: "This is expropriation, not demonetisation." "Yet, most of this discourse follows a
        predefined framework, using terms and nomenclatures propagated by the Government."
Illustrative: the dictionary is a sign and is not in the article. Its entries hold no words and their number
counts nothing. The banknote copies no real note. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/11/problematic-terms-in-demonetisation"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("An open dictionary. On its right page a small banknote illustrates a large entry, and the space for the meaning is a yellow "
       "block with only rows of dots in it.")


class Book:
    """An open book about the line x = 32. Everything on its pages follows their curve."""

    def __init__(self, b, wide, top, high, rise):
        self.b, self.wide, self.top, self.high, self.rise = b, wide, top, high, rise

    def up(self, x):
        u = np.clip(abs(x - 32) / self.wide, .035, 1)
        return -self.rise * np.sin(np.pi * u ** .55)

    def strip(self, x, y, w, h, k="m"):
        """A box on a page, x from the fold and y from the top of the page."""
        xs = np.linspace(32 + x, 32 + x + w, 90)
        ys = [self.top + y + self.up(v) for v in xs]
        self.b.poly(list(zip(xs, ys)) + [(u, v + h) for u, v in zip(xs[::-1], ys[::-1])], k)

    def dot(self, x, y, r, k="m"):
        self.b.dot(32 + x, self.top + y + self.up(32 + x), r, k)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        W, top, H, rise, e = 25, 15, 35, 2.6, 1.3
        rows, step, t = 5, 6.2, 1.2
        note, mean, lines, gap = (4, 4, 11, 7.4), (4, 15, 17.4, 16), 3, 4.4
    else:
        W, top, H, rise, e = 25, 6.3, 23.4, 1.9, 1.1
        rows, step, t = 4, 5, 1.1
        note, mean, lines, gap = (3.8, 2.8, 9.4, 6.2), (3.8, 10.8, 17.4, 9.8), 2, 4
    k = Book(b, W, top, H, rise)
    b.box(32 - W - 1.6, top, 2 * W + 3.2, H + 3.2)                       # the cover
    k.strip(-W - 1.6, -1, 2 * W + 3.2, H + 2)
    k.strip(-W, 0, W, H + e, "s"); k.strip(0, 0, W, H + e, "s")          # the edges of the pages underneath
    k.strip(-W, 0, W, H, "g"); k.strip(0, 0, W, H, "g")
    k.strip(-.4, -.9, .8, H + e + 1.2)                                   # the fold
    for i in range(5):                                                   # the thumb index cut into the edge of a dictionary
        k.dot(W - .1, H * (.14 + .18 * i), 1.15)
    y0 = (H - (rows - 1) * step - 2.2 * t - 1.3) / 2
    for i in range(rows):                                                # the entries: a headword and its meaning
        y = y0 + i * step
        k.strip(-W + 3.6, y, (7, 9, 6, 8, 7.4)[i], t)
        k.strip(-W + 3.6, y + t + 1, W - 7.6, t * .8, "s")
        if shape == "square":
            k.strip(-W + 3.6, y + t + 1, W - 7.6 - (3, 0, 5, 1.6, 4)[i], t * .8, "s")
    x, y, w, h = note                                                    # the picture: a banknote
    k.strip(x, y, w, h); k.strip(x + .7, y + .7, w - 1.4, h - 1.4, "q")
    k.dot(x + w / 2, y + h / 2, h * .24)
    for u in (x + 1.7, x + w - 2.9):
        k.strip(u, y + h / 2 - .6, 1.2, 1.2)
    k.strip(x + w + 1.6, y + h / 2 - 1.9, mean[2] - w - 1.6, 1.6)        # the headword
    k.strip(x + w + 1.6, y + h / 2 + .9, (mean[2] - w - 1.6) * .6, 1, "s")
    x, y, w, h = mean                                                    # the meaning, which is missing
    k.strip(x, y, w, h, "y")
    n, s = 7, 1.1
    for j in range(lines):
        v = y + h / 2 + (j - (lines - 1) / 2) * gap - s / 2
        for i in range(n):
            k.strip(x + 1.9 + i * (w - 3.8 - s) / (n - 1), v, s, s)
    return b.image()
