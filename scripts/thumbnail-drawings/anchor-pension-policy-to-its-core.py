"""Anchor pension policy to its core design principles.

Shows: Edmond Halley's life table for Breslau, published in 1693 in a paper that
set out to find "the price of annuities upon lives". For each age it gives how
many people are alive, starting from a thousand. An annuity is how the article's
fourth feature, an income in retirement, is delivered.
Yellow: ages 60 to 84, the years a pension has to pay for.

The finding, from the article: "Fourth, it converts savings into a stable stream
of income in retirement. These features make a pension different from other forms
of saving or investment." and "This can be achieved through an annuity, which
converts the accumulated balance into a guaranteed stream of payments for life."

Picture from: Wikimedia Commons, File:Halley wroclaw.gif, public domain. Its page
dates the table to 1693. The type looks like that of a later reprint; which one
is not recorded there. Straightened and recoloured; the numbers are untouched.

Illustrative: the article does not mention Halley, and gives no retirement age.
Starting the yellow at 60 is our choice. The table stops at 84, as printed.
The square shows ages 15 to 42 and 57 to 84; the wide one shows the full width of the table.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2025/11/anchor-pension-policy-to-its-core"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Edmond Halley's life table for Breslau, first published in 1693, from a later printing. "
          "Public domain, via Wikimedia Commons, changed.")
ALT = ("An old printed table of how many people out of a thousand are alive at each age, "
       "with ages 60 to 84 marked in yellow.")

WORK = thumblib.CACHE / "anchor-pension-policy-to-its-core"
# ages 60 to 84 on the straightened page, in its pixels: left, top, right, bottom
PATCH = [(389.4, 1156.4, 532.9, 1290.8), (540.4, 1061.2, 683.9, 1290.8),
         (691.4, 1061.2, 836.2, 1290.8), (843.6, 1061.2, 989.7, 1290.8)]
WINDOW = {"square": (380, 722, 626), "wide": (46, 789, 965)}      # left, top, width on the page


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    page = thumblib.commons("File:Halley wroclaw.gif", WORK).rotate(1.3, Image.BICUBIC, fillcolor=(255, 255, 255))
    x0, y0, width = WINDOW[shape]
    w, h = b.im.size
    k = w / width                                                 # drawing pixels to a page pixel
    if shape == "wide":                                           # only this table, not the edge of the next one
        page.paste((255, 255, 255), (997, 0, page.width, page.height))
    g = thumblib.lum(page.crop((x0, y0, x0 + width, y0 + round(h / k))).resize((w, h), Image.LANCZOS))
    ink = np.clip((thumblib.soft(g, 3 if shape == "square" else 2) - 0.42) / 0.2, 0, 1)[..., None]
    base = np.zeros((h, w, 3), np.float32)
    base[:] = p["g"]
    for l, t, r, d in PATCH:
        base[round((t - y0) * k):round((d - y0) * k), round((l - x0) * k):round((r - x0) * k)] = p["y"]
    b.ground((base * ink + np.array(p["m"], np.float32) * (1 - ink)).astype(np.uint8))
    return b.image()
