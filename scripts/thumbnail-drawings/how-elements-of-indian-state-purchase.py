"""Thumbnail for "How elements of the Indian state purchase drugs" (19 August 2021).

Shows: three medicine jars from an old engraving on a shelf, each with a tag for a different buyer: a
hospital, a government office and a medical store.

Yellow: the tags, which say who is buying. The article: "A first building block of this is a description of
how various elements of the Indian state buys drugs."

The real picture: jars from "An apothecary's apparatus", wood engraving, 1861, Wellcome Collection, CC BY 4.0,
Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:An_apothecary%27s_apparatus._Wood_engraving,_1861._Wellcome_L0006844.jpg

Changed: three jars cut out along outlines read off by hand and put in two tones.

Illustrative: the jars are a sign for medicine. The article does not list the three buyers drawn on the tags,
and the count of three means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/08/how-elements-of-indian-state-purchase"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Jars from 'An apothecary's apparatus', wood engraving, 1861. Wellcome Collection, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "Three old medicine jars on a shelf, each with a yellow tag showing a different public buyer."

WORK = tl.CACHE / "how-elements-of-indian-state-purchase"
S = tl.U * tl.SS

# size of the jars, space between them, the shelf's top, size of the tags, the shelf's overhang
LAYOUT = {"square": (1, 3.6, 53.5, 1, None), "wide": (.7, 7, 32.8, .8, 2.5)}

# outlines of three jars in the engraving, at 1280 px wide, and cells per pixel for each
JARS = ((.097, [(170, 235), (172, 228), (195, 222), (225, 222), (232, 214), (228, 205), (235, 197), (248, 197), (256, 205), (252, 214), (257, 222),
                (290, 224), (312, 232), (316, 243), (308, 254), (303, 262), (304, 272), (300, 277), (318, 290), (322, 305), (322, 520), (300, 533),
                (265, 539), (230, 541), (190, 537), (165, 527), (155, 518), (158, 495), (160, 470), (160, 300), (166, 286), (185, 273), (180, 268),
                (181, 257), (172, 252)]),
        (.14, [(520, 322), (545, 319), (575, 319), (600, 323), (603, 330), (602, 343), (607, 352), (608, 370), (608, 500), (595, 507), (560, 509),
               (525, 508), (511, 503), (510, 360), (514, 350), (522, 343), (519, 335)]),
        (.1, [(1077, 112), (1086, 118), (1096, 150), (1104, 178), (1101, 198), (1092, 207), (1096, 218), (1094, 228), (1100, 233), (1110, 240),
              (1108, 248), (1098, 251), (1108, 272), (1125, 288), (1148, 300), (1150, 306), (1146, 325), (1143, 342), (1160, 358), (1174, 378),
              (1177, 405), (1171, 440), (1161, 490), (1153, 530), (1151, 546), (1110, 551), (1070, 552), (1030, 548), (1010, 538), (1005, 510),
              (997, 470), (991, 420), (990, 385), (997, 368), (1015, 350), (1020, 340), (1017, 315), (1012, 305), (1020, 297), (1045, 285),
              (1060, 265), (1064, 250), (1053, 247), (1051, 240), (1060, 233), (1064, 228), (1062, 220), (1070, 216), (1070, 207), (1060, 198),
              (1058, 185), (1063, 160), (1068, 130)]))


def hospital(b, x, y):
    b.box(x, y + 6, 16, 9, "m"); b.box(x + 4, y, 8, 15, "m")
    b.box(x + 7.25, y + 1.2, 1.5, 4.5, "g"); b.box(x + 5.75, y + 2.7, 4.5, 1.5, "g")
    for i in (1.2, 12.8):
        b.box(x + i, y + 8, 2, 2, "g"); b.box(x + i, y + 11.4, 2, 2, "g")
    b.box(x + 6.5, y + 10.5, 3, 4.5, "g")


def office(b, x, y):
    b.box(x + 2, y, 12, 15, "m"); b.box(x, y + 14, 16, 1, "m")
    for j in range(3):
        for i in range(3):
            b.box(x + 3.6 + i * 3.4, y + 1.6 + j * 3.2, 2, 1.8, "g")
    b.box(x + 6.5, y + 11.4, 3, 3.6, "g")


def store(b, x, y):
    for i in range(5):
        b.box(x + i * 1.6, y + 5 - i, 16 - i * 3.2, 1, "m")
    b.box(x, y + 5.6, 16, 9.4, "m")
    b.box(x + 3, y + 7.6, 10, 7.4, "g")
    for i in range(3):
        b.box(x + 3, y + 8.6 + i * 2.2, 10, 1, "m")


class Small:
    """The same drawing calls at k times the size, from a corner; "g" becomes the tag's yellow."""
    def __init__(self, b, x, y, k):
        self.b, self.x, self.y, self.k = b, x, y, k

    def box(self, x, y, w, h, c):
        self.b.box(self.x + x * self.k, self.y + y * self.k, w * self.k, h * self.k, "y" if c == "g" else c)


def draw(shape):
    b = tl.Board(shape, PAPER)
    scale, gap, floor, tag, over = LAYOUT[shape]
    odd = lambda v: max(3, round(v * scale) // 2 * 2 + 1)
    im = tl.commons("File:An apothecary's apparatus. Wood engraving, 1861. Wellcome L0006844.jpg", WORK, 1280).convert("L")
    size = [((max(x for x, _ in o) - min(x for x, _ in o)) * k * scale, k * scale, o) for k, o in JARS]
    total = sum(w for w, _, _ in size) + gap * 2
    x = (b.cols - sum(w for w, _, _ in size) - gap * 2) / 2
    shelf = (4, 56) if over is None else (x - over, total + 2 * over)
    mids = []
    for w, k, o in size:
        x0, y0, y1 = min(a for a, _ in o), min(c for _, c in o), max(c for _, c in o)
        f = k * S
        n = (round(w * S), round((y1 - y0) * f))
        part = im.crop((x0, y0, x0 + w / k, y1)).resize(n, Image.LANCZOS).filter(ImageFilter.GaussianBlur(f * .55))
        ink = np.clip((120 - np.asarray(part, np.float32)) / 30, 0, 1)[..., None]
        ink = np.asarray(Image.fromarray((ink[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(odd(7))), np.float32)[..., None] / 255
        art = (np.array(b.p["q"]) * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
        m = Image.new("L", n, 0)
        line = [((a - x0) * f, (c - y0) * f) for a, c in o]
        ImageDraw.Draw(m).polygon(line, fill=255)
        m = m.filter(ImageFilter.GaussianBlur(9 * scale)).point(lambda v: 255 if v > 127 else 0)
        art = Image.fromarray(art)
        inner = Image.new("L", (n[0] + 60, n[1] + 60), 0)
        inner.paste(m, (30, 30))
        inner = inner.filter(ImageFilter.MinFilter(odd(21))).crop((30, 30, 30 + n[0], 30 + n[1]))
        edge = Image.fromarray(((np.asarray(m) > 0) & (np.asarray(inner) == 0)).astype(np.uint8) * 255)
        art.paste(b.p["m"], (0, 0), edge)
        b.im.paste(art, (round(x * S), round(floor * S) - n[1]), m)
        mids.append(x + w / 2)
        x += w + gap
    b.d = ImageDraw.Draw(b.im)
    b.box(shelf[0], floor, shelf[1], 1.8 if shape == "square" else 1.4, "m")
    for c, pic in zip(mids, (hospital, office, store)):
        t, w, h = floor - 17 * tag, 10.4 * tag, 13.4 * tag
        for k, e in (("g", .5 * tag), ("y", 0)):
            b.poly([(c - w / 2 - e, t + 2.6 * tag - e * .4), (c - w / 2 + 2.6 * tag - e * .4, t - e), (c + w / 2 - 2.6 * tag + e * .4, t - e),
                    (c + w / 2 + e, t + 2.6 * tag - e * .4), (c + w / 2 + e, t + h + e), (c - w / 2 - e, t + h + e)], k)
        b.dot(c, t + 2 * tag, tag, "m")
        pic(Small(b, c - 4 * tag, t + 4.5 * tag, .5 * tag), 0, 0)
    return b.image()
