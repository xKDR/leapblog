"""Thumbnail for "How 'orderly' is the evolution of the Indian yield curve?" (2022-06-03).

Shows: a real Government of India bond, cut into five strips, one for each of the five maturities in the
article: 3 months, 1, 3, 5 and 10 years, from left to right. The strips no longer line up, and dotted
outlines show where two of them should be.

Yellow: the strip that has moved furthest, for the one-year bond. The article's Figure 4 gives it the
highest volatility of all in the third period, 8.9 basis points; the three-year bond comes next, with
6.0. "Clearly, the yield curve moved more haphazardly in the third period with high volatility and low
correlation between yield changes across maturities."

The real picture: the front of a Five Rupees Premium Prize Bond, Government of India, 1964, public
domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:India_1964_Premium_Prize_Bond_certificate.jpg

Illustrative: how far each strip has moved, and which way, is not to scale. This is a prize bond, which
paid a small premium and prizes and no regular interest, and it is not one of the bonds in the article.
The signatures, serial numbers, stamps, the last lines of text and the state emblem have been cleared.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/06/how-orderly-is-evolution-of-indian"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Premium Prize Bond, Government of India, 1964, public domain, via Wikimedia Commons, changed."
ALT = "An old Government of India bond cut into five strips that no longer line up, one of them yellow."

WORK = tl.CACHE / "how-orderly-is-evolution-of-indian"


def paper_bond(p, wide):
    """The bond, `wide` cells across, its print in the paper's tones. The signatures, stamps and serial numbers are cleared."""
    im = tl.commons("File:India 1964 Premium Prize Bond certificate.jpg", WORK)
    im = im.crop((18, 24, 622, 484))
    w = round(wide * tl.U * tl.SS); h = round(w * im.size[1] / im.size[0])
    r = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32)[..., 0] / 255     # red light: blue ink dark, orange tint gone
    x, y = np.meshgrid(np.arange(w) / w * im.size[0], np.arange(h) / h * im.size[1])
    for x0, y0, x1, y1 in ((244, 92, 410, 115), (62, 307, 546, 418), (118, 410, 480, 424)):
        r[(x > x0) & (x < x1) & (y > y0) & (y < y1)] = .97
    e = Image.new("L", (w, h), 0)                                  # the state emblem: its frame is left empty
    q = w / im.size[0]
    ImageDraw.Draw(e).rounded_rectangle([14 * q, 21 * q, 65 * q, 106 * q], 13 * q, fill=255)
    r[np.asarray(e) > 127] = .78
    return tl.ramp(tl.soft(r, 2 * wide / 50), [(.42, p["m"]), (.62, tl.mix(p["m"], p["s"], .7)), (.80, p["s"]), (.90, p["q"])])


# width of the bond; space between strips; middle of the bond; how far each strip has moved; side of a dot, distance between dots
LAYOUT = {"square": (50, 1.3, 32.5, (0, -8, 7, -1.8, 0), .7, 1.6),
          "wide": (32, 3.2, 18.2, (0, -4.6, 4.1, -1.1, 0), .6, 1.35)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide, gap, mid, moves, t, pitch = LAYOUT[shape]
    art = Image.fromarray(paper_bond(b.p, wide))
    k = tl.U * tl.SS
    w, h = art.size
    n, sw, far_moved = 5, w / 5, .09 * wide
    for i, dy in enumerate(moves):                                 # the one-year and three-year pieces move the most
        strip = art.crop((round(i * sw), 0, round((i + 1) * sw), h))
        if i == 1:
            g = tl.lum(strip)
            strip = Image.fromarray(tl.ramp(g, [(.15, b.p["m"]), (.50, tl.mix(b.p["m"], b.p["y"], .5)), (.80, b.p["y"])]))
        x = 32 - (wide + gap * 4) / 2 + i * (wide / n + gap)
        b.im.paste(strip, (round(x * k), round((mid - h / k / 2 + dy) * k)))
        y0, y1 = (mid + h / k / 2 + dy, mid + h / k / 2) if dy < 0 else (mid - h / k / 2, mid - h / k / 2 + dy)
        if abs(dy) > far_moved:                                    # the place it has left, in dots
            m, side = round((y1 - y0) / pitch), wide / n - t
            far = y1 if dy < 0 else y0
            for q in range(7):
                b.box(x + q * side / 6, far - (t if dy < 0 else 0), t, t, "m")
            for q in range(1, m):
                yy = y0 + (y1 - y0 - t) * q / m
                b.box(x, yy, t, t, "m"); b.box(x + side, yy, t, t, "m")
    return b.image()
