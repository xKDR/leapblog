"""Thumbnail for "Judicial Procedures will make or break the Insolvency and Bankruptcy Code" (2017-01-24).

Shows: an old engraving of a sewing machine, stitching the pages of a court application together.
The 14 squares are the 14 days the tribunal has.

Yellow: the thread, on its spool, through the needle and down the edge of the pages. The bankruptcy law
gives the tribunal 14 days to accept or reject an application, but its rules still want paper: "type-
written, lithographed or printed in double spacing on one side of standard petition paper ... duly
paginated, indexed and stitched together in paper book form."

The real picture: "EB1911 Sewing Machine - Singer's original", the machine Isaac Singer patented in 1851, engraving
in the Encyclopaedia Britannica, 11th edition, 1911, artist not named, public domain, Wikimedia Commons.
Recoloured; the maker's name on the arm is painted out, and the spool, thread and pages are drawn.
https://commons.wikimedia.org/wiki/File:EB1911_Sewing_Machine_-_Singer%27s_original.jpg

Illustrative: the pages are invented and copy no real document. The rule asks for stitching, not for a
machine.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/judicial-procedures-will-make-or-break"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Singer's original sewing machine, engraving in the Encyclopaedia Britannica, 11th edition, 1911, artist not named, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "An old sewing machine stitching the pages of a court application together with yellow thread, and 14 black squares for the 14 days allowed."

WORK = tl.CACHE / "judicial-procedures-will-make-or-break"
S = tl.U * tl.SS

# machine: left, top, cells for each pixel of the engraving (547 wide); foot: where the pages end;
# days: left, top, squares in a row, size, pitch
LAYOUT = {"square": dict(machine=(5.4, 4, .0985), foot=59.4, pages=2, rows=4, stitches=11, days=(30.4, 51.8, 7, 2.5, 4.1)),
          "wide": dict(machine=(5.5, 1.8, .0650), foot=33.6, pages=1, rows=4, stitches=6, days=(49.6, 6, 2, 2, 3.55))}


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    x, y, z = L["machine"]
    f = WORK / "sources" / "commons-eb1911-sewing-machine-singer-s-original.jpg"       # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:EB1911 Sewing Machine - Singer's original.jpg", WORK, 1280)
    d = ImageDraw.Draw(im)
    d.polygon([(268, 120), (366, 118), (366, 166), (330, 166), (268, 136)], fill="white")       # the maker's name
    d.polygon([(58, 285), (72, 262), (118, 252), (152, 262), (150, 270), (172, 272), (176, 256), (205, 258), (200, 270), (160, 286), (150, 299), (85, 305)],
              fill="white")                                                # the cloth
    k = z * S
    size = (round(im.size[0] * k), round(im.size[1] * k))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 3)
    ink = g < .56
    P = lambda pts: [(x + u * z, y + v * z) for u, v in pts]
    b.poly(P([(207, 104), (372, 104), (372, 284), (286, 280), (318, 262), (331, 232), (326, 192), (298, 158), (262, 140), (207, 138)]), "s")
    b.poly(P([(10, 290), (72, 256), (385, 258), (392, 288), (298, 312), (12, 298)]), "q")
    at = (round(x * S), round(y * S))
    b.im.paste(p["m"], at, Image.fromarray((ink * 255).astype(np.uint8)))

    left, right, seam, top, foot = 36, 200, 170, 306, L["foot"]            # the pages, in pixels of the engraving
    foot = (foot - y) / z
    b.poly(P([(104, 254), (190, 256), (right + 5, top), (right + 5, foot + 5), (left - 5, foot + 5), (left - 5, top)]), "m")
    b.poly(P([(106, 259), (186, 261), (right, top), (right, foot), (left, foot), (left, top)]), "g")
    b.line(P([(left, top), (right, top)]), .3, "s")
    n = L["pages"]
    page = (foot - top) / n
    for i in range(n):
        y0 = top + i * page
        if i:
            b.line(P([(left, y0), (right, y0)]), .45)
        rows = L["rows"]
        for j in range(rows):                                            # double spacing, and a narrower heading
            v = y0 + page * (j + 1) / (rows + 1)
            b.line(P([(left + (38 if i + j == 0 else 18), v), (seam - (40 if i + j == 0 or j == rows - 1 else 20), v)]), 8 * z)
    step = (foot - top) / L["stitches"]
    for i in range(L["stitches"]):                                       # the stitches
        v = top + (i + .2) * step
        b.poly(P([(seam - 6, v), (seam + 6, v), (seam + 6, v + .62 * step), (seam - 6, v + .62 * step)]), "y")
    b.line(P([(168, 264), (170, 300)]), 9 * z, "y")
    w = 5.5 * z                                                          # the thread, from the spool to the needle
    b.line(P([(330, 58), (252, 30), (178, 22), (146, 62), (150, 200), (168, 258)]), w * 2, "m")
    b.line(P([(330, 58), (252, 30), (178, 22), (146, 62), (150, 200), (168, 258)]), w, "y")
    b.poly(P([(324, 42), (364, 42), (364, 98), (324, 98)]), "y")
    for v in (38, 94):
        b.poly(P([(318, v), (370, v), (370, v + 8), (318, v + 8)]), "m")
    x0, y0, across, a, pitch = L["days"]
    for i in range(14):
        b.box(x0 + i % across * pitch, y0 + i // across * pitch, a, a)
    return b.image()
