"""Cholesterol in the Indian GST.

Shows: one artery, cut lengthwise. Five streams of tax credit come in from the left and
only the middle one gets through the narrow place.
Yellow: the cholesterol, which is the rules that block the credit.
Finding: "When credit is denied, the tax on inputs becomes a cost. This creates a
cascading tax through the supply chain." (index.qmd). The artery is the image in the
article's own title.
Illustrative: one stream in five, and how narrow the opening is. The article gives no
such share.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/01/cholesterol-in-indian-gst"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("An artery cut lengthwise and nearly closed by two yellow deposits, "
       "with five streams of black squares coming in and only one getting through.")

# top, bot   the inside faces of the artery;  t  thickness of its walls
# ends       where the deposits begin and end;  far, pinch, spread  the shape of the opening
# rim        the deposit left at its ends, where the opening is widest
# lane       distance between streams;  step, r  spacing and half-side of the squares
# bend, clear  how the streams close up as the opening narrows, and how far they keep from it
# stop       the last place a blocked stream reaches
VIEW = {
    "square": dict(top=270, bot=1330, t=100, ends=(330, 1270), far=530, pinch=420, spread=235,
                   lane=190, bend=420, clear=80, step=100, r=27, stop=560),
    "wide": dict(top=130, bot=770, t=70, ends=(130, 1470), far=320, pinch=250, spread=270,
                 lane=118, bend=236, clear=64, step=80, r=22, stop=530),
}


def draw(shape):
    a = thumblib.drawing_tools().Clean(shape, PAPER)
    v = VIEW[shape]
    top, bot, t, r, step = v["top"], v["bot"], v["t"], v["r"], v["step"]
    mid = (top + bot) / 2

    def opening(x):
        """Half the height of the opening at x: wide, pinched once, wide again."""
        return v["far"] - v["pinch"] * math.exp(-((x - 800) / v["spread"]) ** 2)

    xs = list(range(v["ends"][0], v["ends"][1] + 1, 5))
    a.poly([(0, top), (a.w, top), (a.w, bot), (0, bot)], "q")
    for s, edge in ((-1, top), (1, bot)):
        a.poly([(xs[0], edge), *[(x, mid + s * opening(x)) for x in xs], (xs[-1], edge)], "y")
        a.poly([(0, edge), (a.w, edge), (a.w, edge + s * t), (0, edge + s * t)], "m")
    for lane in (-2, -1, 0, 1, 2):
        for x in range(step // 2, a.w, step):
            if lane and x > v["stop"]:
                continue
            y = mid + lane * v["lane"] * min(1, (opening(x) - v["clear"]) / v["bend"])
            a.poly([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)], "m")
    return a.image()
