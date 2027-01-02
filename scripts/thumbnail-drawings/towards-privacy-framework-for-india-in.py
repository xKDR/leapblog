"""Towards a privacy framework for India in the age of the internet (2 November 2016).

Shows   A laptop with a pair of curtains hung across its screen, half drawn. On the screen
        behind them is a heart in square pixels, for a person's private life.
Yellow  What can still be seen between the curtains.
Finding People need privacy on the internet both from the State and from firms, and India has no law that gives
        it: "Privacy protections are thus required not only from the State but also from the private sector."
Illustrative: the curtains stand for a privacy law and are not in the article. The screen copies no real
        service. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/11/towards-privacy-framework-for-india-in"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A laptop with curtains half drawn across its screen. In the gap between them a yellow screen shows a black heart."


def curtain(b, x0, x1, y0, y1, tie, folds):
    """One curtain from the rod down, gathered at the height `tie` towards its outer side."""
    left = x0 < b.cols / 2
    out, inn = (x0, x1) if left else (x1, x0)
    ys = np.linspace(y0, y1, 120)
    u = (ys - y0) / (y1 - y0)
    def edge(f):                                                         # f: 0 at the outer side, 1 at the inner
        pull = np.where(u < tie, np.sin(np.clip(u / tie, 0, 1) * np.pi / 2) ** 2.4,
                        1 - .55 * np.clip((u - tie) / (1 - tie), 0, 1) ** .8)
        return out + (inn - out) * f * (1 - .5 * pull)
    for i in range(folds):
        a, z = edge(i / folds), edge((i + 1) / folds)
        b.poly([*zip(a, ys), *zip(z[::-1], ys[::-1])], "s" if i % 2 else "q")
    for i in range(folds + 1):
        b.line([*zip(edge(i / folds), ys)], .3)
    k = int(tie * 119)
    b.line([(edge(0)[k], ys[k]), (edge(1)[k], ys[k] + .2)], 1.3)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        x, y, w, h, base, ov, t = 9, 12, 46, 35, 3.6, 4, 1.5
    else:
        x, y, w, h, base, ov, t = 16, 3.2, 32, 25.4, 2.6, 3, 1.15
    b.box(x + .8, y, w - 1.6, h); b.box(x, y + .8, w, h - .8)            # the lid
    sx, sy, sw, sh = x + t, y + t, w - 2 * t, h - 2 * t
    b.box(sx, sy, sw, sh, "y")
    cx, k = b.cols / 2, sw / 43
    top, u = sy + sh * .5, 1.9 * k                                       # what is behind: a heart, for a private life
    for j, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for i, c in enumerate(row):
            if c == "1":
                b.box(cx + (i - 3.5) * u, top + j * u, u * 1.01, u * 1.01)
    rod = sy + 1.9 * k
    curtain(b, sx, sx + sw * .47, rod, sy + sh, .68, 6)
    curtain(b, sx + sw * .53, sx + sw, rod, sy + sh, .68, 6)
    b.box(sx, sy, sw, rod - sy + .55 * k)
    for i in range(14):
        b.dot(sx + sw * (i + .5) / 14, rod, .95 * k); b.dot(sx + sw * (i + .5) / 14, rod, .45 * k, "g")
    b.box(x - ov, y + h + .45, w + 2 * ov, base * .62)
    b.poly([(x - ov, y + h + .44 + base * .62), (x + w + ov, y + h + .44 + base * .62), (x + w + ov - 2, y + h + .45 + base), (x - ov + 2, y + h + .45 + base)])
    b.box(cx - 4 * k, y + h + .45, 8 * k, base * .28, "s")
    return b.image()
