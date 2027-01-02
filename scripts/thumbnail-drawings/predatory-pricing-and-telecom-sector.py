"""Predatory pricing and the telecom sector (3 April 2017).

Shows   A mast for mobile telephones, sending its signal, with a large price tag tied to it. The arrow on the
        tag points down: the price has been cut.
Yellow  The cut price.
Finding A firm that sells phone service very cheaply is often suspected of buying power over the market. In
        telecom that is hard, because any phone can call any other and a customer can leave with his number.
        The article: "If in the future, Reliance Jio tries to increase prices, nothing prevents customers
        from switching to rival firms."
Illustrative: the mast is no real mast and the tag shows no real price. All is drawn here, and no picture was
        used. (A real telephone of 1992 was tried in place of the mast and did not read as a telephone.)
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/04/predatory-pricing-and-telecom-sector"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A mobile phone mast sending out a dotted signal, with a large yellow price tag tied to it. An arrow on the tag points down."


def mast(b, cx, top, foot, wide, k=1.0):
    """A lattice mast with its panel aerials and its signal, its foot `wide` cells across."""
    half = lambda y: .55 * k + (wide / 2 - .55 * k) * ((y - top) / (foot - top)) ** 1.15
    ys = [top + (foot - top) * (i / 7) ** .85 for i in range(8)]
    for s in (-1, 1):
        b.line([(cx + s * half(y), y) for y in np.linspace(top, foot, 30)], .75 * k)
    for y, z in zip(ys, ys[1:]):
        b.line([(cx - half(y), y), (cx + half(z), z)], .4 * k)
        b.line([(cx + half(y), y), (cx - half(z), z)], .4 * k)
        b.line([(cx - half(z), z), (cx + half(z), z)], .5 * k)
    tip = top - 4.4 * k
    b.line([(cx, top + 1), (cx, tip)], .5 * k)
    b.dot(cx, tip, .7 * k)
    for y in (top + 1.2 * k, top + 4.4 * k):
        b.line([(cx - 4.6 * k, y), (cx + 4.6 * k, y)], .5 * k)
    for x in (-4.9, -2.3, 2.3, 4.9):
        b.box(cx + (x - .65) * k, top - 1 * k, 1.3 * k, 7.4 * k)
    for r, n in ((3.6, 5), (6.4, 8), (9.2, 11)):                         # the signal, a dot at a time
        for a in np.radians(np.linspace(205, 335, n)):
            b.dot(cx + r * k * np.cos(a), tip + r * k * np.sin(a), .42 * k)


def tag(b, x, y, w, h):
    """A price tag with a hole at its top and an arrow pointing down."""
    c = w * .28
    b.poly([(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h), (x, y + h), (x, y + c)], "y")
    mid = x + w / 2
    b.dot(mid, y + w * .17, w * .085, "m"); b.dot(mid, y + w * .17, w * .045, "g")
    top, tip, a = y + h * .34, y + h * .86, w * .30
    b.box(mid - w * .085, top, w * .17, tip - top - a * .9)
    b.poly([(mid - a, tip - a), (mid + a, tip - a), (mid, tip)])
    return mid, y + w * .17


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        k, cx, top, foot, wide = 1, 17, 19, 57.5, 14
        x, y, w, h, bend = 34.5, 21.5, 22.5, 32, (40, 13)
    else:
        k, cx, top, foot, wide = .62, 20.5, 11.4, 32, 8.4
        x, y, w, h, bend = 35.5, 11, 13.5, 18.6, (39, 6)
    mast(b, cx, top, foot, wide, k)
    left = 5 if shape == "square" else 13
    b.box(left, foot, 64 - 2 * left, .9 if shape == "square" else .8)
    hx, hy = tag(b, x, y, w, h)
    ax, ay = cx + 4.9 * k, top + 2.8 * k
    u = np.linspace(0, 1, 40)
    b.line(list(zip((1 - u) ** 2 * ax + 2 * u * (1 - u) * bend[0] + u * u * hx, (1 - u) ** 2 * ay + 2 * u * (1 - u) * bend[1] + u * u * hy)),
           .55 if shape == "square" else .4)
    return b.image()
