"""Prepaid payment instruments: wallet payments stall after two sets of rules, and UPI passes them.

Shows     Payments a month, in number, from April 2016 to December 2018, as the article's first figure gives them, and
          a wallet to say whose line is yellow. The black line is UPI. The two dotted lines are the draft rules of
          20 March 2017 and the final rules of 11 October 2017.
Yellow    Payments made with prepaid wallets.
Finding   "The proposals in both the draft and final Master Directions had an immediate and severe impact on the PPI
          market. Figure 1 shows the impact on the PPI transaction volumes, and the turning point when UPI overtook
          PPIs."
Data      Read off figure 1 of the article by eye, so approximate. The figure prints only the first and last values
          (69.3 and 441.8 million for wallets, 0 and 620.2 million for UPI). The scale starts at nought.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/05/prepaid-payment-instruments-how-has"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A line chart beside a black wallet: a yellow line for prepaid wallet payments rises and then stalls after two "
       "dotted markers for new rules, and a black line for UPI climbs past it.")
# millions of payments a month, April 2016 to December 2018
PPI = [69, 71, 77, 78, 96, 97, 127, 169, 261, 296, 280, 342, 352, 278, 256, 270, 261, 240, 245, 236, 320, 361, 345, 294, 326,
       350, 333, 353, 373, 358, 420, 394, 442]
UPI = [0] * 8 + [2, 4, 4, 6, 7, 9, 10, 12, 17, 31, 77, 105, 146, 152, 171, 178, 190, 189, 246, 274, 312, 405, 482, 525, 620]
RULES = (11.6, 18.3)                            # 20 March and 11 October 2017, in months from April 2016


def wallet(b, x, y, w, h):
    """A closed wallet: rounded pixel corners, a flap line and a clasp."""
    b.box(x + 1, y, w - 2, h); b.box(x, y + 1, w, h - 2)
    b.box(x + 1, y + h * .22, w - 1, max(.6, h * .06), "g")
    ch = h * .32
    b.box(x + w * .66, y + h * .45, w * .34 + .01, ch, "g")
    b.box(x + w * .72, y + h * .45 + ch * .28, ch * .44, ch * .44)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        x0, x1, base, top, left, right, first, n = 7, 58, 55, 9, 4, 61, 7.5, 24
    else:
        x0, x1, base, top, left, right, first, n = 6, 60, 32.5, 3.5, 3, 62, 2.5, 15
    at = lambda i, v: (x0 + (x1 - x0) * i / 32, base - 1.2 - (base - top) * v / 620)
    for m in RULES:
        x = at(m, 0)[0]
        for i in range(n):
            b.box(x - .5, first + i * 2, 1, 1, "s")
    b.line([at(i, v) for i, v in enumerate(UPI)], 1.5, "m")
    b.line([at(i, v) for i, v in enumerate(PPI)], 2.6, "g")
    b.line([at(i, v) for i, v in enumerate(PPI)], 2.0, "y")
    b.box(left, base, right - left, 1.3); b.box(left, first - .5, 1.3, base - first + 1.5)
    wallet(b, *((8.6, 15, 14, 11.5) if shape == "square" else (7, 4, 12.2, 10)))
    return b.image()
