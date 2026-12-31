"""Digital transformation and the paradox of financial inclusion in India (23 December 2024).

Shows   A bank passbook. On the left page a fingerprint for a signature; on the right page one entry
        under the headings, and then five empty lines.
Yellow  The only entry.
Finding "while account ownership surged, account usage remained low."
Picture The enlarged print of a finger of William James Herschel's right hand, marked "r3, 1859,
        W.J.H., at Arrah, Bengal", from his sheet "Beginnings of Finger-printing, 1859 & 1860".
        Public domain (Herschel died in 1917), Wikimedia Commons:
        File:Fingerprints taken by William James Herschel 1859-1860.jpg
Checked The writing on the sheet itself gives the place, the year and whose finger it is.
Note    The print is Herschel's own and not a customer's, and is not in the article. The passbook is
        drawn, and the one entry and five empty lines are illustrative: the article gives no figures.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2024/12/digital-transformation-and-paradox-of"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Fingerprint of William James Herschel, taken by him at Arrah, Bengal, 1859, public domain, via Wikimedia Commons, changed."
ALT = "An open bank passbook with a fingerprint on one page and, on the other, a single yellow entry above empty lines."
WORK = tl.CACHE / "digital-transformation-and-paradox-of"


def fingerprint():
    """The print, from 0 for paper to 1 for ink."""
    im = tl.commons("File:Fingerprints taken by William James Herschel 1859-1860.jpg", WORK, 1920).convert("L").crop((214, 618, 344, 853))
    k = 9
    im = im.resize((im.width * k, im.height * k), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    g = np.asarray(im, np.float32) / 255
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse([4 * k, 4 * k, 127 * k, 262 * k], fill=255)
    return np.clip((.56 - g) / .06, 0, 1) * (np.asarray(m, np.float32) / 255)


def draw(shape):
    b = tl.Board(shape, PAPER)
    # the book; the print's height; the headings; the entry; the first empty line and the step to the next
    x, y, w, h, tall, head, entry, first, step = {"square": (3, 9, 58, 46, 35, 5, 9, 18.6, 4.8),
                                                  "wide": (3, 2, 58, 32, 26.4, 3.6, 7, 14.6, 3.4)}[shape]
    b.box(x, y, w, h, "m")
    b.box(x + 1.4, y + 1.4, w / 2 - 2, h - 2.8, "g")
    b.box(x + w / 2 + .6, y + 1.4, w / 2 - 2, h - 2.8, "g")
    t = fingerprint()
    hh = round(tall * 50)
    ww = round(hh * t.shape[1] / t.shape[0])
    t = np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((ww, hh), Image.LANCZOS), np.float32)[..., None] / 255
    arr = np.asarray(b.im).copy()
    cx, y0 = round((x + 1.4 + (w / 2 - 2) / 2) * 50), round((y + h / 2) * 50 - hh / 2)
    part = arr[y0:y0 + hh, cx - ww // 2:cx - ww // 2 + ww]
    part[:] = (part * (1 - t) + np.array(b.p["m"]) * t).astype(np.uint8)
    b.ground(arr)
    rx, rw = x + w / 2 + 3, w / 2 - 6.6
    cols = ((0, .3), (.36, .28), (.7, .3))
    for f, c in cols:
        b.box(rx + f * rw, y + head, c * rw, 1.6, "m")
    b.box(rx - .6, y + entry, rw + 1.2, 4.6, "y")
    for f, c in cols:
        b.box(rx + f * rw, y + entry + 1.5, c * rw, 1.6, "m")
    for i in range(5):
        b.box(rx, y + first + i * step, rw, .8, "s")
    return b.image()
