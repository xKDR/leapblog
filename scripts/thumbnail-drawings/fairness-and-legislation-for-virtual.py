"""Fairness and legislation for virtual courts (28 September 2023).

Shows   A courthouse with six columns, one for each stage of a case in the article's Table 1. One half is
        turning into pixels, for the stages that can go online. The other half stays solid.
Yellow  The three stages that must stay physical, at least in part.
Finding "Three stages -- Summons, Submission of evidence, and Recording of statements and cross-examination --
        cannot be done entirely online." (Table 2)
Illustrative  The columns are not in the order of the stages: the three yellow ones are stages 2, 4 and 5. How
        far each of the other three has dissolved means nothing.
"""
import random
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/09/fairness-and-legislation-for-virtual"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A courthouse with six columns: three are solid yellow, and the other half of the building is breaking up into drifting pixels."

# rows    rows of the gable and how much wider each is than the one above
# tops    of the gable, the beam, the columns and the base     high  height of the columns
LAYOUT = {"square": ((7, 8), (7, 22, 28, 54), 24, ((58, 20), (60, 14), (56, 10), (60, 28), (60, 36), (60, 46), (52, 6), (60, 6)), 6),
          "wide": ((4, 16), (2, 11, 16, 29), 12, ((58, 9), (60, 5), (54, 5), (60, 13), (60, 19), (60, 25), (50, 2), (60, 1)), 6)}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (rows, more), (gable, beam, cols, base), high, drift, seed = LAYOUT[shape]
    rng = random.Random(seed)

    def cells(x0, y0, w, h):
        """A block of 2 x 2 pixels, with more of them missing toward the right."""
        for i in range(w // 2):
            for j in range(h // 2):
                x = x0 + 2 * i
                if rng.random() >= max(0, (x - 33) / 27) * .85:
                    b.box(x, y0 + 2 * j, 2, 2)
    for r in range(rows):
        w = 8 + more * r
        cells(30 - w // 2, gable + 2 * r, w, 2)
    cells(2, beam, 56, 4)
    for i in range(6):
        if i < 3:
            b.box(4 + i * 9, cols, 6, high, "y")
        else:
            cells(4 + i * 9, cols, 6, high)
    cells(2, base, 56, 4)
    for x, y in drift:
        b.box(x, y, 2, 2)
    return b.image()
