"""Using the bankruptcy code for privatisation of state owned firms that have a negative value (1 July 2017).

Shows   A steel mill standing on a line, the zero of a scale. Its price tag hangs below the line, level
        with the third step down, and has a minus sign on it.
Yellow  The price: less than nothing.
Finding Some state firms owe so much that nobody would take them for free, and the bankruptcy code now gives
        a way to sell them. In the article's example the firm is worth Rs.50 and owes Rs.200: "In our
        example, the auction will reveal a price of -150."
Each step down the scale is 50 rupees, so the tag hangs at minus 150, as in the article.
Illustrative: the article names no steel firm, and the mill stands for any state owned works. All is drawn
here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/using-bankruptcy-code-for-privatisation"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A steel mill stands on a line. Below the line hangs its yellow price tag, with a minus sign on it."

# zero: y of the line; works: centre x and height of the mill; step: one step of the scale; scale: x of its squares
# tag: centre x, width, height
LAYOUT = {"square": dict(zero=29.6, ends=(4, 56), works=(32, 24.4), step=7.4, scale=8.4, tag=(32, 22, 13)),
          "wide": dict(zero=16.6, ends=(8, 48), works=(32, 13.6), step=4.05, scale=13.4, tag=(32, 12.6, 6.8))}


def mill(b, cx, ground, high):
    """A steel mill, 100 units high: sheds, blast furnace with its hoist, dust catcher, three stoves, chimney."""
    k = high / 100
    m, s, q = b.p["m"], b.p["s"], b.p["q"]
    mid = tl.mix(m, s, .5)
    put = lambda pts: [(cx + k * x, ground - k * y) for x, y in pts]

    def solid(pts, tone, edge=2.4):
        pts = put(pts)
        b.line(pts + pts[:1], edge * k, m)
        b.poly(pts, tone)

    rect = lambda x, y, w, h, tone: b.box(cx + k * x, ground - k * (y + h), k * w, k * h, tone)
    # chimney
    solid([(69, 0), (71, 92), (78, 92), (80, 0)], m)
    rect(71, 76, 7, 5, s)
    # three stoves with round tops
    for x in (27, 41, 55):
        dome = [(x + 5.5 - 5.5 * np.cos(t), 54 + 6.5 * np.sin(t)) for t in np.linspace(0, np.pi, 30)]
        solid([(x, 0)] + dome + [(x + 11, 0)], s)
        rect(x + 7.6, 0, 3.4, 54, mid)
        for y in (16, 34, 52):
            rect(x, y, 11, 1.6, m)
    # sheds with saw teeth
    for x in (-87, -71, -55):
        solid([(x, 0), (x, 36), (x + 16, 24), (x + 16, 0)], s)
    for x in (-87, -71, -55):
        for d in (3.2, 9.6):
            rect(x + d, 9, 4, 8, m)
    # the hoist that lifts ore to the top
    b.line(put([(-40, 1), (-9, 84)]), 5.6 * k, m)
    b.line(put([(-38.6, 5), (-9.6, 82.6)]), 1.5 * k, q)
    b.line(put([(-25, 41), (-25, 0)]), 2 * k, m)
    # the pipe from the top down to the dust catcher
    b.line(put([(-3, 94), (16, 94), (16, 40)]), 4.4 * k, m)
    solid([(9, 18), (9, 38), (14, 44), (18, 44), (23, 38), (23, 18), (17.5, 9), (14.5, 9)], mid)
    for x in (10, 20.4):
        rect(x, 0, 1.8, 20, m)
    # the furnace
    for x in (-14, -5.2, 3.4):
        rect(x, 0, 2.6, 18, m)
    solid([(-10, 14), (-15, 28), (-15, 34), (-9, 74), (3, 74), (9, 34), (9, 28), (4, 14)], s)
    b.poly(put([(0, 14), (4, 14), (9, 28), (9, 34), (3, 74), (-.6, 74), (3, 34), (3, 28)]), mid)
    for y, l, r in ((28, -15, 9), (44, -13.5, 7.5), (59, -11.2, 5.2)):
        rect(l, y, r - l, 2, m)
    rect(-12, 74, 18, 3, m)
    solid([(-7, 77), (-7, 88), (-3, 96), (1, 88), (1, 77)], m)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    zero = at["zero"]
    mill(b, at["works"][0], zero + .2, at["works"][1])
    a, z = at["ends"]
    b.box(a, zero, z, 1)
    # the scale below zero
    step, left = at["step"], at["scale"]
    for i in range(1, 4):
        y = zero + .5 + step * i
        for j in range(1, 5):
            b.box(left - .3, y - step + step * j / 5 - .3, .6, .6)
        b.box(left - .3, y - .5, 3.4, 1)
    # the tag, its middle on the third step
    tx, w, h = at["tag"]
    y = zero + .5 + step * 3
    cut = h * .3
    edge = [(tx - w / 2 + cut, y - h / 2), (tx + w / 2 - cut, y - h / 2), (tx + w / 2, y - h / 2 + cut), (tx + w / 2, y + h / 2),
            (tx - w / 2, y + h / 2), (tx - w / 2, y - h / 2 + cut)]
    b.line(edge + edge[:1], 1.4)
    b.poly(edge, "y")
    b.dot(tx, y - h / 2 + h * .2, h * .1)
    b.line([(tx, zero + .5), (tx, y - h / 2 + h * .17)], .6)
    b.box(tx - w * .22, y + h * .08, w * .44, h * .17)
    return b.image()
