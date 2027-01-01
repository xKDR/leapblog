"""Thumbnail for "If school fee regulation had to be done, how can it be done better?" (2020-09-07).

Shows: four raised hands in front of a blackboard, on which stacks of coins grow taller.

Yellow: one hand in four, for the quarter of parents whose objection is needed in Maharashtra. The
article: "In Maharashtra, parents can challenge the decision of the school-level committee only if 25%
(or more) of the parents affected by the hike come together to register a dispute." In many other
states one parent can hold up a rise.

Illustrative: the coin stacks (2, 4, 6 and 8 coins) stand for a fee that rises and are not figures
from the article. The hands stand for parents, not for pupils.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/09/if-school-fee-regulation-had-to-be-done"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "Four raised hands, one of them yellow, in front of a blackboard with stacks of coins that grow taller."


def capsule(b, p, q, w, k):
    """A straight bar with round ends."""
    d = math.dist(p, q)
    nx, ny = -(q[1] - p[1]) / d * w / 2, (q[0] - p[0]) / d * w / 2
    b.poly([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)], k)
    b.dot(*p, w / 2, k)
    b.dot(*q, w / 2, k)


def hand(b, cx, top, foot, k, s=1, out=0.0):
    """A raised open hand, palm to us, s times its size, its arm going down to foot. out is the margin round it."""
    w = 2.15 * s + 2 * out
    palm = top + 9.6 * s
    for dx, up in ((-3.6, 2.2), (-1.2, .5), (1.2, 0), (3.6, 1.4)):
        capsule(b, (cx + dx * s, top + up * s + 1.1 * s), (cx + dx * s, palm + 2 * s), w, k)
    capsule(b, (cx - 6.5 * s, palm - .2 * s), (cx - 3.0 * s, palm + 4.9 * s), w, k)                # thumb
    a, c = 4.67 * s + out, 2.9 * s + out
    b.poly([(cx - a, palm), (cx + a, palm), (cx + a, palm + 4.2 * s), (cx + c, palm + 8 * s), (cx - c, palm + 8 * s), (cx - a, palm + 4.2 * s)], k)
    b.box(cx - c, palm + 7.8 * s, 2 * c, foot - palm - 7.8 * s, k)


# the board and its edge; coins: first stack, step, foot, width, thickness, pitch; hands: first, step, top, foot, size, margin; the line
LAYOUT = {"square": ((5, 5, 54, 31), 1.4, (11.5, 11.3, 27.4, 7.1, 1.5, 2.1), (13.4, 13.2, 31, 58, 1, .55), (5, 58, 54, 1.2)),
          "wide": ((4, 2.5, 56, 19.5), 1.2, (8.4, 13.2, 15.8, 7.6, 1, 1.42), (12.7, 13.2, 18.3, 32.4, .72, .45), (4, 32.4, 56, 1.1))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    (x, y, w, h), t, (cx, cstep, base, cw, thick, pitch), (hx, hstep, top, foot, s, out), line = LAYOUT[shape]
    b.box(x, y, w, h, "s")
    b.box(x + t, y + t, w - 2 * t, h - 2 * t, "m")
    for i, n in enumerate((2, 4, 6, 8)):
        for j in range(n):
            b.box(cx + i * cstep, base - thick - j * pitch, cw, thick, "g")
    for i in range(4):
        hand(b, hx + i * hstep, top, foot, "g", s, out)
        hand(b, hx + i * hstep, top, foot, "y" if i == 2 else "m", s)
    b.box(*line)
    return b.image()
