"""Coping with stress: Household borrowing for debt repayment (11 January 2023).

Shows   A real tiled house, with a stream of drawn banknotes going in on one side and straight out on the
        other: a new loan that only pays an old one.
Yellow  The money passing through.
Finding "The number of households borrowing for debt repayment rose from just 0.75 million in 2015 to 23
        million in 2022." The house is in Andhra Pradesh because "borrowing for debt repayment comes largely
        from Andhra Pradesh and Telangana."
Picture Brother Joseph Thamby's House, 2009, by Polimetla. CC BY 3.0, Wikimedia Commons:
        File:Brother Joseph Thamby's House.jpg
Checked The name and the place, against Wikimedia Commons: the file is in "Houses in Andhra Pradesh", and its
        page gives the address of the Brother Joseph Thamby Shrine, Pedda Avutapally, Krishna District.
Stands for  It is the house of a religious brother, kept at his shrine, and not that of a borrowing family.
        It stands for a small house in the state.
Changed in the picture  The house is cut out along an outline read off by hand, put in flat tones, and parted
        across the middle to let the notes through.
Illustrative  The number of notes.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw
import thumblib

FOLDER = "2023/01/coping-with-stress-household-borrowing"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Brother Joseph Thamby's House, Pedda Avutapally, Andhra Pradesh, 2009. Polimetla, CC BY 3.0, via Wikimedia Commons, changed."
ALT = "A tiled house in Andhra Pradesh, parted across the middle by a row of yellow banknotes that go in on one side and straight out on the other."
WORK = thumblib.CACHE / "coping-with-stress-household-borrowing"

# The outline of the house on the photograph, in its own pixels (1920 wide), and the box around it
EDGE = [(303, 530), (420, 345), (495, 345), (497, 360), (1385, 349), (1392, 331), (1448, 333), (1565, 525), (1545, 535), (1570, 585),
        (1546, 592), (1546, 924), (348, 924), (345, 590), (315, 583), (332, 545)]
X0, Y0, X1, Y1 = 303, 331, 1570, 924
PART = 765                                                # where the house is parted
# left and width of the house, middle of the whole, height of the gap, all in cells; then the ground line
LAYOUT = {"square": (5, 54, 31.4, 12, (3.5, 57)), "wide": (12, 40, 17.4, 11, (9, 46))}


def note(b, x, y, w, h):
    """A banknote: frame, centre disc, two corner marks."""
    f = h * .11
    b.box(x, y, w, h, "y")
    b.box(x + f, y + f, w - 2 * f, f, "m"); b.box(x + f, y + h - 2 * f, w - 2 * f, f, "m")
    b.box(x + f, y + f, f, h - 2 * f, "m"); b.box(x + w - 2 * f, y + f, f, h - 2 * f, "m")
    b.dot(x + w / 2, y + h / 2, h * .19, "m")
    b.box(x + w * .17, y + h * .31, w * .09, h * .1, "m"); b.box(x + w * .74, y + h * .59, w * .09, h * .1, "m")


def house(w, p):
    """The house cut out and put in four flat tones, w wide: the picture, its mask and the scale."""
    im = thumblib.commons("File:Brother Joseph Thamby's House.jpg", WORK, width=1920)
    k = w / (X1 - X0)
    h = round((Y1 - Y0) * k)
    g = thumblib.soft(thumblib.lum(im.crop((X0, Y0, X1, Y1)).resize((w, h), Image.LANCZOS)), 3)
    flat = thumblib.clean(thumblib.poster(g, (.24, .44, .60), (p["m"], thumblib.mix(p["s"], p["m"], .55), p["s"], p["q"])), 7)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).polygon([((x - X0) * k, (y - Y0) * k) for x, y in EDGE], fill=255)
    return Image.fromarray(flat), mask, k


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    s = thumblib.U * thumblib.SS
    x, w, middle, gap, (gx, gw) = LAYOUT[shape]
    f, mask, k = house(w * s, b.p)
    w, h = f.size
    cut, band, left = round((PART - Y0) * k), gap * s, x * s
    top = round(middle * s - (h + band) / 2)
    for a, z, y in ((0, cut, top), (cut, h, top + cut + band)):
        b.im.paste(f.crop((0, a, w, z)), (left, y), mask.crop((0, a, w, z)))
    b.box(gx, (top + h + band) / s, gw, 1.4, "m")
    y = (top + cut) / s + (gap - 7.8) / 2
    for i in range(4):
        note(b, 2 + i * 13.5, y, 12.3, 7.8)
    for j in range(8):                                              # the head of the arrow, in steps
        b.box(56.2 + j * .8, y - 1.1 + j * .625, .8, 10 - j * 1.25, "y")
    return b.image()
