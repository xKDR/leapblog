"""Covid-19 in India in the coming months: the puzzles faced by leaders of health care organisations (15 June 2020).

Shows   Three oxygen cylinders with a hospital's cross, standing on a shelf.
Yellow  One full cylinder: oxygen is the first equipment the article tells hospitals to arrange.
Finding "Oxygen therapy is a key element." ... "It is more useful to develop a strategy that involves oxygen
        cylinders and oxygen concentrators." "All hospital beds should be equipped with oxygen ports."
Illustrative  The cylinders are our drawing. Their number, three, and the one in yellow count nothing. The picture
        shows one item on the article's list, not its case for hospitals in a city working together. That
        pale shoulders mark oxygen in India is from general knowledge, not checked.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/06/covid-19-in-india-in-coming-months"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "Three oxygen cylinders with a hospital's cross on each, the middle one in yellow."

# the cylinders' centres, their foot, width, height, the size of the fittings, the cross's height and arm, and the shelf
LAYOUT = {"square": ((14.5, 32, 49.5), 57.5, 12.4, 45, 1, 40, 3.6, (5, 54)),
          "wide": ((15, 32, 49), 33, 9.6, 27.4, .68, 22, 2.8, (7, 50))}


def cross(b, cx, cy, r, k):
    t = r * .68
    b.box(cx - r, cy - t / 2, 2 * r, t, k); b.box(cx - t / 2, cy - r, t, 2 * r, k)


def cylinder(b, cx, base, w, h, f, k):
    """A tall gas cylinder: pale shoulders, a guarded valve, a dial. f is the size of the fittings."""
    r = w / 2
    top = base - h
    arc = lambda r, t0: [(cx + r * math.cos(t), t0 + r * 1.1 * (1 - math.sin(t))) for t in (i * math.pi / 90 for i in range(91))]
    b.poly(arc(r, top), "m"); b.box(cx - r, top + r * 1.1, w, h - r * 1.1, "m")
    b.poly(arc(r - .8 * f, top + .8 * f), "s")
    b.box(cx - r + .8 * f, top + r * 1.1 - .2 * f, w - 1.6 * f, 2.8 * f, "s")
    b.box(cx - r + .8 * f, top + r * 1.1 + 3.4 * f, w - 1.6 * f, h - r * 1.1 - 3.4 * f, k)
    R = lambda x, y, ww, hh: b.box(cx + x * f, top + y * f, ww * f, hh * f, "m")
    R(-2.6, -.8, 5.2, 2.4)                                          # collar
    R(-1, -4, 2, 3.4)                                               # stem
    R(-3, -5.4, 6, 1.6)                                             # hand wheel
    R(.8, -2.9, 3, 1.1)
    b.dot(cx + 5 * f, top - 2.4 * f, 1.9 * f, "m"); b.dot(cx + 5 * f, top - 2.4 * f, 1.05 * f, "g")    # dial


def draw(shape):
    b = tl.Board(shape, PAPER)
    xs, base, w, h, f, cy, r, (sx, sw) = LAYOUT[shape]
    for cx, k in zip(xs, ("m", "y", "m")):
        cylinder(b, cx, base, w, h, f, k)
        cross(b, cx, cy, r, "m" if k == "y" else "s")
    b.box(sx, base, sw, 1.2 * max(f, .8))
    return b.image()
