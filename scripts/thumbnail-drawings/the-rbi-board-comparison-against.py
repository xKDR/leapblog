"""Thumbnail for "The RBI board: Comparison against international benchmarks" (2017-01-24).

Shows: a real old account book, open and written full, and under it one small slip with two lines on it.

Yellow: the slip, which is all that the Reserve Bank of India says about a meeting of its board. The
article: its press release "only records attendance, and provides a two line summary", and is 142 words
long, while the minutes of the Bank of England's court are around 2,100 words and go back to 1694.

The squares under the book and beside the slip count those words, 142 to a square: 15 for the Bank of
England (2,100 is 14.8 times 142) and one for the Reserve Bank.

The real picture: "Account Book Ledger", pages of 1835 and 1836 in the account book of John Carlin, an
American portrait painter, The Metropolitan Museum of Art, CC0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Account_Book_Ledger_MET_DP214203.jpg

Illustrative: the book holds a painter's accounts, not the minutes of a bank, and stands for a full
record. The slip is invented.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/the-rbi-board-comparison-against"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Account book of John Carlin, portrait painter, 1835 to 1856, The Metropolitan Museum of Art, CC0, via Wikimedia Commons, changed.")
ALT = ("An old book, open and written full, with a row of fifteen black squares under it. Below is a small yellow slip "
       "with only two lines on it, and one yellow square.")

WORK = tl.CACHE / "the-rbi-board-comparison-against"
S = tl.U * tl.SS
EDGE = [(88, 146), (640, 138), (1206, 146), (1208, 806), (1196, 812), (656, 808), (640, 816), (96, 812), (84, 800), (82, 160)]
LEATHER = [(632, 138), (662, 138), (660, 806), (640, 812)]
X0, Y0, X1, Y1 = 80, 136, 1210, 818

# book: left, top, width; words: left, top, size, pitch of the squares; slip: left, top, width, height; one: its square
LAYOUT = {"square": dict(book=(5, 5.2, 54), words=(5, 41, 2, 3.7143), slip=(5, 47.5, 30, 11.5), one=(38, 47.5)),
          "wide": dict(book=(3.5, 3.6, 40), words=(3.5, 30.5, 1.7, 2.7357), slip=(46.8, 3.6, 13.7, 24.2), one=(46.8, 30.5))}


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    f = WORK / "sources" / "commons-account-book-ledger-met-dp214203.jpg"       # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Account Book Ledger MET DP214203.jpg", WORK, 1280)
    x, y, w = L["book"]
    k = w * S / (X1 - X0)
    size = (round((X1 - X0) * k), round((Y1 - Y0) * k))
    g = tl.lum(im.crop((X0, Y0, X1, Y1)).resize(size, Image.LANCZOS))
    flat = g - tl.soft(g, 60) + .7                                        # even out the light on the pages
    tones = tl.poster(tl.soft(flat, 1.5), (.50, .62), (p["m"], p["s"], p["g"]))
    at = lambda pts: [((u - X0) * k, (v - Y0) * k) for u, v in pts]
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(at(EDGE), fill=255)
    tones = Image.fromarray(tones)
    ImageDraw.Draw(tones).polygon(at(LEATHER), fill=p["s"])
    h = size[1] / S
    b.box(x - .5, y - .5, w + 1, h + 1)                                  # the cover
    b.im.paste(tones, (round(x * S), round(y * S)), mask)
    wx, wy, a, pitch = L["words"]
    for i in range(15):
        b.box(wx + i * pitch, wy, a, a)
    sx, sy, sw, sh = L["slip"]
    for grow, c in ((.5, "m"), (0, "y")):
        b.box(sx - grow, sy - grow, sw + 2 * grow, sh + 2 * grow, c)
    rows = (.36, .64) if sh < sw else (.12, .2)
    for r, share in zip(rows, (.84, .56)):                               # all that it says
        b.box(sx + .08 * sw, sy + r * sh - .4, share * sw, .8)
    ox, oy = L["one"]
    b.box(ox, oy, a, a, "y")
    return b.image()
