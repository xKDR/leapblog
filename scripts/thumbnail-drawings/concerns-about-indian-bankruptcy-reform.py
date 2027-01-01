"""Thumbnail for "Concerns about the Indian bankruptcy reform" (2018-03-25).

Shows: two bars, drawn to scale from the base, with a clock and a dotted line between them. The first
bid has a tick. The second is a little higher and comes after the line.

Yellow: the late bid. The article: "On February 27, the Committee of Creditors chose one bid (Dalmia)
at Rs.6,700 crore." Then: "A month later, Ultratech announced a deal with Binani's holding company to
purchase the firm for Rs 7,300 crore". The bars are 67 to 73.

Illustrative: the hour on the clock and the width of the bars mean nothing.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/03/concerns-about-indian-bankruptcy-reform"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A chosen bid with a tick, a clock marking the close, and a slightly higher yellow bid that came after it."

# the base: left, top, width; cells for each Rs.100 crore; bar width and the two left edges;
# the clock: height of its middle and size; the top of the dotted line
LAYOUT = {"square": ((5, 56, 54), 41 / 73, 15, (9, 40), 10.5, 1, 18),
          "wide": ((4, 32.6, 56), 29.4 / 73, 16, (8, 40), 8.2, .92, 15.5)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    (left, base, width), k, w, (x1, x2), cy, c, line = LAYOUT[shape]
    b.box(left, base, width, 1.6)
    h = 67 * k                                                    # the bid that was chosen
    b.box(x1, base - h, w, h, "m")
    mx = x1 + w / 2 - 7.5
    b.line([(mx + 3.6, base - h + 8.4 * c), (mx + 6.4, base - h + 11.4 * c), (mx + 11.6, base - h + 5.2 * c)], 1.9, "g")
    b.path([(31.5, line), (31.5, base - 1)], "m", 1, 2)           # the close of the bidding
    b.dot(32, cy, 6.5 * c); b.dot(32, cy, 5.2 * c, "g")
    b.line([(32, cy - 3.6 * c), (32, cy), (32 + 2.8 * c, cy)], 1.1 * c)
    h = 73 * k                                                    # the bid that came late
    b.box(x2, base - h, w, h, "y")
    return b.image()
