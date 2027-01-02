"""Legislative strategy for setting up an independent debt management agency (6 October 2016).

Shows   A railway line from above with a set of points. The old line runs straight on to piles of coins, the
        central bank's work on money. The points are set for a new line, which leads to a government bond.
Yellow  The new line, the lever of its points and the bond: public debt moved out of the central bank.
Finding The central bank manages the government's debt as well as its money, and the article sets out how the
        law can move that work in steps, so that the debt management work, "which conflicts with monetary
        policy, be placed in an independent Public Debt Management Agency".
Illustrative: the railway stands for the change of law and is not in the article. The bond copies no real
        one. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/10/legislative-strategy-for-setting-up"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A railway line seen from above splits in two. The old black line runs on to piles of coins, and a new yellow line "
       "turns off to a government bond.")


def rails(b, pts, gauge, k, sleepers, w=.95, gap=2.7, start=0.):
    """A track along pts (dense points, in cells): sleepers first, then two rails."""
    p = np.asarray(pts, float)
    t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    along = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    for d in np.arange(start + gap / 2, along[-1] - gap / 4, gap):
        i = int(np.searchsorted(along, d))
        c, a, u = p[i], n[i] * gauge * .95, t[i] * .55
        b.poly([c - a - u, c + a - u, c + a + u, c - a + u], sleepers)
    for s in (-1, 1):
        q = p + n * s * gauge / 2
        for (x, y), (u, v) in zip(q, q[1:]):
            for f in (0, .33, .67):
                b.dot(x + (u - x) * f, y + (v - y) * f, w / 2, k)


def coins(b, cx, base, k):
    """Three piles of coins, 16k wide, standing on `base`."""
    for i, n in enumerate((4, 6, 3)):
        for j in range(n):
            b.box(cx + (-8 + i * 5.6) * k, base - (j + 1) * 2.1 * k, 4.8 * k, 1.5 * k)


def bond(b, cx, y, k):
    """A bond with a border, a few lines and a seal, 15k wide and 19k high."""
    x = cx - 7.5 * k
    b.box(x, y, 15 * k, 19 * k); b.box(x + .9 * k, y + .9 * k, 13.2 * k, 17.2 * k, "y")
    b.frame(x + 1.9 * k, y + 1.9 * k, 11.2 * k, 15.2 * k, "m", .35 * k)
    b.box(x + 4 * k, y + 3.6 * k, 7 * k, 1.5 * k)
    for i in range(3):
        b.box(x + 3.4 * k, y + (6.7 + i * 1.6) * k, 8.2 * k, .6 * k)
    for sx in (-1, 1):
        b.poly([(cx + sx * .3 * k, y + 13 * k), (cx + sx * 2 * k, y + 13 * k), (cx + sx * 1.7 * k, y + 16.4 * k), (cx + sx * 1 * k, y + 15.7 * k), (cx + sx * .3 * k, y + 16.4 * k)])
    b.dot(cx, y + 13 * k, 2 * k); b.dot(cx, y + 13 * k, 1.1 * k, "y")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    t = np.linspace(0, 1, 200)[:, None]
    ease = lambda a, c, d, e: (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c + 3 * (1 - t) * t * t * d + t ** 3 * e
    P = lambda *v: np.array(v, float)
    if shape == "square":
        x0, x1, y0, ym, y1, g = 21.5, 46.5, 59, 55, 26.2, 5.8
        old = np.linspace(P(x0, ym), P(x0, y1), 200)
        new = np.vstack([np.linspace(P(x0, y0), P(x0, ym), 60), ease(P(x0, ym), P(x0, 38), P(x1, 43), P(x1, y1))[1:]])
        rails(b, old, g, "m", "s", 1.2, 2.9)
        rails(b, new, g, "y", "m", 1.5, 2.9)
        coins(b, x0, 23.4, .96)
        bond(b, x1, 5.2, .96)
        lx, ly = x0 - 10.2, ym - 3.4                                     # the lever of the points
        b.box(lx, ly, 6.4, .8); b.box(lx - 1.4, ly - .9, 2.6, 2.6)
        b.line([(lx - .1, ly + .4), (lx - 1.9, ly - 6)], .8); b.dot(lx - 1.9, ly - 6, 1.25, "y")
    else:
        y0, y1, x0, xm, x1, g = 26.2, 10.4, 4, 14, 43, 5
        old = np.linspace(P(xm, y0), P(x1, y0), 200)
        new = np.vstack([np.linspace(P(x0, y0), P(xm, y0), 60), ease(P(xm, y0), P(29, y0), P(25, y1), P(x1, y1))[1:]])
        rails(b, old, g, "m", "s", 1, 2.5)
        rails(b, new, g, "y", "m", 1.25, 2.5)
        coins(b, 52, 31.4, .88)
        bond(b, 52, 3, .8)
        lx, ly = xm - 1.2, y0 - 8.4
        b.box(lx, ly, .7, 5.2); b.box(lx - .8, ly - 1.2, 2.3, 2.3)
        b.line([(lx + .35, ly - .2), (lx - 4.6, ly - 2)], .7); b.dot(lx - 4.6, ly - 2, 1.1, "y")
    return b.image()
