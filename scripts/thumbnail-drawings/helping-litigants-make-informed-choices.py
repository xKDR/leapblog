"""Helping litigants make informed choices in resolving debt disputes (15 June 2023).

Shows   A signpost with three arms, one for each court where a debt dispute can go. Each arm has room for four
        squares, and each square is a hearing.
Yellow  The hearings to expect in the first year: 4.0 at the company law tribunal (NCLT), 2.7 at the debt
        recovery tribunal (DRT) and 0.4 at the Bombay High Court, from the top. The last square is filled in part.
Finding "The NCLT has the highest expected number of hearings within the first year of filing at 4 hearings, while
        the Bombay HC has the least" (Table 4).
Illustrative  The way each arm points.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/06/helping-litigants-make-informed-choices"
PAPER = "sage"
KIND = "object"
CREDIT = ""
ALT = "A signpost with three arms, each a row of four squares; four squares are yellow on the top arm, nearly three on the middle one and less than half of one on the lowest."

# post   its cap, its foot and the width of the foot     arm  height, length, left edge when it points right and left
# tops   of the arms                                     box  size, gap from one to the next, distance in from the edge
LAYOUT = {"square": ((2.5, 58, 28, 3), (12, 40, 12, 12), (7, 22.5, 38), (7, 9.166, 2.75, 2.5)),
          "wide": ((1.25, 32.75, 24, 2), (8, 36, 18.5, 9.5), (3.75, 13.25, 22.75), (5.5, 8.5, 2.5, 1.25))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (cap, foot, wide, thick), (h, L, right_x, left_x), tops, (s, pitch, inx, iny) = LAYOUT[shape]
    b.box(30, cap + 1, 4, foot - cap - 1, "m")
    b.box(28.5, cap, 7, 1.5, "m")
    b.box(32 - wide / 2, foot, wide, thick, "m")
    for y, right, n in zip(tops, (True, False, True), (4, 2.7, .4)):
        x = right_x if right else left_x
        b.box(x, y, L, h, "m")
        for i in range(h // 2):                            # the point, in steps
            b.box(x + L + i if right else x - 1 - i, y + i, 1, h - 2 * i, "m")
        for i in range(4):
            u = x + inx + i * pitch
            b.box(u, y + iny, s, s, "s")
            full = max(0, min(1, n - i)) * s
            if full:
                b.box(u, y + iny, full, s, "y")
    return b.image()
