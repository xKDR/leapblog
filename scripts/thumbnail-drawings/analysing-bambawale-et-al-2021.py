"""Thumbnail for "Analysing Bambawale, et. al., 2021 ("Strategic patience and flexible policies: How India
can rise to the China challenge")" (2021-04-22).

Shows: a board of Go, the old Chinese game of surrounding ground. Five yellow stones are spread far apart,
and the seven black stones cannot answer them all at once. The square shows a whole board of nine lines by
nine. The wide picture is a close view of part of a larger board, so its lines run off the edges; the
stones are the same twelve, with the yellow ones spread wider.

Yellow: the spread stones, a plan to grow in several markets at once. The article: "diversify in such a way
that China has to push back in every market at great harm to itself".

Illustrative: the position is made up and is not from a real match, and the numbers of stones are not in
the article, which does not mention the game.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/analysing-bambawale-et-al-2021"
PAPER = "blush"
KIND = "object"
CREDIT = ""
ALT = "A board of the game of Go, with five yellow stones spread far apart and seven black stones placed near them."


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        b.box(5, 5, 54, 54, "m"); b.box(6, 6, 52, 52, "q")
        across = down = lambda i: 8 + i * 6
        for i in range(9):
            b.box(across(i) - .15, 7.85, .3, 48.3); b.box(7.85, down(i) - .15, 48.3, .3)
        r0 = 2.75
        yellow = ((2, 2), (6, 2), (2, 6), (6, 6), (4, 4))
        black = ((2, 1), (3, 2), (2, 3), (6, 3), (5, 6), (4, 5), (7, 7))
    else:
        b.box(0, 0, 64, 36, "q")
        across, down = (lambda i: 32 + (i - 6) * 4.75), (lambda i: 18 + (i - 4) * 4.75)
        for i in range(13):
            b.box(across(i) - .15, 0, .3, 36)
        for i in range(1, 8):
            b.box(0, down(i) - .15, 64, .3)
        r0 = 2.2
        yellow = ((2, 2), (10, 2), (2, 6), (10, 6), (6, 4))
        black = ((2, 1), (3, 2), (2, 3), (10, 3), (9, 6), (6, 5), (11, 7))
    for c, r in black:
        b.dot(across(c), down(r), r0, "m")
    for c, r in yellow:
        b.dot(across(c), down(r), r0, "y")
    return b.image()
