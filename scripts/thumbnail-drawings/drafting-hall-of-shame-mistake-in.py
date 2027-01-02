"""Drafting hall of shame: A mistake in the Reserve Bank of India Act, 1934 (30 March 2017).

Shows   An old printer's pointing hand, the mark that says "look here", pointing at a gap in a page of law.
Yellow  The gap: the sub-section that the Act refers to and that is not there.
Finding Section 45ZL of the Act sends the reader to its own sub-section (11), which does not exist. The
        reference should have been to section 45ZI. The article: "There is no subsection (11) in Section
        45ZL."
The real picture: "Lyon 2e - Musée de l'imprimerie - Icônes by Susan Kare - Manicules en bois et en métal",
        pointing hands cut in wood and cast in metal for printing, at the museum of printing in Lyon.
        Photograph by Romainbehar, 4 June 2022, CC0, Wikimedia Commons. The large wooden hand at the top is
        cut out, turned round as it would be when printed, and recoloured.
        https://commons.wikimedia.org/wiki/File:Lyon_2e_-_Musée_de_l'imprimerie_-_Icônes_by_Susan_Kare_-_Manicules_en_bois_et_en_métal.jpg
Illustrative: the page is drawn and copies no real page of the Act.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/03/drafting-hall-of-shame-mistake-in"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A printer's wooden pointing hand, Musée de l'imprimerie, Lyon. Photograph by Romainbehar, 2022, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old printer's pointing hand points at a page of printed lines, where one place is blank and yellow with a dotted edge."

WORK = tl.CACHE / "drafting-hall-of-shame-mistake-in"
S = tl.U * tl.SS
# The hand's edge, traced on an enlarged copy: 145, 175 is its corner and 1.6 its scale on a copy 1280 wide
EDGE = [(22, 135), (60, 107), (95, 93), (160, 69), (240, 46), (330, 29), (440, 17), (560, 15), (680, 19), (760, 29), (830, 46), (900, 67),
        (980, 86), (1060, 101), (1118, 107), (1150, 88), (1185, 70), (1205, 50), (1232, 40), (1268, 42), (1300, 24), (1400, 17), (1484, 17),
        (1508, 120), (1512, 250), (1510, 400), (1500, 512), (1380, 518), (1300, 518), (1232, 506), (1195, 475), (1160, 440), (1130, 438),
        (1040, 462), (900, 492), (760, 498), (690, 490), (640, 474), (610, 458), (580, 468), (530, 487), (490, 484), (455, 465), (440, 448),
        (425, 428), (405, 413), (390, 388), (378, 360), (360, 343), (340, 305), (331, 280), (335, 245), (350, 217), (372, 203), (440, 180),
        (522, 151), (440, 161), (395, 161), (350, 155), (320, 175), (270, 184), (240, 181), (205, 172), (170, 194), (120, 199), (80, 194),
        (50, 176), (30, 155)]


def hand(b, x, y, w):
    """The wooden hand as it prints, pointing right, its finger tip at x + w; y is the height of the finger tip."""
    im = tl.commons("File:Lyon 2e - Musée de l'imprimerie - Icônes by Susan Kare - Manicules en bois et en métal.jpg", WORK, 1280)
    k = im.size[0] / 1280
    im = im.crop([round(v * k) for v in (145 + 15 / 1.6, 175 + 5 / 1.6, 145 + 1520 / 1.6, 175 + 525 / 1.6)])
    size = (round(w * S), round(w * S * 520 / 1505))
    im = im.resize(size, Image.LANCZOS)
    q = size[0] / 1505
    g = tl.soft(tl.lum(im), 3)
    cut = g < tl.soft(g, 70 * q) * .66                                   # the grooves are darker than the wood round them
    out = np.zeros(g.shape + (3,), np.uint8) + np.array(b.p["m"], np.uint8)
    out[cut] = b.p["g"]
    art = Image.fromarray(tl.clean(out, 11))
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([((u - 15) * q, (v - 5) * q) for u, v in EDGE], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 127 else 0)
    art, mask = (i.transpose(Image.FLIP_LEFT_RIGHT) for i in (art, mask))
    b.im.paste(art, (round(x * S), round((y - 130 * q / S) * S)), mask)


def page(b, x, y, w, h, rows, gap, tall):
    """A page of printed lines; `gap` is the line where the blank begins and `tall` its height."""
    b.box(x, y, w, h)
    b.box(x + 1, y + 1, w - 2, h - 2, "g")
    left, wide, top = x + 3.4, w - 6.8, y + 3.6
    yy = top
    for i, v in enumerate(rows):
        if i == gap:
            b.box(left, yy, wide, tall, "y")
            n, m = round(wide / 1.5), round(tall / 1.5)
            for j in range(n + 1):
                for v2 in (0, tall - .75):
                    b.box(left + (wide - .75) * j / n, yy + v2, .75, .75)
            for j in range(1, m):
                for u in (0, wide - .75):
                    b.box(left + u, yy + (tall - .75) * j / m, .75, .75)
            yy += tall + 1.9
        b.box(left, yy, wide * v, 1.15)
        yy += 3.05


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        page(b, 32, 7, 27, 50, (1, 1, 1, .62, 1, 1, 1, 1, 1, .5), 4, 11.4)
        hand(b, 4.6, 28.4, 33.6)
    else:
        page(b, 35, 3, 25, 30, (1, .6, 1, .5), 2, 10.9)
        hand(b, 4, 16.6, 37)
    return b.image()
