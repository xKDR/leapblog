"""Thumbnail for "Identifying roadblocks in highway contracting: Lessons from NHAI litigation" (2022-07-13).

Shows: a road with four lanes, one for each stage of a contract: design, award, management and closure,
from left to right in the square and from top to bottom in the wide picture, where the road is turned on
its side. The barriers on a lane are the court cases that arose at that stage.

Yellow: the barriers. The article's Table 2 counts 420 cases after the award, 11 before it and 1 after
completion, and "there was none in the first phase". Each full barrier is 42 cases, so the third lane
has ten; the small one on the second lane is a quarter of a barrier, for 11 cases; the single pixel on
the fourth is 1 case. "Table 2 shows that over 65% of the cases are concentrated in the post-award or
the contract management phase."

Left out: the 203 of the 635 cases with no clear stage. The sizes of the two small marks are rounded.
The arrows only show which way the road runs.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/07/identifying-roadblocks-in-highway"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "A road with four lanes, the third blocked by ten yellow barriers and the others almost clear."


class Road:
    """The road, drawn as if it ran up the page: u runs across the lanes and v down the road. In the wide
    picture it is turned on its side, so that up becomes right and the left lane is the top one."""

    def __init__(self, b, turned):
        self.b, self.turned = b, turned

    def poly(self, pts, k):
        self.b.poly([(64 - v, u) for u, v in pts] if self.turned else pts, k)

    def box(self, u, v, w, h, k):
        self.b.box(*((64 - v - h, u, h, w) if self.turned else (u, v, w, h)), k)


# across the road: first edge, width of a lane; along it: top, length; lane marks: first, step, length, width;
# arrow: top and scale; full barrier: across and along; the single case: side
LAYOUT = {"square": (5, 13.5, 5, 54, 1.8, 7.7, 4.2, .8, 10, 1, 10, 3.8, .8),
          "wide": (2.6, 7.7, 3, 58, 2, 8.3, 4.2, .6, 5.2, .72, 5.7, 4, .64)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    r = Road(b, shape == "wide")
    x0, lane, top, h, m0, pitch, mark, thick, drop, k, bw, bh, one = LAYOUT[shape]
    r.box(x0, top, lane * 4, h, "m")
    for i in range(1, 4):                            # lane marks
        for y in range(7):
            r.box(x0 + lane * i - thick / 2, top + m0 + y * pitch, thick, mark, "g")
    for i in range(4):                               # the way each lane runs
        if i != 2:
            cx, y = x0 + lane * (i + .5), top + drop
            r.box(cx - .6 * k, y, 1.2 * k, 8 * k, "s")
            for j in range(4):
                r.box(cx - (.6 + j) * k, y + (j - 1.2) * k, (1.2 + 2 * j) * k, k, "s")

    def barrier(cx, y, w, hh):
        r.box(cx - w / 2, y, w, hh, "y")
        q = w / 10
        for j in (-1, 1):                            # two slanted black stripes, the same about the middle
            x = cx + j * 1.9 * q
            r.poly([(x - .2 * q, y), (x + 1.8 * q, y), (x + .2 * q, y + hh), (x - 1.8 * q, y + hh)], "m")
    step = (h - 3.2) / 10
    for n in range(10):
        barrier(x0 + lane * 2.5, top + 1.6 + n * step + (step - bh) / 2, bw, bh)
    low = top + h - 1.6 - (step - bh) / 2            # where the nearest barrier ends
    barrier(x0 + lane * 1.5, low - bh * .5, bw * .5, bh * .5)
    r.box(x0 + lane * 3.5 - one / 2, low - one, one, one, "y")
    return b.image()
