"""Thumbnail for "Grievance redress by courts in consumer finance disputes" (2021-03-23).

Shows: a real savings bank passbook standing in a court file, which is marked with the scales of justice.

Yellow: the court file, where the customer's complaint ends up. The article reviews how courts serve people
with a complaint against a bank or an insurer, and finds low compensation and long delays: "it takes 1.99
and 2.38 years to settle banking and insurance disputes, respectively, i.e. more than five times the
statutory guideline". The picture shows that the dispute goes to court, not how long it takes there.

The real picture: a passbook of the savings department of the Allentown National Bank, Pennsylvania, United
States, 1920, scanned by the person who put it on Wikimedia Commons, maker not named, public domain.
https://commons.wikimedia.org/wiki/File:1920_-_Savings_Passbook_-_Allentown_Natonal_Bank_-_Allentown_PA.jpg

Illustrative: the passbook is American and stands for bank savings in general. The file is drawn and copies
no real court's file.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/03/grievance-redress-by-courts-in-consumer"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Passbook of the savings department of the Allentown National Bank, Pennsylvania, 1920, maker not named, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old savings bank passbook standing in a yellow file that is marked with the scales of justice."

WORK = tl.CACHE / "grievance-redress-by-courts-in-consumer"
S = tl.U * tl.SS
BOOK = "File:1920 - Savings Passbook - Allentown Natonal Bank - Allentown PA.jpg"


def scales(b, cx, top, h, k="m"):
    """The scales of justice as a plain sign, h cells high."""
    u = h / 13.4
    b.box(cx - .6 * u, top, 1.2 * u, 12.6 * u, k); b.box(cx - 4 * u, top + 12 * u, 8 * u, 1.4 * u, k)
    b.box(cx - 9 * u, top + 1.6 * u, 18 * u, 1.2 * u, k); b.dot(cx, top + 1.2 * u, 1.3 * u, k)
    for s in (-1, 1):
        x, y = cx + s * 8.4 * u, top + 2.4 * u
        b.line([(x, y), (x - 3.2 * u, y + 5.4 * u)], .5 * u, k); b.line([(x, y), (x + 3.2 * u, y + 5.4 * u)], .5 * u, k)
        r = 3.9 * u
        b.d.pieslice([(x - r) * S, (y + 5.3 * u - r * .8) * S, (x + r) * S, (y + 5.3 * u + r * .8) * S], 0, 180, fill=b.col(k))


# the back of the file and its tab; top and width of the passbook; the front of the file; top and height of the scales
LAYOUT = {"square": (((6, 32, 52, 26), (6, 28.5, 11.5, 5)), (5, 35), (6, 41, 52, 17.8), (43.2, 13.4)),
          "wide": (((4, 15.4, 56, 18), (4, 12, 14, 5)), (1.9, 20.4), (4, 21.6, 56, 12), (22.9, 9.4))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    back, (y, w), (fx, fy, fw, fh), sign = LAYOUT[shape]
    for part in back:
        b.box(*part, "y")
    im = tl.commons(BOOK, WORK, 1920)
    h = w * im.height / im.width; x, q = 32 - w / 2, w / 35
    im = im.resize((round(w * S), round(h * S)), Image.LANCZOS)
    g = tl.lum(im)
    g = tl.soft(g, 5 * q) / np.maximum(tl.soft(g, 90 * q), .05)
    cover = tl.ramp(g, [(.7, p["m"]), (.84, tl.mix(p["m"], p["s"], .25)), (.94, p["s"]), (1, p["s"])])
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, *im.size], 1.8 * q * S, fill=255)
    halo = Image.new("RGB", (im.width + S, im.height + S), p["g"])
    hm = Image.new("L", halo.size, 0)
    ImageDraw.Draw(hm).rounded_rectangle([0, 0, *halo.size], (1.8 * q + .5) * S, fill=255)
    b.im.paste(halo, (round((x - .5) * S), round((y - .5) * S)), hm)
    b.im.paste(Image.fromarray(cover), (round(x * S), round(y * S)), m)
    b.box(fx - .6, fy - .6, fw + 1.2, b.rows - fy + .6 if shape == "wide" else fh + 1.2, "g")    # the front of the file
    b.box(fx, fy, fw, fh, "y")
    scales(b, 32, *sign)
    return b.image()
