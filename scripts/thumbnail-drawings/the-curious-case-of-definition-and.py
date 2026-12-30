"""The curious case of definition and adjudication of front running in India (2026-09-02): a drawn idea.

Shows   A queue of orders at a counter. A small order has left its place at the back, gone over the
        large one and got in front of it. The dotted outline is the place it left.
Yellow  The order that got in ahead, and the way it went.
Finding Front running is "a trade or position taken in advance of a large order", yet "neither the SEBI
        Act nor the PFUTP Regulations define front running."

The picture shows what front running is. It does not show that the law fails to define it, or the 33
orders the authors studied. The queue and the counter are our image, not in the article; orders on an
exchange are matched by computer. The number and sizes of the orders are illustrative.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/09/the-curious-case-of-definition-and"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Paper orders queuing at a counter; a dotted yellow trail shows that a small yellow order has left the back of the queue "
       "and got in front of a large black one.")


def sheet(b, floor, x, w, h, k, ink, n, corner, first=2.4, gap=3):
    """An order standing on the floor: its turned corner in steps, and n lines of writing."""
    b.box(x, floor - h, w, h, k)
    for i in range(corner):
        b.box(x + w - corner + i, floor - h, 1, i + 1, "g")
    for i in range(n):
        b.box(x + 1.6, floor - h + first + i * gap, (w - 3.2) * (.6 if i in (0, n - 1) else 1), 1.3, ink)


def place_left(b, x, y, across, down, dx, dy):
    """The dotted outline of an order that is no longer there."""
    for i in range(across):
        for j in range(down):
            if i in (0, across - 1) or j in (0, down - 1):
                b.box(x + i * dx, y + j * dy, 1, 1, "m")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        f = 53
        b.box(0, f, 64, 1.5)
        b.box(48, 23, 13, 30); b.box(46, 20, 17, 3); b.box(50.5, 27, 8, 10, "g"); b.box(46, 39, 17, 2)
        sheet(b, f, 20, 15, 26, "m", "g", 7, 3)
        sheet(b, f, 11, 7.5, 12, "s", "g", 3, 2)
        sheet(b, f, 36.6, 7.8, 12, "y", "m", 3, 2)
        place_left(b, 2, f - 12.4, 4, 6, 2, 2.2)
        b.curve((5.5, 37), (22, -11), (40.5, 37.5), "y", 1.2, 2.4)
    else:                                     # lower and wider: more room between the same five things
        f = 32
        b.box(0, f, 64, 1.5)
        b.box(50, 11, 11, 21); b.box(48, 8, 15, 3); b.box(52, 14, 7, 7, "g"); b.box(48, 23, 15, 2)
        sheet(b, f, 20.5, 16, 20, "m", "g", 7, 3, 2, 2.4)
        sheet(b, f, 11, 7.5, 10.5, "s", "g", 3, 2, 2.2, 2.6)
        sheet(b, f, 38.5, 7.5, 10.5, "y", "m", 3, 2, 2.2, 2.6)
        place_left(b, 2, f - 10.5, 4, 5, 2, 2.375)
        b.curve((5.5, 18.5), (23.5, -14), (42.2, 18.5), "y", 1.2, 2.4)
    return b.image()
