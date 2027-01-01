"""Thumbnail for "Indian Supreme Court on virtual currency: Regulatory governance implications" (2020-04-10).

Shows   A real courtroom gavel over a coin drawn in square pixels.
Yellow  The coin: the virtual currency the court ruled on.
Finding The Supreme Court struck down the Reserve Bank's ban as disproportionate, but "this decision may not be
        sufficient to nudge regulators to improve their internal governance arrangements."
Picture A gavel in the courtroom of Luke Air Force Base, United States. Photograph by Grace Lee, U.S. Air Force,
        2013, public domain, Wikimedia Commons.
        https://commons.wikimedia.org/wiki/File:Air_Force_gavel_(cropped).JPG
Illustrative  The gavel is American and Indian judges do not use one. The coin carries the sign of Bitcoin,
        though the case was about all virtual currencies. The picture does not say which way the court ruled.
        The year 2013 and the photographer's name are taken from the picked option's notes.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/04/indian-supreme-court-on-virtual"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A gavel in the courtroom of Luke Air Force Base, United States. Photograph by Grace Lee, U.S. Air Force, 2013, public domain, via Wikimedia Commons, changed."
ALT = "A judge's gavel above a yellow coin bearing the Bitcoin sign."

WORK = tl.CACHE / "indian-supreme-court-on-virtual"

GLYPH = ["..##.##....", "..##.##....", "#########..", "##########.", ".###...###.", ".###...###.", ".###...###.", ".########..",
         ".#########.", ".###...####", ".###....###", ".###....###", ".###...####", "##########.", "#########..", "..##.##....", "..##.##...."]
# the outline of the gavel, in pixels of the photograph less (180, 80)
GAVEL = [(185, 48), (260, 45), (345, 70), (405, 108), (418, 145), (408, 172), (372, 190), (378, 215), (390, 240), (382, 258), (366, 272), (392, 276),
         (420, 284), (460, 310), (500, 333), (560, 355), (580, 346), (605, 346), (620, 360), (618, 374), (760, 420), (900, 455), (1050, 495),
         (1200, 540), (1350, 590), (1500, 632), (1575, 655), (1597, 672), (1600, 680), (1625, 678), (1655, 700), (1697, 733), (1692, 764), (1650, 768),
         (1600, 768), (1583, 752), (1560, 760), (1480, 735), (1300, 680), (1150, 625), (1000, 572), (900, 530), (760, 480), (640, 447), (603, 437),
         (590, 448), (565, 445), (548, 425), (547, 413), (480, 398), (400, 397), (372, 385), (340, 380), (338, 400), (320, 413), (290, 418), (298, 440),
         (312, 470), (305, 500), (280, 515), (220, 523), (150, 510), (95, 485), (55, 468), (38, 440), (37, 410), (55, 390), (85, 378), (95, 365),
         (72, 345), (66, 325), (75, 310), (88, 300), (100, 262), (112, 215), (122, 186), (118, 165), (128, 152), (160, 145), (170, 128), (155, 110),
         (148, 85), (155, 65), (180, 55)]


def disc(b, cx, cy, r, k, c=1):
    """A round coin in square pixels of side c."""
    n = int(r // c) + 2
    for j in range(-n, n):
        for i in range(-n, n):
            if math.hypot((i + .5) * c, (j + .5) * c) <= r:
                b.box(cx + i * c, cy + j * c, c, c, k)


def coin(b, cx, cy, r):
    disc(b, cx, cy, r, "m")
    disc(b, cx, cy, r - 1.5, "y")
    w, h = len(GLYPH[0]), len(GLYPH)
    for j, row in enumerate(GLYPH):
        for i, ch in enumerate(row):
            if ch == "#":
                b.box(cx - w / 2 + i, cy - h / 2 + j, 1, 1, "m")


def gavel(b, length):
    """The gavel and its mask, `length` cells long before it is turned 27 degrees."""
    p, s = b.p, tl.U * tl.SS
    im = tl.commons("File:Air Force gavel (cropped).JPG", WORK, 1920).convert("RGB").crop((180, 80, 1920, 880))
    k = length * s / 1660
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    z = length / 63
    g = tl.soft(tl.lum(im), 6 * z)
    art = Image.fromarray(tl.clean(tl.poster(g, (.2, .36, .56), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["g"])), 11 if z > .9 else 7))
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in GAVEL], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(4)).point(lambda q: 255 if q > 127 else 0)
    art, m = art.rotate(-27, Image.BICUBIC, expand=True), m.rotate(-27, Image.BICUBIC, expand=True)
    box = m.getbbox()
    return art.crop(box), m.crop(box)


def draw(shape):
    b = tl.Board(shape, PAPER)
    s = tl.U * tl.SS
    if shape == "square":
        art, m = gavel(b, 63)
        at = (round(33.5 * s - m.width / 2), round(4 * s))
    else:                                                    # side by side: the coin, and the gavel nearly as tall as the frame
        art, m = gavel(b, 39)
        at = (round(45.5 * s - m.width / 2), round(18 * s - m.height / 2))
    b.im.paste(art, at, m)
    b.d = ImageDraw.Draw(b.im)
    coin(b, *((20, 44, 15) if shape == "square" else (16.5, 20, 12.5)))
    return b.image()
