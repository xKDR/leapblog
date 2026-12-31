"""Revising the Information Technology Act, 2000 (4 April 2023).

Shows   A real mobile phone tower standing on a drawn law book, with four signals leaving it on each side.
Yellow  The four signals, one for each issue the report wants revised: censorship, intermediary liability,
        surveillance and cybersecurity.
Finding "by examining four critical issues pertaining to the online ecosystem."
Picture BSNL 4G tower in Todabhim, Rajasthan, 2025, by Rahulsince93. CC BY 4.0, Wikimedia Commons:
        File:A BSNL 4G Telecom Tower In Todabhim.jpg
Checked The operator and the place, against the title, categories and coordinates on Wikimedia Commons.
Stands for  The tower is not in the article; it stands for the online world the Act has to cover.
Changed in the picture  The sky is taken out, the tower is made one flat black, and its lower part is cut
        where it meets the book.
Illustrative  The book, and which signal is which issue.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import thumblib

FOLDER = "2023/04/revising-information-technology-act-2000"
PAPER = "beige"
KIND = "real picture"
CREDIT = "BSNL 4G tower, Todabhim, Rajasthan, 2025. Rahulsince93, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "A mobile phone tower in black standing on a large closed law book, with four yellow signal waves leaving it on each side."
WORK = thumblib.CACHE / "revising-information-technology-act-2000"

# window     left, top, width and height on the photograph, in its own pixels (1920 wide)
# signals    height of their centre, their radii, and half the angle each one spans
# book       left, top, width and height, in cells
LAYOUT = {"square": ((30, 560, 1900, 1900), 15.5, (12, 17, 22, 27), 30, (8, 47, 47, 13)),
          "wide": ((-428, 636, 2816, 1584), 13.6, (11, 17, 23, 29), 23, (4, 27, 56, 7.4))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    (x0, y0, w, h), cy, radii, half, (bx, by, bw, bh) = LAYOUT[shape]
    im = thumblib.commons("File:A BSNL 4G Telecom Tower In Todabhim.jpg", WORK, width=1920)
    pad = Image.new("RGB", (w, h), im.getpixel((200, 1500)))       # plain sky beyond the edges of the photograph
    pad.paste(im, (-x0, -y0))
    a = np.asarray(pad.resize(b.im.size, Image.LANCZOS), np.float32) / 255
    k = b.im.size[0] / w
    tower = a[..., 2] - a[..., 0] < .27                             # whatever is not blue
    tower[:, :round((623.75 - x0) * k)] = False
    tower[:, round((1336.25 - x0) * k):] = False
    base = np.zeros(a.shape, np.uint8)
    base[:] = p["g"]
    base[tower] = p["m"]
    base[tower & (thumblib.soft(thumblib.lum(a), 2) > .68)] = p["s"]
    b.ground(thumblib.clean(base, 5))
    s = thumblib.U * thumblib.SS
    for r in radii:
        for mid in (0, 180):
            b.d.arc([(32 - r) * s, (cy - r) * s, (32 + r) * s, (cy + r) * s], mid - half, mid + half, fill=b.col("y"), width=round(2.4 * s))
    # the law book: a cover with a spine on the left, and the edges of its pages
    b.box(0, by, 64, b.rows - by, "g")
    t = 3 if shape == "square" else 1.8                             # thickness of the cover
    b.box(bx + 1, by, bw - 1, t, "m")
    b.box(bx, by + 1, 3, bh - 2, "m")
    b.box(bx + 1, by + bh - t, bw - 1, t, "m")
    pages = bh - 2 * t
    b.box(bx + 3, by + t, bw - 6, pages, "q")
    if shape == "square":
        for y in (51.5, 53.2, 54.9):
            b.box(bx + 3, y, bw - 6, .6, "s")
    else:
        for i in range(3):
            b.box(bx + 3, by + t + pages * (2 * i + 1) / 7 + .04, bw - 6, pages / 7, "s")
    return b.image()
