"""Thumbnail for "Discrepancies in the measurement of household saving" (2018-07-23).

Shows   One banknote on a real folding rule that carries two scales, so its length has two answers.
Yellow  The banknote: the same money.
Finding "The aggregate gross household financial saving for the year 2016-17 from the CSO is Rs 14,048.47 billion,
        while the RBI reports it to be Rs 18,204.68 billion."
Picture A mid 20th century folding rule graded in Swedish inches and centimetres by AB Mattstockar, Mellosa,
        Sweden. Photograph by R. Henrik Nilsson, 2026, CC BY 4.0, Wikimedia Commons.
Changed Flat tones; the maker's name and two words are taken out, worn and smudged strokes are redrawn where they
        stood, and the banknote is ours.
Illustrative  The two scales are old inches and centimetres, so they differ for a known reason, unlike the two
        counts. The two readings are not in the proportion of the article's two totals.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/07/discrepancies-in-measurement-of"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A folding rule marked in Swedish inches and centimetres, by AB Måttstockar, Mellösa, Sweden, mid 20th century. Photograph by R. Henrik Nilsson, 2026, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "A yellow banknote lying on a folding rule with two scales, so that it measures about 3 by one and about 7 and a half by the other."
WORK = tl.CACHE / "discrepancies-in-measurement-of"


def rule_and_note(wide, right):
    """The square picture at twice its size, with the rule drawn out to `right` pixels; `wide` of the photograph's pixels are used."""
    b = tl.Board("square", PAPER)
    p = b.p
    b.im = Image.new("RGB", (2 * right, 3200), p["g"])
    b.d = ImageDraw.Draw(b.im)
    im = tl.commons("File:Mid 20th century folding ruler graded in Swedish inches and centimetres by AB Maattstockar "
                    "Melloesa Sweden.jpg", WORK, 1920)
    f = im.width / 1920                                  # the places below were set on a copy 1920 pixels wide
    k, x0, y0, high, top = 5.2, 240, 391, 124, 37        # drawing pixels per pixel; the part used; where it lies
    size = (round(wide * k), round(high * k))
    part = im.crop([round(v * f) for v in (x0, y0, x0 + wide, y0 + high)])
    small = part.resize((wide, high), Image.LANCZOS)
    a = np.asarray(small, np.float32)
    off = (a[..., 0] - a[..., 1] > 75) & (a[..., 1] < 130) & (a[..., 0] > 120)     # the maker's marks, and two words
    off[435 - y0:454 - y0, 284 - x0:373 - x0] = True
    off[460 - y0:479 - y0, 303 - x0:357 - x0] = True
    hide = tl.soft(np.asarray(Image.fromarray((off * 255).astype(np.uint8)).resize(size, Image.BICUBIC), np.float32) / 255, 6) > .08
    g = tl.soft(tl.lum(part.resize(size, Image.BICUBIC)), 2.5)
    wood = Image.fromarray((g * 255).astype(np.uint8)).resize((wide // 6, high // 6), Image.BOX).resize(size, Image.BICUBIC)
    wood = tl.soft(np.asarray(wood, np.float32) / 255, 45)                          # the wood without its marks or its shine
    out = tl.poster(np.where(hide, 1, g / wood), (.895,), (p["m"], p["s"]))
    b.im.paste(Image.fromarray(tl.clean(out, 7)), (300, top * 50))
    # worn and smudged marks made good: the two rows of strokes are redrawn where they stand, and the
    # upper 1 and 2 are the rule's own lower ones (positions in the square picture's pixels)
    im2 = b.im
    get = lambda x0, y0, x1, y1: im2.crop((2 * x0, 2 * y0, 2 * x1, 2 * y1))
    one, two = get(282, 1108, 310, 1178), get(450, 1108, 500, 1176)
    three = get(1366, 972, 1432, 1066)
    wipe = lambda x0, y0, x1, y1: im2.paste(p["s"], (2 * x0, 2 * y0, 2 * x1, 2 * y1))
    wipe(200, 925, right, 1066); wipe(162, 938, 200, 944); wipe(150, 1236, right, 1248); wipe(196, 1066, right, 1104)
    wipe(160, 1184, right, 1236); wipe(190, 1166, 250, 1200)
    for x0, x1 in ((322, 446), (504, 626), (670, 788), (842, 980), (1032, 1154), (1206, 1346), (1396, 1516)):
        wipe(x0, 1104, x1, 1186)
    if right > 1600:
        wipe(1580, 1104, right, 1186)
    bar = lambda x, y, w, h: b.box((x - w / 2) / 25, y / 25, w / 25, h / 25, "m")
    for x0, x1, i0 in ((150, 560, 0), (560, 997, 1), (997, 1442, 2), (1442, 1892, 3)):
        for j in range(16):
            x = x0 + (x1 - x0) * j / 16
            if 205 < x < right - 10:
                bar(x, 946, 8, 118 if j == 0 else 92 if j == 8 else 76 if j % 4 == 0 else 54 if j % 2 == 0 else 36)
    b.box(6, top, right / 25 - 6, .3); b.box(6, top + 12.6, right / 25 - 6, .3)
    cm = [128, 300, 472, 645, 822, 1001, 1180, 1362, 1543, 1724]
    for x0, x1 in zip(cm, cm[1:]):
        for j in range(10):
            x = x0 + (x1 - x0) * j / 10
            if 162 < x < right - 8:
                h = 56 if j == 0 else 48 if j == 5 else 34
                bar(x, 1236 - h, 7, h)
    for art, x, y, n in ((one, 506, 986, 1.1), (two, 924, 986, 1.1)):
        im2.paste(art.resize((round(art.width * n), round(art.height * n)), Image.LANCZOS), (2 * x, 2 * y))
    im2.paste(three.resize((round(three.width * .85), round(three.height * .85)), Image.LANCZOS), (2 * 1372, 2 * 982))
    zero, end, h = 6, 1442 / 25, 22
    y = top - h - .9
    b.box(zero, y, end - zero, h, "y")
    b.frame(zero + 2, y + 2, end - zero - 4, h - 4, "m", .9)
    cx = (zero + end) / 2
    b.dot(cx, y + h / 2, 5.8); b.dot(cx, y + h / 2, 2.9, "y")
    for x in (zero + 6.5, end - 6.5 - 4):
        b.box(x, y + h / 2 - 2, 4, 4)
    return b.im


def draw(shape):
    if shape == "square":
        return rule_and_note(560, 1600).resize((1600, 1600), Image.LANCZOS)
    # note and rule a little smaller, the note in the middle and more of the rule running off to the right
    s, right = .9, 1730
    art = rule_and_note(610, right)
    art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    b = tl.Board("wide", PAPER)
    b.im.paste(art, (2 * round(800 - 796 * s), 2 * round(450 - 800 * s)))
    return b.image()
