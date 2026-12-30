"""Resilience Decoded by Sujata Kelkar Shetty: A review.

Shows: a black bowl that broke and was mended, seen from the side on a shelf. The
repair is left in plain sight.
Yellow: the mended seams, and one lost piece at the rim filled in solid. This is
resilience: the break is not hidden, and the bowl is whole again.
Finding: "She argues that the antidote to the rocky road to adolescence is resilience,
openness to making mistakes, the ability to experience failure, the capacity to cope
with setbacks" (index.qmd, second paragraph). The review gives no number and the
picture counts nothing.
Illustrative: the bowl is a borrowed image, from the craft of mending pottery with
gold. It is not in the book or the review. The run of the seams is made up.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2025/08/book-review-of-resilience-decoded-by"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "A black bowl that broke and was mended, its seams and one replaced piece at the rim in solid yellow."

# For each shape: the bowl's top row; its half-width row by row; the lost piece, row by row
# (left edge, width); the seams; the half-width and height of the foot; the shelf (x, width).
PARTS = {
    "square": (15, [27] * 6 + [26] * 4 + [25] * 3 + [24, 24, 23, 23, 22, 21, 20, 19, 18, 17, 15, 13, 11],
               [(36, 14), (36, 14), (37, 13), (37, 12), (38, 11), (38, 10), (39, 9), (39, 8), (40, 6), (40, 5), (41, 3), (41, 2)],
               [[(41, 26), (36, 31), (36, 34), (31, 39)],
                [(36, 31), (24, 31), (19, 26), (19, 21), (13, 15)],
                [(41, 26), (47, 32), (53, 32)]],
               12, 5, (8, 48)),
    "wide": (3, [25] * 5 + [24] * 3 + [23] * 3 + [22, 22, 21, 20, 19, 18, 17, 16, 14, 12, 10],
             [(36, 12), (36, 12), (37, 11), (37, 10), (38, 9), (38, 8), (39, 6), (39, 5), (40, 3), (40, 2)],
             [[(40, 12), (35, 17), (35, 19), (31, 23)],
              [(35, 17), (24, 17), (20, 13), (20, 9), (14, 3)],
              [(40, 12), (45, 17), (51, 17)]],
             11, 4, (4, 56)),
}


def draw(shape):
    a = thumblib.drawing_tools().Pixel(shape, PAPER)
    top, half, piece, seams, foot, tall, shelf = PARTS[shape]
    base = top + len(half)
    for j, h in enumerate(half):
        a.box(32 - h, top + j, 2 * h, 1)
    a.box(32 - foot + 2, base, 2 * foot - 4, 1, "s")
    a.box(32 - foot, base + 1, 2 * foot, tall)
    for j, (x, w) in enumerate(piece):
        a.box(x, top + j, w, 1, "y")
    for s in seams:
        a.path(s, "y", 2)
    for j, h in enumerate(half):                                # no seam runs past the edge of the bowl
        a.box(0, top + j, 32 - h, 1, "g")
        a.box(32 + h, top + j, 32 - h, 1, "g")
    a.box(shelf[0], base + 1 + tall + 2, shelf[1], 1, "s")
    return a.image()
