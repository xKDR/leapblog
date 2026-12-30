"""Trust in the era of the AI-informed customer (2026-06-07): a real picture.

Shows   An old share certificate of the Bank of Bengal, framed by the corner marks of a phone camera.
        The article opens with a patient who photographs her report and asks an AI about it.
Yellow  The camera's corner marks, and the words "These are to Certify that": the claim a customer can
        now check.
Finding "Customers who once accepted substitutes for trust in institutions can now check a claim,
        compare alternatives, or challenge a recommendation on an inkling of doubt." The article has no
        single number for this, and the picture draws none.
Picture "File:Bank of Bengal, 4000 rupees, 1819.jpg", Wikimedia Commons, public domain.
        https://commons.wikimedia.org/wiki/File:Bank_of_Bengal,_4000_rupees,_1819.jpg

Commons calls it a note of 1819. The sheet itself says otherwise: it certifies that Captain A. Vanrenen
"is entitled to Four Shares in the Capital Stock of the Bank of Bengal", so it is a share certificate.
It is stamped SUBDIVIDED with a date in the 1870s whose last digit is unclear. That it was issued in the
1860s or early 1870s is an estimate, not something printed on it. The signatures are crossed out because
the certificate was cancelled. The article does not mention this bank; it stands for the banks whose name
customers trusted.

The square shows the text of the certificate, without the ornament down its left side, and clears the
half of a revenue stamp left at the cut. The wide one shows the whole sheet as it was scanned, with the
ornament, its small engraved statue and the stamp; only the dark scanner bed behind it is taken away.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2026/06/trust-in-era-of-ai-informed-customer"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Share certificate of the Bank of Bengal, Calcutta, about 1860s to early 1870s, stamped as subdivided "
          "in the 1870s. Public domain, via Wikimedia Commons.")
ALT = ("An old share certificate of the Bank of Bengal framed by the yellow corner marks of a phone camera, "
       "with the words \"These are to Certify that\" marked in yellow.")

CELL = tl.U * tl.SS
TEXT = (0.182, 0.115, 0.985, 0.985)             # the part of the scan in the square, as shares of it
WHOLE = (0.0, 0.035, 0.997, 0.988)               # and in the wide one: all of the sheet
CLAIM = (0.52, 0.252, 0.965, 0.318)             # "These are to Certify that", as shares of TEXT


def certificate(p, part, width):
    """The part of the scan, `width` cells wide, in the paper's tones, with the claim on yellow."""
    im = tl.commons("File:Bank of Bengal, 4000 rupees, 1819.jpg", tl.CACHE / FOLDER.rsplit("/", 1)[-1])
    W, H = im.size
    im = im.crop(tuple(round(v * s) for v, s in zip(part, (W, H, W, H))))
    bed = None
    if part == WHOLE:                           # the scanner bed: dark, and above the edge of the sheet
        dark = np.asarray(im.convert("L").filter(ImageFilter.MedianFilter(5))) < 110
        bed = np.logical_and.accumulate(dark, axis=0)
    height = width * im.size[1] / im.size[0]
    im = im.resize((round(width * CELL), round(height * CELL)), Image.LANCZOS)
    w, h = im.size
    light = im.convert("L").resize((w // 8, h // 8)).filter(ImageFilter.MaxFilter(25))
    light = np.asarray(light.filter(ImageFilter.GaussianBlur(14)).resize((w, h)), np.float32) / 255
    t = np.clip((tl.lum(im) / light - 0.38) / 0.5, 0, 1)
    if part == TEXT:
        t[:round(0.135 * h), :round(0.065 * w)] = 1               # half of a revenue stamp
    sheet = tl.ramp(t, [(0, p["m"]), (0.5, tl.mix(p["m"], p["s"], 0.7)), (0.85, p["q"]), (1, p["g"])])
    tx, ty, tw, th = TEXT[0], TEXT[1], TEXT[2] - TEXT[0], TEXT[3] - TEXT[1]
    x0, x1 = (((tx + c * tw) - part[0]) / (part[2] - part[0]) for c in CLAIM[::2])
    y0, y1 = (((ty + c * th) - part[1]) / (part[3] - part[1]) for c in CLAIM[1::2])
    ys, xs = slice(round(y0 * h), round(y1 * h)), slice(round(x0 * w), round(x1 * w))
    sheet[ys, xs] = tl.ramp(t[ys, xs], [(0, p["m"]), (0.6, tl.mix(p["m"], p["y"], 0.35)), (0.9, p["y"]), (1, p["y"])])
    if bed is not None:
        bed = Image.fromarray((bed * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).resize((w, h), Image.BICUBIC)
        sheet[np.asarray(bed) > 127] = p["s"]
    return Image.fromarray(sheet), height


def corners(b, L, T, R, B, arm=9, t=1.6):
    """The camera's corner marks."""
    for x, sx in ((L, 1), (R, -1)):
        for y, sy in ((T, 1), (B, -1)):
            b.box(min(x, x + sx * arm), min(y, y + sy * t), arm, t, "y")
            b.box(min(x, x + sx * t), min(y, y + sy * arm), t, arm, "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    square = shape == "square"
    width = 52 if square else 41
    sheet, height = certificate(b.p, TEXT if square else WHOLE, width)
    b.im.paste(b.p["s"], (0, 0, *b.im.size))
    left, top = (b.cols - width) / 2, (b.rows - height) / 2
    b.im.paste(sheet, (round(left * CELL), round(top * CELL)))
    if square:
        corners(b, left - 3, top - 5.5, left + width + 3, top + height + 5.5)
    else:                                       # the frame opens sideways to fill the shape
        corners(b, 3, 2.5, b.cols - 3, b.rows - 2.5, arm=7)
    return b.image()
