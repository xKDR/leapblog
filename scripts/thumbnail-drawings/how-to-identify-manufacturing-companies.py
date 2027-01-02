"""How to identify manufacturing companies for GDP estimation (4 October 2016).

Shows   A tray of nine compartments, eight with a gear wheel in them and one with a shopping bag that
        bears a dotted gear as its label. The wide picture has ten compartments, nine of them with gears.
Yellow  The shopping bag: a trading firm that has been counted as a maker of goods.
Finding The official data on companies puts some firms in the wrong class, for example "firms that operate as
        non-manufacturing entities, but have their NIC codes registered in a manufacturing activity", and
        "wrongly classified companies will show an incorrect GVA contribution".
Illustrative: the tray is not in the article. One in nine is not a count: "the extent of distortion in the GVA
        estimate is unknown". All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/10/how-to-identify-manufacturing-companies"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A tray with nine compartments. Eight hold black gear wheels and one holds a yellow shopping bag."

# teeth, hub and what lies between: round holes, spokes or a solid disc
GEARS = [(14, "spokes", 5), (10, "solid", 0), (18, "holes", 6), (12, "holes", 4), (16, "spokes", 6), (11, "spokes", 4), (15, "solid", 0), (13, "holes", 5), (9, "spokes", 3)]


def gear(b, cx, cy, r, teeth, kind, n, bg, turn=0.):
    a = lambda t, d: (cx + d * np.cos(t), cy + d * np.sin(t))
    root, pts, step = r * .84, [], 2 * np.pi / teeth
    for i in range(teeth):
        m = turn + i * step
        pts += [a(m - step * .3, root), a(m - step * .19, r), a(m + step * .19, r), a(m + step * .3, root)]
    b.poly(pts); b.dot(cx, cy, root * 1.005)
    if kind == "spokes":
        b.dot(cx, cy, r * .62, bg)
        for i in range(n):
            t = turn + 2 * np.pi * i / n
            b.line([(cx, cy), a(t, r * .68)], r * .15)
        b.dot(cx, cy, r * .28)
    elif kind == "holes":
        for i in range(n):
            b.dot(*a(turn + 2 * np.pi * i / n, r * .52), r * (.17 if n > 4 else .2), bg)
    else:
        b.dot(cx, cy, r * .58, bg); b.dot(cx, cy, r * .5)
    b.dot(cx, cy, r * .13, bg)


def bag(b, cx, cy, h):
    """A shopping bag with two handles, h high in all."""
    w, top, body = h * .7, cy - h * .5, h * .7
    y = cy + h * .5 - body
    arc = [(cx + w * .22 * np.cos(t), y + h * .02 - h * .27 * np.sin(t)) for t in np.linspace(0, np.pi, 40)]
    b.line(arc, h * .062)
    b.poly([(cx - w * .46, y), (cx + w * .46, y), (cx + w * .54, y + body), (cx - w * .54, y + body)], "y")
    for s in (-1, 1):
        b.dot(cx + s * w * .22, y + h * .12, h * .045); b.line([(cx + s * w * .22, y), (cx + s * w * .22, y + h * .12)], h * .062)
    for i in range(12):                                                  # the label it does not deserve: a gear, only dotted
        t, u = 2 * np.pi * i / 12, h * .022
        b.box(cx + h * .17 * np.cos(t) - u, y + h * .415 + h * .17 * np.sin(t) - u, 2 * u, 2 * u)
    b.box(cx - h * .035, y + h * .38, h * .07, h * .07)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    cols, rows, cell, wall, odd = (3, 3, 16.2, 1.3, 5) if shape == "square" else (5, 2, 11, 1, 7)
    w, h = cols * cell + (cols + 1) * wall, rows * cell + (rows + 1) * wall
    x0, y0 = (b.cols - w) / 2, (b.rows - h) / 2
    b.box(x0, y0, w, h)
    for i in range(cols * rows):
        x, y = x0 + wall + (i % cols) * (cell + wall), y0 + wall + (i // cols) * (cell + wall)
        b.box(x, y, cell, cell, "q")
        b.box(x, y, cell, wall * .9, "s"); b.box(x, y, wall * .9, cell, "s")     # the shade inside each compartment
        cx, cy = x + cell / 2 + wall * .35, y + cell / 2 + wall * .35
        if i == odd:
            bag(b, cx, cy, cell * .78)
        else:
            t, kind, n = GEARS[i % len(GEARS)]
            gear(b, cx, cy, cell * .39, t, kind, n, "q", i * .37)
    return b.image()
