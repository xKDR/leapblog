"""On the usefulness of Parliamentary law in achieving fiscal responsibility (26 October 2023).

Shows   The round Parliament House in New Delhi, with its ring of columns, drawn from the front. A stack of coins rises
        from it, straight through a dotted limit line.
Yellow  The money that goes past the limit.
Finding "Because the budget is enacted through a money bill, it can readily contain clauses that amend the FRBM Act."
Illustrative  The article gives no figure: the seven coins and the height of the limit are not data. The building is
        simplified, drawn from general knowledge of the old Parliament House, with far fewer columns than the real one.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/10/on-usefulness-of-parliamentary-law-in"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "The round, columned Parliament House in New Delhi with a tall stack of yellow coins rising from it through a dotted limit line."
# coins: top of the stack's foot, pitch, height, cut corner    limit line: its height
# building, from the top: x, y, width, height, then the ring of columns: y and height
LAYOUT = {"square": ((34, 4, 3.6, .5), 17, ((20, 34, 24, 2), (14, 36, 36, 2.5), (5, 38.5, 54, 3), (5, 53, 54, 2), (3, 55.5, 58, 4)), (41.5, 11.5)),
          "wide": ((19, 2.5, 2.2, .4), 8.4, ((20, 19, 24, 1.3), (14, 20.3, 36, 1.5), (5, 21.8, 54, 2), (5, 30.3, 54, 1.4), (3, 32.1, 58, 2.2)), (23.8, 6.5))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (foot, pitch, h, cut), limit, blocks, (cy, ch) = LAYOUT[shape]
    for j in range(7):
        y = foot - pitch * (j + 1)
        b.box(20 + cut, y, 24 - 2 * cut, h, "y")
        b.box(20, y + cut, 24, h - 2 * cut, "y")
        b.box(22, y + h / 2 - .25, 20, .5, "m")
    for x in range(3, 61, 2):
        if not 18 <= x <= 44:
            b.box(x, limit, 1, 1)
    for block in blocks:
        b.box(*block)
    b.box(7, cy, 50, ch, "s")
    for i in range(13):
        b.box(7 + i * 4, cy, 2, ch)
    return b.image()
