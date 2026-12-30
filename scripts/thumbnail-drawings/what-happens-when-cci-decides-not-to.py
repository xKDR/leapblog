"""What happens when the CCI decides not to investigate? (2026-08-16): a drawn idea.

Shows   Twelve complaints in one winding line that leads to one office, the Competition Commission.
Yellow  Five of the twelve: complaints outside competition law or without evidence, which go through
        the same line as the rest.
Finding "approximately 42% of the orders in the Dataset arise from 'peripheral matters', that is,
        complaints falling outside the scope of competition law or unsupported by evidence. These
        matters are processed through the same institutional procedures as substantive complaints".
        The dataset is a random sample of 111 orders. 42 per cent is drawn as five in twelve (41.7).

Illustrative: the order of the files in the line, and the office, which is not a drawing of the
Commission's real building.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2026/08/what-happens-when-cci-decides-not-to"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "Twelve files wait in one winding line that leads to an office building; five of the twelve are yellow."

YELLOW = {1, 4, 6, 9, 11}                      # places in the line


def queue(box, xs, ys):
    """The twelve files, in the order of the line, which turns back at the end of each row."""
    n = 0
    for r, y in enumerate(ys):
        for x in (xs if r % 2 == 0 else xs[::-1]):
            hot = n in YELLOW
            box(x - 4.5, y - 5.5, 9, 11, "g"); box(x - 3.5, y - 4.5, 7, 9, "y" if hot else "m")
            for j in (-2.5, -.5, 1.5):
                box(x - 1.5, y + j, 3 if j < 1 else 2, 1, "m" if hot else "g")
            n += 1


def line(box, runs):
    for x0, y0, x1, y1 in runs:
        box(x0 - 1, y0 - 1, x1 - x0 + 2, y1 - y0 + 2, "s")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        line(b.box, ((0, 8, 60, 8), (60, 8, 60, 22), (3, 22, 60, 22), (3, 22, 3, 36), (3, 36, 60, 36),
                     (60, 36, 60, 56), (32, 56, 60, 56)))
        queue(b.box, (10, 24, 38, 52), (8, 22, 36))
        b.box(20, 44, 24, 20, "g"); b.box(21, 45, 22, 17); b.box(18, 61, 28, 1)
        for r in range(3):
            for c in range(5):
                b.box(23 + c * 4, 47 + r * 4, 2, 2, "g")
        b.box(31, 58, 2, 3, "g")
        return b.image()
    # wide: the same line on the left, the office at its end on the right, with taller floors
    box = lambda x, y, w, h, k="m": b.box(x * .8, y * .8, w * .8, h * .8, k)      # cells of 20 units: 80 x 45
    line(box, ((0, 8, 49, 8), (49, 8, 49, 22), (3, 22, 49, 22), (3, 22, 3, 36), (3, 36, 58, 36)))
    queue(box, (9, 20, 31, 42), (8, 22, 36))
    box(53, 3, 24, 39, "g"); box(54, 4, 22, 36); box(52, 40, 26, 1)
    for r in range(3):
        for c in range(5):
            box(56 + c * 4, 6 + r * 9, 2, 6, "g")
    box(64, 35, 2, 5, "g")
    return b.image()
