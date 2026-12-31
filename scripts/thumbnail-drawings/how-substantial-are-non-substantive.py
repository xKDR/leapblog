"""How substantial are non-substantive hearings in Indian courts: Some estimates from Bombay (6 December 2023).

Shows   Ten case files on a shelf, one year after filing. The gavel is with the two that have had a substantive hearing.
Yellow  The eight files that have had none.
Finding "This means that only 20% of the cases can be expected to get a substantive hearing by the end of the first
        year from filing." (the Debt Recovery Tribunal, Bombay; 80% had none)
Checked 80% at the Debt Recovery Tribunal, the worst of the three courts. The article gives 60% for the Bombay High Court
        and 70% for the National Company Law Tribunal.
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/12/how-substantial-are-non-substantive"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "Ten case files on a shelf, eight of them yellow and still waiting and two of them black, with a judge's gavel by the black ones."
# files: left edge, width, gap, top, foot    shelf: left, width, height    gavel: x, y, size    block: x, y, width, height
LAYOUT = {"square": ((2.95, 5, .9, 24, 56), (2, 60, 2.5), (45.5, 8.5, .68), (39.5, 18, 12, 1.75)),
          "wide": ((2.5, 4, .7, 4, 31), (1.5, 61, 2.5), (54.2, 15.5, .5), (50.3, 29.25, 11.2, 1.75))}


def gavel(b, cx, cy, s, deg):
    """A gavel: cx, cy is the middle of the head; the handle runs down and to the right."""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    at = lambda u, v: (cx + s * (u * c - v * n), cy + s * (u * n + v * c))
    rect = lambda u0, v0, u1, v1, k: b.poly([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], k)
    for u0, v0, u1, v1, k in ((-1.1, 3, 1.1, 19, "m"), (-1.7, 14, 1.7, 21, "m"), (-6, -3.6, 6, 3.6, "m"), (-4.6, -3.7, -3.8, 3.7, "g"),
                              (3.8, -3.7, 4.6, 3.7, "g"), (-7, -4.5, -4.6, 4.5, "m"), (4.6, -4.5, 7, 4.5, "m")):
        rect(u0, v0, u1, v1, k)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (x0, w, g, top, base), (left, long, thick), (gx, gy, size), block = LAYOUT[shape]
    for i in range(10):
        x, heard = x0 + i * (w + g), i > 7
        ink = "g" if heard else "m"
        b.box(x, top, w, base - top, "m" if heard else "y")
        b.box(x + w / 5, top + 4, w * .6, 9, ink)
        b.dot(x + w / 2, base - 5, w * .22, ink)
    b.box(left, base, long, thick)
    gavel(b, gx, gy, size, -45)
    b.box(*block)
    return b.image()
