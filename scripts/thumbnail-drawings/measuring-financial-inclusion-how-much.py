"""Thumbnail for "Measuring financial inclusion: How much do households participate in the formal financial system?" (2022-07-03).

Shows: the real cover of a Post Office Savings Bank deposit book of 1869, with ten index tabs drawn on
its edge, one for each of the ten financial products the article counts.

Yellow: three tabs of the ten, what the middle household holds in most years. The article: "For most of
the years, 50 percent of the households hold 3 or fewer instruments." By 2021 the median household had
"dropped from holding 3 instruments to 2", so three is right for most of the period and not for its end.

The real picture: the front cover of a Post Office Savings Bank deposit book, UK General Post Office,
1869, from the British Postal Museum & Archive, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Front_cover_of_Post_Office_Savings_Bank_deposit_book.jpg

Illustrative: the book is British and not Indian (the branch on it is Loughton). Post office savings is
one of the article's ten products. The tabs and the page behind the cover are drawn. A few specks on
the scan are cleaned off; the words are as printed.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/07/measuring-financial-inclusion-how-much"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Front cover of a Post Office Savings Bank deposit book, United Kingdom. General Post Office, 1869, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "The cover of an old Post Office Savings Bank book with ten index tabs on its edge, three of them yellow."

WORK = tl.CACHE / "measuring-financial-inclusion-how-much"

# the cover: left, top and width; how far the tabs reach past it
LAYOUT = {"square": (6.5, 5, 40, 10),
          "wide": (11.4, 1.7, 23.4, 17.4)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S, p = tl.U * tl.SS, b.p
    x, y, w, reach = LAYOUT[shape]
    f = w / 40                                       # all sizes on the cover are those of the square, times f
    im = tl.commons("File:Front cover of Post Office Savings Bank deposit book.jpg", WORK, 960)
    if im.width != 960:
        im = im.resize((960, 1338), Image.LANCZOS)
    im = im.crop((24, 62, 940, 1300))
    h = w * im.height / im.width
    im = im.resize((round(w * S), round(h * S)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2 * f)
    at = lambda v: round(v * f * S)
    g[:, :at(2.9)] = 1                               # specks
    g[at(17.6):at(18.6), at(28.2):at(30)] = 1
    g[at(5):at(6.6), at(10.3):at(11.8)] = 1
    ink = np.clip((.56 - g) / .18, 0, 1)[..., None]
    page = np.array(p["q"]) * (1 - ink) + np.array(p["m"]) * ink
    n, gap = 10, 1.1 * f
    t = (h - 3 * f - (n - 1) * gap) / n
    b.box(x + 1.6 * f, y + 1.6 * f, w, h, "s")
    for i in range(n):
        b.box(x + w - 1, y + 1.5 * f + i * (t + gap), reach + 1, t, "y" if i < 3 else "m")
    b.im.paste(Image.fromarray(page.astype(np.uint8)), (round(x * S), round(y * S)))
    b.d = ImageDraw.Draw(b.im)
    return b.image()
