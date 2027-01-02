"""Bankruptcy process and the utilisation of assets (3 July 2017).

Shows   An apron seen from above with forty airliners parked in rows, and one airliner flying over them.
Yellow  The plane that keeps flying: what a good bankruptcy process would do for an airline's planes.
Finding A plane on the ground is wasted capital: "As an example, it appears that 40 planes belonging to
        Kingfisher sat idle for a year." A good process protects the airline as a going concern: "No planes
        should be grounded. No flights should be cancelled."
The forty parked planes are the article's number. The planes are plain and carry no airline's mark. The
yellow plane is drawn larger because it is nearer to us. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/bankruptcy-process-and-utilisation-of"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "Forty grey airliners parked in rows, seen from above, and one large yellow airliner flying over them."


def bend(p, q, r, n=24):
    return [tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p, q, r)) for u in np.linspace(0, 1, n)]


# the right half of an airliner from above, nose up, ten units from the centre to the nose
BODY = bend((0, -10), (.95, -9.5), (1, -7.2)) + [(1, 4)] + bend((1, 4), (.9, 7.6), (.25, 9.6)) + [(0, 9.9)]
WING = [(.7, -2.9), (1.5, -2.2), (9.5, 3.1), (9.75, 4.3), (4.2, 2.3), (.7, 2.2)]
TAIL = [(.3, 6.3), (3.7, 8.5), (3.75, 9.3), (.3, 8.7)]
ENGINE = bend((2.75, -2.3), (3.3, -3), (3.85, -2.3)) + [(3.75, .2), (2.85, .2)]


def plane(b, cx, cy, k, c, turn=0.0, edge=None, e=0.0):
    t = np.radians(turn)
    at = lambda u, v: (cx + k * (u * np.cos(t) - v * np.sin(t)), cy + k * (u * np.sin(t) + v * np.cos(t)))
    parts = [[at(s * u, v) for u, v in p] for p in (ENGINE, WING, TAIL, BODY) for s in (1, -1)]
    if edge:
        for p in parts:
            b.line(p + p[:1], 2 * e, edge)
    for p in parts:
        b.poly(p, c)
    if edge:                                                              # the cockpit windows
        b.poly([at(u, v) for u, v in ((-.66, -8.05), (-.4, -8.75), (.4, -8.75), (.66, -8.05), (0, -8.3))], edge)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        xs, ys, k = np.linspace(7.6, 56.4, 8), np.linspace(8.4, 55.6, 5), .31
    else:
        xs, ys, k = np.linspace(7, 57, 10), np.linspace(6, 30, 4), .25
    for y in ys:
        for x in xs:
            plane(b, x, y, k, "s")
    if shape == "square":
        plane(b, 34.4, 29.8, 1.95, "y", 45, "m", .5)
    else:
        plane(b, 33.6, 16.5, 1.32, "y", 45, "m", .4)
    return b.image()
