"""How will IBC 2016 deal with existing bank NPAs? (5 December 2016).

Shows   A real old silver candlestick holding a candle made of coins. It is alight and has burned low. The
        dotted outline is the height it had at the start.
Yellow  The coins that are left, and the flame: the money that can still be got back from a failed firm.
Finding The new law can end an old case quickly, but the years of waiting have already used up most of the
        money: "India takes an average of 4.3 years to resolve insolvency and has a recovery rate of 26
        cents to the dollar." "Nothing can undo the loss."
Numbers 6 coins are left of a stack that was 23 coins high, which is 26 in 100.
The real picture: "Chamberstick MET 193763", a silver bedroom candlestick by Anthony Nelme, London, 1699 or
1700, photograph by the Metropolitan Museum of Art, CC0, Wikimedia Commons. Cut out along its
outline and recoloured.
https://commons.wikimedia.org/wiki/File:Chamberstick_MET_193763.jpg
Illustrative: the candle, the coins and the flame are drawn, and the candle is not in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/12/how-will-ibc-2016-deal-with-existing"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A silver bedroom candlestick by Anthony Nelme, London, 1699 or 1700. Metropolitan Museum of Art, CC0, via Wikimedia Commons, changed."
ALT = ("An old silver candlestick with a burning candle made of yellow coins. Only the lowest quarter of the candle is left, and a "
       "dotted outline shows how tall it was.")

WORK = tl.CACHE / "how-will-ibc-2016-deal-with-existing"
S = tl.U * tl.SS
# the outline of the candlestick, and the hole in its handle, on a copy 890 wide
OUT = [(62, 350), (61, 376), (74, 402), (90, 422), (78, 446), (80, 466), (96, 477), (120, 478), (138, 470), (143, 455), (200, 471), (270, 481),
       (340, 482), (420, 476), (480, 466), (503, 462), (524, 474), (522, 490), (540, 501), (568, 500), (587, 487), (585, 468), (568, 458), (582, 440),
       (604, 420), (620, 404), (622, 440), (632, 470), (652, 494), (684, 506), (716, 504), (742, 492), (758, 470), (790, 477), (822, 485), (836, 473), (832, 446),
       (806, 405), (770, 370), (730, 350), (690, 343), (656, 346), (640, 341), (616, 342), (606, 356), (586, 338), (556, 320), (510, 305), (450, 294), (406, 290),
       (400, 268), (397, 212), (404, 198), (420, 188), (426, 170), (418, 148), (400, 128), (370, 118), (330, 115), (292, 120), (264, 136), (251, 158),
       (254, 178), (274, 192), (280, 215), (279, 260), (270, 288), (200, 291), (140, 304), (92, 324)]
HOLE = [(638, 424), (648, 404), (664, 392), (690, 412), (722, 444), (746, 466), (736, 482), (710, 494), (682, 493), (658, 480), (644, 458)]
AXIS, RIM, FOOT = 338, 142, 500                                          # the middle and the top of its socket, and the ground
LEFT, ALL = 6, 23                                                        # coins left, coins at the start


def stick(b, cx, foot, k):
    """The candlestick, k cells for 100 pixels, its socket over cx. Returns the height at which a candle stands in it."""
    im = tl.commons("File:Chamberstick MET 193763.jpg", WORK, 1280)
    q = k / 100 * S                                                      # drawn pixels for one pixel of the copy
    size = (round(890 * q), round(890 * q * im.size[1] / im.size[0]))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 4)
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.polygon([(x * q, y * q) for x, y in OUT], fill=255); d.polygon([(x * q, y * q) for x, y in HOLE], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(8)).point(lambda v: 255 if v > 127 else 0)
    p = b.p
    tone = tl.clean(tl.poster(g, (.36, .60, .83), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), 9)
    at = (round(cx * S - AXIS * q), round(foot * S - FOOT * q))
    b.im.paste(p["m"], at, m.filter(ImageFilter.MaxFilter(13)))
    b.im.paste(Image.fromarray(tone), at, m)
    return foot - (FOOT - RIM) * k / 100


def flame(b, x, y, h):
    """A flame, its foot at x, y."""
    def leaf(s, k, dy):
        t = np.linspace(0, 1, 40)
        half = .36 * h * s * np.sin(np.pi * t ** .62) * (1 - .25 * t)
        ys = y - dy - t * h * s
        b.poly([(x + u, v) for u, v in zip(half, ys)] + [(x - u, v) for u, v in zip(half[::-1], ys[::-1])], k)
    leaf(1.14, "m", -.3); leaf(1, "y", 0); leaf(.42, "g", .5)


def draw(shape):
    b = tl.Board(shape, PAPER)
    cx, foot, k, c, r, fl, t = (26.6, 58, 6.5, 1.2, 4.7, 7.6, .8) if shape == "square" else (28, 33, 4, .68, 2.9, 4.4, .55)
    top = stick(b, cx, foot, k)
    full, low = top - ALL * c, top - LEFT * c
    n = round((low - full) / (2 * t))                                    # what has burned away
    for i in range(n):
        for u in (cx - r, cx + r - t):
            b.box(u, full + i * (low - full) / n, t, t)
    m = round(2 * r / (2 * t))
    for i in range(1, m):
        b.box(cx - r + i * (2 * r - t) / m, full, t, t)
    b.box(cx - r - .35, low - .3, 2 * r + .7, top - low + .3)
    for i in range(LEFT):                                                # what is left
        b.box(cx - r, top - (i + 1) * c + .12, 2 * r, c - .26, "y")
    b.box(cx - .25, low - 1.3, .5, 1.3)
    flame(b, cx, low - .9, fl)
    return b.image()
