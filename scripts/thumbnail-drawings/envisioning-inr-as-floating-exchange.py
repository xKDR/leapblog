"""Envisioning the INR as a floating exchange rate (2026-09-04)

Shows: one real coin, a rupee of 1835, three times. The band behind each coin is how far the rupee
moved against the dollar: 1.43 per cent under the peg (top), 4.98 now (middle), 7.40 in the float of
June 2009 to October 2011 (bottom).
Yellow: the widest band, the float.
Finding: "At present, it is running at 4.98 percent. During the period of the USD-peg, it had fallen
to 1.43 percent. We see that under the float, it was 7.4 percent."

Picture from: Wikimedia Commons, "1 Rupee William IV - 1835.png", the uploader Windrain's own
photograph, dated 22 January 2024, CC0,
https://commons.wikimedia.org/wiki/File:1_Rupee_William_IV_-_1835.png
Only the side with the wreath is used, not the portrait.

The centre of each band's end is as far from the middle of the coin as the volatility, in true
proportion within each picture: 2.75 cells for each point in the square, 3.3 in the wide one.
Illustrative: the coin stands for the rupee; it is far older than the three periods.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/09/envisioning-inr-as-floating-exchange"
PAPER = "blush"
KIND = "real picture"
CREDIT = "One rupee, East India Company, 1835. Photograph by Windrain, 2024, CC0, via Wikimedia Commons, recoloured."
ALT = ("The same one rupee coin of 1835 three times, one above the other, each on a wider band than the last; "
       "the widest band is yellow.")
WORK = thumblib.CACHE / "envisioning-inr-as-floating-exchange"

PEG, NOW, FLOAT = 1.43, 4.98, 7.40        # USD/INR volatility, per cent
CX, CY, R = 1861, 618, 612                # the side with the wreath, in the photograph's pixels


def coin(b, cells):
    """The coin in the paper's tones, and the circle that cuts it out."""
    im = thumblib.commons("File:1 Rupee William IV - 1835.png", WORK)
    n = round(cells * thumblib.U * thumblib.SS)
    g = thumblib.lum(im.crop((CX - R, CY - R, CX + R, CY + R)).resize((n, n), Image.LANCZOS))
    p = b.p
    face = thumblib.ramp(g, [(.22, p["m"]), (.42, thumblib.mix(p["m"], p["s"], .45)), (.60, p["q"]), (.75, p["g"]), (1, p["g"])])
    y, x = np.mgrid[0:n, 0:n] - n / 2 + .5
    return Image.fromarray(face), Image.fromarray(((np.hypot(x, y) < n / 2 - 1) * 255).astype(np.uint8))


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":                 # coin's width, cells of travel for one point, the three rows
        wide, point, rows = 17, 2.75, (12, 32, 52)
    else:
        wide, point, rows = 9.8, 3.3, (6.7, 18, 29.3)
    face, mask = coin(b, wide)
    s, h = thumblib.U * thumblib.SS, wide / 2
    for y, vol, k in zip(rows, (PEG, NOW, FLOAT), "ssy"):
        a = vol * point
        b.box(32 - a, y - h, 2 * a, wide, k)
        b.dot(32 - a, y, h, k); b.dot(32 + a, y, h, k)
        b.dot(32, y, h + .35, "g")
        b.im.paste(face, (round((32 - h) * s), round((y - h) * s)), mask)
    return b.image()
