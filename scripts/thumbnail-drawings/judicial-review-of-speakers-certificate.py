"""Judicial review of the Speaker's certificate on the Aadhar Bill (1 March 2017).

Shows   A printed bill in Parliament that has just been stamped. The stamp is a rupee sign in a ring, for a
        money bill, and the hand stamp is lifted above it.
Yellow  The mark of the stamp: the Speaker's certificate that the bill is a money bill.
Finding The Speaker certified the Aadhaar Bill as a money bill, so the upper house had no say in it. The
        Constitution calls that decision final, and the Supreme Court has three times declined to question it.
        The authors argue that final does not mean beyond the courts: the Constitution "does not explicitly bar
        judicial review".
Illustrative: the Speaker certifies a bill in writing. The stamp stands for the certificate and copies no
        real one. All is drawn here, and no picture was used.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/03/judicial-review-of-speakers-certificate"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A printed bill with a large round yellow stamp on it, marked with the rupee sign. The hand stamp is lifted above the page."


def rupee(b, cx, cy, h):
    """The rupee sign, h cells high."""
    w, t = h * .62, h * .105
    x, y = cx - w / 2, cy - h / 2
    b.box(x, y, w, t); b.box(x, y + h * .235, w, t)
    a = np.linspace(-np.pi / 2, np.pi / 2, 30)
    r = (h * .47) / 2
    b.line([(x + w * .1, y + t / 2)] + [(x + w * .38 + r * np.cos(v), y + t / 2 + r + r * np.sin(v)) for v in a]
           + [(x + w * .06, y + t / 2 + 2 * r)], t)
    b.line([(x + w * .1, y + t / 2 + 2 * r), (x + w * .72, y + h)], t)


def page(b, x, y, w, h, n, title=True):
    e = .8
    b.box(x, y, w, h)
    b.box(x + e, y + e, w - 2 * e, h - 2 * e, "g")
    if title:
        b.box(x + w * .28, y + h * .1, w * .44, h * .035)
    for i in range(n):
        b.box(x + w * .13, y + h * (.2 + .68 * i / (n - 1)), w * (.74 if i < n - 1 else .45), h * .024, "s")


def mark(b, cx, cy, r):
    b.dot(cx, cy, r, "y"); b.dot(cx, cy, r * .88); b.dot(cx, cy, r * .78, "y")
    rupee(b, cx + r * .03, cy, r * .98)


def stamp(b, cx, foot, w, h):
    """A hand stamp with a turned handle, its rubber yellow with ink."""
    v = [0, .03, .09, .17, .25, .34, .43, .52, .60, .66, .705]
    u = [.10, .19, .25, .27, .25, .18, .115, .095, .115, .17, .26]
    vs = np.linspace(0, .705, 80)
    us = np.interp(vs, v, u)
    us = np.convolve(np.pad(us, 4, "edge"), np.ones(9) / 9, "valid")
    b.poly([(cx + p * w, foot - h + q * h) for q, p in zip(vs, us)] + [(cx - p * w, foot - h + q * h) for q, p in zip(vs[::-1], us[::-1])])
    b.box(cx - w / 2, foot - .305 * h, w, .195 * h)
    b.box(cx - w / 2, foot - .11 * h, w, .11 * h, "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        page(b, 11, 19.5, 42, 39, 8, title=False)
        mark(b, 32, 44, 11.5)
        stamp(b, 32, 29, 23, 23.5)
    else:
        page(b, 11, 3.5, 23, 29, 8)
        mark(b, 22.5, 20.5, 8)
        stamp(b, 45.5, 32.5, 15, 19)
    return b.image()
