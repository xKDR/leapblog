"""Thumbnail for "The make vs. buy decision of the union government" (2022-09-18).

Shows: a ten-rupee note of the Government of India, dated 1910, cut in two. A factory goes with the large
piece, for what the government does itself, and a shopping trolley with the small one, for what it buys.

Yellow: the sixth of the note that goes on buying. The article: "About 17% of the expenses of the union
government work through buy, the remainder work through make."

The real picture: a ten-rupee note of the Government of India, printed date 30 September 1910. National
Numismatic Collection, National Museum of American History, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:IND-A10a-Government_of_India-10_Rupees_(1910).jpg
The Commons page gives 1917 as its date; the credit follows the date printed on the note.

Illustrative: the cut is at one sixth, 16.7 per cent, for the article's 17 to 18 per cent. Most of the make
side is salaries, pensions and grants, so the factory is only a sign for it. Changed: the red overprint is
dropped and the colours are ours.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/09/the-make-vs-buy-decision-of-union"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Ten-rupee note of the Government of India, dated 1910. National Numismatic Collection, National Museum of "
          "American History, public domain, via Wikimedia Commons, changed.")
ALT = "An old ten-rupee note cut in two, with a factory by the large piece and a shopping trolley by the small yellow one."

WORK = tl.CACHE / "the-make-vs-buy-decision-of-union"
S = tl.U * tl.SS


def factory(b, x, y, u):
    """A works with a saw-tooth roof, 14 units wide and 13 high, its foot on y."""
    B = lambda p, q, w, h, c: b.box(x + p * u, y - 13 * u + q * u, w * u, h * u, c)
    B(0, 7, 14, 6, "m"); B(.6, 0, 2.6, 8, "m")
    for i in range(3):
        for s in range(4):
            B(4 + i * 3.4 + s * .8, 7 - s - 1, 3.2 - s * .8, 1, "m")
    for i in range(4):
        B(1.5 + i * 3.1, 9, 1.7, 1.7, "g")


def cart(b, x, y, u):
    """A shopping trolley, about 14 units wide and 13 high, its wheels on y."""
    P = lambda p, q: (x + p * u, y - 13 * u + q * u)
    b.line([P(.4, .8), P(2.8, .8), P(5, 9), P(12.6, 9)], 1.2 * u, "m")
    b.poly([P(3.1, 2.4), P(13.8, 2.4), P(12.5, 7.2), P(4.4, 7.2)], "m")
    for px in (5.9, 11.5):
        b.dot(*P(px, 11.5), 1.35 * u, "m")


def note(b, x0, y0, width, gap):
    """The note, `width` cells wide before it is cut, in two pieces; returns where the cut is and how high the note is."""
    p = b.p
    im = tl.commons("File:IND-A10a-Government of India-10 Rupees (1910).jpg", WORK, 1920).crop((70, 62, 1832, 1128))
    w = round(width * S)
    h = round(w * im.height / im.width)
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    g = np.clip((tl.soft(a[..., 0], 1.2) - .25) / .5, 0, 1)            # the red channel drops the red overprint
    cut = round(w * 5 / 6)
    paper = tl.ramp(g, ((0, p["m"]), (.55, p["s"]), (1, p["q"])))
    gold = tl.ramp(g, ((0, p["m"]), (.6, p["y"]), (1, p["y"])))
    b.im.paste(Image.fromarray(paper[:, :cut]), (round(x0 * S), round(y0 * S)))
    b.im.paste(Image.fromarray(gold[:, cut:]), (round((x0 + gap) * S) + cut, round(y0 * S)))
    return cut / S, h / S


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":                                              # the signs stand over the two pieces
        x0, width, gap = 3, 56, 2
        cut, _ = note(b, x0, 25, width, gap)
        factory(b, x0 + cut / 2 - 7.7, 22, 1.1)
        cart(b, (x0 + cut + gap + x0 + gap + width) / 2 - 5.3, 22, .74)
    else:                                                              # the signs stand at the two ends, by their pieces
        x0, width, gap = 14.4, 36, 1.5
        y0 = 18 - width * 1066 / 1762 / 2
        _, h = note(b, x0, y0, width, gap)
        factory(b, 2.6, y0 + h, .7)
        cart(b, 53.7, y0 + h, .55)
    return b.image()
