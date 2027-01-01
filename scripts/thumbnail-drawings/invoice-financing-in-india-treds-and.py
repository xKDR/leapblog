"""Thumbnail for "Invoice financing in India: TReDS and way forward" (2018-10-10).

Shows: a real invoice of a silk mill with the line for the buyer's name still empty, and three dotted
outlines of banknotes: money that has not come.

Yellow: the empty line for the buyer. The article finds that large buyers are reluctant to join TReDS, the
exchange on which small firms can have unpaid invoices financed early.

The real picture: an invoice form of the silk factory of Batllo and Company, Barcelona, dated "190_",
public domain, Wikimedia Commons. https://commons.wikimedia.org/wiki/File:Batll%C3%B3Cia-sederia-factura.074.jpg

Illustrative: the invoice is a Spanish one and stands for any invoice. The three banknotes are not a count.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/10/invoice-financing-in-india-treds-and"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Invoice form of the silk factory of Batlló and Company, Barcelona, 1900s, public domain, via Wikimedia Commons, changed."
ALT = "An old printed invoice with the buyer's line filled in yellow, beside three empty dotted banknotes."
WORK = tl.CACHE / "invoice-financing-in-india-treds-and"

# the sheet (left, top, width, height), the print's width, where its top falls, and the three banknotes' corners
LAYOUT = {"square": ((5.5, 6.5, 53, 51), 51, 7.5, None), "wide": ((2.5, 3, 42, 30), 40, 6.8, 47.9)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S, p = tl.U * tl.SS, b.p
    (x0, y0, w, h), wide, top0, side = LAYOUT[shape]
    b.box(0, 0, b.cols, b.rows, "s")
    b.box(x0, y0, w, h, "g")
    im = tl.commons("File:BatllóCia-sederia-factura.074.jpg", WORK, 1920)
    im = im.crop((0, 0, im.width, round(im.height * .925)))
    W = round(wide * S)
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    f = wide / 51
    g = tl.soft(tl.lum(im), 1.2)
    small = Image.fromarray((g * 255).astype(np.uint8)).resize((im.width // 8, im.height // 8), Image.BOX)
    light = small.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(14)).resize(im.size, Image.BICUBIC)
    g = np.clip(g / (np.asarray(light, np.float32) / 255 + .01), 0, 1)
    art = tl.ramp(g, ((0, p["m"]), (.34, p["m"]), (.62, tl.mix(p["m"], p["s"], .8)), (.8, p["q"]), (.9, p["g"]), (1, p["g"])))
    line = (slice(round(20.9 * f * S), round(24.5 * f * S)), slice(round(1 * f * S), round(42.4 * f * S)))      # the line for the buyer's name
    ink = np.clip((g[line] - .3) / .5, 0, 1)[..., None]
    art[line] = (np.array(p["m"]) * (1 - ink) + np.array(p["y"]) * ink).astype(np.uint8)
    b.im.paste(Image.fromarray(art), (round((x0 + 1) * S), round(top0 * S)))
    b.d = ImageDraw.Draw(b.im)
    y = top0 + im.height / S                                        # the rule under the printed part, redrawn
    b.box(x0 + 1.5, y - .35, wide - 1, .7, "g"); b.box(x0 + 2, y - .2, wide - 2, .25)
    nw, nh, gap = 13.6, 8.4, 2.8
    if side is None:
        left, top = 32 - (3 * nw + 2 * gap) / 2, y + (y0 + h - y - nh) / 2
        notes = [(left + i * (nw + gap), top) for i in range(3)]
    else:
        notes = [(side, y0 + i * (nh + (h - 3 * nh) / 2)) for i in range(3)]
    for x, top in notes:                                            # three banknotes that have not come
        for c in range(11):
            for yy in (top, top + nh):
                b.box(x + (nw - .6) * c / 10, yy - (.6 if yy > top else 0), .6, .6)
        for c in range(1, 6):
            for xx in (x, x + nw - .6):
                b.box(xx, top + (nh - .6) * c / 6, .6, .6)
        b.ring(x + nw / 2, top + nh / 2, 2, 10, .3)
    return b.image()
