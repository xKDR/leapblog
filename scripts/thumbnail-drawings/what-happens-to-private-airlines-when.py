"""What happens to private airlines when Air India is privatised? (30 June 2017).

Shows   A row of airliner tail fins on the tarmac. One great black fin crowds four small ones, and it is
        breaking up into pixels from its trailing edge.
Yellow  The four small fins: the healthy airlines, which gain when the subsidised one goes.
Finding A firm kept alive on subsidy sells below cost and harms the sound firms around it: "By this logic,
        the exit of a zombie firm is good news for each firm left standing in the industry."
Illustrative: four small fins stand for the private airlines and are not a count from the article, and
the sizes are not to scale. The fins are plain and carry no airline's mark. All is drawn here, and no
picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/06/what-happens-to-private-airlines-when"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "Four small yellow airliner tail fins in front of one huge black tail fin that is breaking up into squares."


def bend(p, q, r, n=40):
    return [tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p, q, r)) for u in np.linspace(0, 1, n)]


# the tail of an airliner: a fin ten units high standing on y = 0, the end of the body, and the tailplane
FIN = (bend((-4.6, .3), (-.5, -.35), (1.1, -2.6)) + bend((1.1, -2.6), (3.2, -6.3), (5.1, -9.4))
       + bend((5.1, -9.4), (5.5, -10), (6.3, -10), 14) + bend((9.0, -10), (9.8, -10), (9.65, -9.2), 14)
       + [(8.3, -1.1), (8.9, .3)])
BODY = [(-30, 0), (8.5, 0)] + bend((8.5, 0), (12.2, .1), (12.4, .7)) + bend((12.4, .7), (11.6, 1.5), (8, 2.3)) \
       + bend((8, 2.3), (1, 4.1), (-8, 4.1)) + [(-30, 4.1)]
WING = [(3.6, 1.5), (8.4, .75), (10.4, .75), (8.2, 1.75), (4.2, 1.95)]

# big: x, y and scale. small: y, scale and the x of each. ground: y of the tarmac. cell: size of a loose square
LAYOUT = {"square": dict(big=(20.9, 40, 3.1), small=(48.4, .98, (8.3, 21.4, 34.5, 47.6)), ground=53.4, cell=1.5),
          "wide": dict(big=(27, 22.6, 1.95), small=(27.2, .86, (8, 21.3, 36.4, 49.3)), ground=31.8, cell=1.05)}
LEFT, RIGHT = 4, 60


def tail(b, x, y, k, c, edge):
    at = lambda pts: [(x + k * u, y + k * v) for u, v in pts]
    for part in (FIN, BODY):                                              # a clear gap round it
        b.line(at(part) + at(part[:1]), 2 * edge, "g")
    for part in (FIN, BODY):
        b.poly(at(part), c)
    if c == "y":
        b.poly(at(WING), "g")


def break_up(b, x, y, k, cell, seed):
    """Squares leave the trailing edge of the big fin: near it each cell is full or empty by chance, fuller inside."""
    rng = np.random.default_rng(seed)
    top = y - 10 * k
    for j in range(int(7.9 * k / cell)):
        edge = round((9.72 - j * cell / k * .158) * k / cell)             # the trailing edge in this row, in cells
        for i in range(-4, 4):
            full = rng.random() < (.84, .76, .62, .5, .4, .28, .17, .08)[i + 4]
            b.box(x + (edge + i) * cell, top + j * cell, cell + .02, cell + .02, "m" if full else "g")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    x, y, k = at["big"]
    tail(b, x, y, k, "m", 0.1)
    break_up(b, x, y, k, at["cell"], 7)
    y, k, xs = at["small"]
    for u in xs[::-1]:                                                    # the left one is nearest to us
        tail(b, u, y, k, "y", .4)
    b.box(0, 0, LEFT, b.rows, "g")                                        # the bodies are cut by one clean edge
    b.box(LEFT, at["ground"], RIGHT - LEFT, 1)
    return b.image()
