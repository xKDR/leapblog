"""Thumbnail for "Should consumers be restricted from storing their card data on the internet?" (26 May 2021).

Shows: an old drawing of a padlock hanging from a large payment card with a chip and sixteen digits.

Yellow: the card, which the rule locks away. The article: "every time a consumer uses a merchant's website
... she will have to re-enter her 16 digit card number". The card has sixteen bars for sixteen digits.

The real picture: a padlock, drawn for Pearson Scott Foresman and given to the public domain. The drawing
has no date; Commons gives 2020, the year the copy there is dated, so the credit says undated. Wikimedia
Commons. https://commons.wikimedia.org/wiki/File:Padlock_2_(PSF).png

Changed: the padlock is cut from its door along an outline traced by hand. The card is drawn.

Illustrative: the card is no real card. A lock can be read as safety as well as a ban.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/05/should-consumers-be-restricted-from"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A padlock. Drawing by Pearson Scott Foresman, undated, public domain, via Wikimedia Commons, changed."
ALT = "A large yellow payment card with sixteen digits, with an old padlock hanging from it."

WORK = tl.CACHE / "should-consumers-be-restricted-from"
S = tl.U * tl.SS

# the card's size and top left corner; the padlock's height and the move of its top left corner
LAYOUT = {"square": (1, 6, 6, 31.5, (32 - 21.8 / 2 - .2, 28 - 1.5)), "wide": (.74, 12.75, 1.5, 18.6, (32 - 21.8 / 2 * 18.6 / 31.5 - .1, 16))}

# the padlock's outline, and the opening under its shackle, traced on the 960 x 1301 copy at twice its size from (60, 260)
OUT = ((215, 790), (240, 690), (265, 600), (305, 510), (375, 420), (455, 360), (489, 306), (551, 240), (620, 189), (779, 96), (832, 88),
       (872, 103), (884, 142), (846, 192), (800, 270), (880, 215), (1055, 110), (1097, 102), (1140, 130), (1145, 172), (1118, 212), (1020, 335),
       (1090, 395), (1160, 485), (1200, 600), (1212, 700), (1204, 880), (1226, 893), (1247, 950), (1249, 1010), (1249, 1070),
       (1247, 1085), (1250, 1250), (1260, 1350), (1245, 1455), (1220, 1555), (1158, 1658), (1055, 1770), (954, 1840), (853, 1880),
       (700, 1922), (600, 1935), (500, 1928), (410, 1910), (295, 1843), (173, 1763), (91, 1645), (55, 1552), (45, 1420), (55, 1278),
       (85, 1148), (112, 1048), (120, 918), (142, 865), (182, 812))
HOLE = ((515, 628), (560, 654), (620, 664), (700, 644), (725, 630), (790, 668), (860, 684), (932, 676), (938, 720), (936, 820), (922, 882),
        (860, 899), (760, 936), (680, 932), (600, 917), (568, 892), (488, 800), (478, 786), (484, 720), (497, 660))


def padlock(p, tall):
    """The old drawing of a padlock cut from its door, `tall` cells high: the picture and its mask."""
    k = tall * S / 928
    src = tl.commons("File:Padlock 2 (PSF).png", WORK, 960).crop((60, 260, 720, 1240))
    size = (round(660 * k), round(980 * k))
    ink = tl.soft(tl.lum(src.resize(size, Image.LANCZOS)), 2.2 * tall / 31.5) < .5
    area = Image.new("L", size, 0)
    d = ImageDraw.Draw(area)
    d.polygon([(x * k / 2, y * k / 2) for x, y in OUT], fill=255)
    d.polygon([(x * k / 2, y * k / 2) for x, y in HOLE], fill=0)
    ink &= np.asarray(area) > 127
    m = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    m.paste(Image.fromarray((ink * 255).astype(np.uint8)), (1, 1))
    ImageDraw.floodfill(m, (0, 0), 90)
    hx, hy = round(700 * k / 2), round(780 * k / 2)
    ImageDraw.floodfill(m, (hx, hy), 90)
    mask = np.asarray(m)[1:-1, 1:-1] != 90
    art = np.zeros((*ink.shape, 3), np.uint8); art[:] = p["g"]; art[ink] = p["m"]
    return Image.fromarray(art), Image.fromarray((mask * 255).astype(np.uint8))


def draw(shape):
    b = tl.Board(shape, PAPER)
    z, left, top, tall, (lx, ly) = LAYOUT[shape]

    def box(x, y, w, h, c="m"):          # in the square's cells, on a card whose corner there is (6, 6)
        b.box(left + (x - 6) * z, top + (y - 6) * z, w * z, h * z, c)

    r, x, y, w, h = 2, 6, 6, 52, 33
    for i in range(r):                   # the card, with stepped corners
        box(x + r - i, y + i, w - 2 * (r - i), 1, "y")
        box(x + r - i, y + h - 1 - i, w - 2 * (r - i), 1, "y")
    box(x, y + r, w, h - 2 * r, "y")
    box(11, 11, 8, 6.4); box(13.4, 11, .7, 6.4, "y"); box(16, 11, .7, 6.4, "y"); box(11, 13.9, 8, .7, "y")
    box(40, 12.4, 13, 2.4)
    for g in range(4):
        for i in range(4):
            box(11 + g * 11.2 + i * 2.2, 21, 1.6, 3.2)
    box(11, 31, 7, 1.8); box(46, 31, 7, 1.8)
    art, m = padlock(b.p, tall)
    b.im.paste(art, (round(lx * S), round(ly * S)), m)
    return b.image()
