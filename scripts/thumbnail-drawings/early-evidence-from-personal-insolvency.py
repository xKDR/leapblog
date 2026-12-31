"""Early evidence from the personal insolvency framework in India (2024-10-20)

Shows: one failed firm, drawn as a factory, and joined to it twelve homes, one for each of the
twelve people who personally guaranteed its debts. It is a real case from the article, Vishwa
Infrastructures.
Yellow: the five guarantors who kept to their repayment plans. The other seven did not.
Finding: guarantees recovered very little, an average of 2.2% in 26 approved plans, and many
guarantors failed to meet even those plans. "As of June 2024, of the 12 PGs associated with Vishwa
Infrastructures, only 5 have fulfilled their obligations under the repayment plan. The remaining PGs
have either been declared bankrupt or are in the process of filing for bankruptcy."

Illustrative: this is one firm of the four the article studies. A home stands for a person; the
article does not say that homes were at stake. The factory stands for the firm; it is not a picture
of a real building.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/10/early-evidence-from-personal-insolvency"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "A black factory joined by lines to twelve small houses, five of them yellow and seven black."


def house(b, x, y, k, hole, s=1.0):
    """A home, 8 x 8.4 cells at s = 1: a stepped roof, walls and a door."""
    for i in range(4):
        b.box(x + (3 - i) * s, y + i * s, (2 + 2 * i) * s, 1.02 * s, k)
    b.box(x + s, y + 4 * s, 6 * s, 4.4 * s, k)
    b.box(x + 3.1 * s, y + 5.6 * s, 1.8 * s, 2.8 * s, hole)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        b.box(11, 20, 42, 11, "m")                            # the factory
        for i in range(3):                                    # its saw-tooth roof
            x = 23 + i * 10
            b.poly([(x, 20), (x, 13), (x + 10, 20)], "m")
        b.box(14, 5, 4.5, 16, "m")
        for i in range(5):
            b.box(14.5 + i * 7.4, 23.5, 5, 3.6, "g")
        b.box(31.4, 31, 1.2, 4.6, "m")                        # what joins the firm to its guarantors
        b.box(8, 34.4, 48, 1.2, "m")
        for c in range(6):
            b.box(4 + c * 9.6 + 3.4, 35, 1.2, 3.2, "m")
        homes = [(4 + c * 9.6, 39 + r * 11.6) for r in range(2) for c in range(6)]
        s = 1.0
    else:
        s = 0.9
        homes = [(28.8 + c * 8.4, 3.6 + r * 10.62) for r in range(3) for c in range(4)]
        foot = homes[-1][1] + 8.4 * s
        b.box(3, 20, 20, foot - 20, "m")
        for i in range(3):
            x = 8.6 + i * 4.8
            b.poly([(x, 20.05), (x, 14.6), (x + 4.8, 20.05)], "m")
        b.box(4.2, 3.6, 3, 17, "m")
        for i in range(4):
            b.box(4.9 + i * 4.4, 23.4, 3, 3, "g")
        mid = [homes[i][1] + 5.6 * s for i in (0, 4, 8)]
        b.box(23, mid[1] + 10.62 - 0.6, 3, 1.2, "m")
        b.box(24.8, mid[0] - 0.6, 1.2, mid[2] - mid[0] + 1.2, "m")
        for y in mid:
            b.box(25, y - 0.6, 3, 1.2, "m")
    for i, (x, y) in enumerate(homes):
        house(b, x, y, "y" if i < 5 else "m", "m" if i < 5 else "g", s)
    return b.image()
