"""What is the right role for promoters in the bankruptcy process (December 2017).

Shows   A busy factory, and the ground under it cut open. Seven bombs are buried there. Nobody at the gate can see
        them.
Yellow  The bombs: the unwritten arrangements that hold a firm up and that a buyer does not find until too late.
Finding Only the owner knows where the traps are, so outsiders bid low and the owner wins: "Most Indian firms are
        peppered with IEDs. The promoter has a unique informational advantage as she knows where the IEDs are
        buried." An IED is a home-made bomb; the word is the article's own picture for these arrangements.
Numbers Seven bombs, one for each kind of hidden arrangement in the article's list, from oral contracts to unpaid tax.
        Their places under the factory mean nothing.
The real picture: the Revere Sugar Refinery, Boston, engraving by John A. Lowell and Co., in the 1876 book by Lossing
named on the file page, public domain, Wikimedia Commons. Cut out of its harbour and recoloured.
https://commons.wikimedia.org/wiki/File:LOSSING(1876)_p179_REVERE_SUGAR_REFINERY,_BOSTON,_MA.jpg
The factory stands for any firm. Nothing is said about the real refinery. The engraver's name is read from the plate.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/12/what-is-right-role-for-promoters-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Revere Sugar Refinery, Boston. Engraving by John A. Lowell and Co., 1876, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old engraving of a factory with tall chimneys. The ground below it is cut open and shows seven yellow "
       "bombs buried under the buildings.")

TITLE = "File:LOSSING(1876) p179 REVERE SUGAR REFINERY, BOSTON, MA.jpg"
WORK = tl.CACHE / "what-is-right-role-for-promoters-in"
S = tl.U * tl.SS
# on a part of the picture (from 540, 220 on a copy 1280 wide): the outline of the works, of the two small houses, and the ground
WORKS = [(22, 390), (22, 235), (34, 188), (68, 187), (71, 178), (77, 178), (79, 187), (120, 186), (123, 178), (127, 187), (136, 190), (146, 196),
         (201, 195), (206, 48), (200, 42), (230, 42), (228, 50), (235, 181), (256, 178), (258, 168), (274, 168), (277, 172), (279, 86),
         (276, 78), (305, 78), (303, 88), (306, 150), (313, 150), (317, 162), (357, 168), (356, 92), (372, 92), (372, 112), (382, 106),
         (396, 106), (405, 140), (406, 222), (437, 254), (439, 277), (504, 287), (503, 390)]
HOUSES = [(528, 390), (528, 326), (568, 294), (572, 281), (577, 294), (620, 320), (640, 316), (640, 268), (651, 268), (652, 320), (684, 338), (684, 390)]
GROUND = 390
# works: left, ground line and width of one pixel; bombs: middle and radius
LAYOUT = {"square": dict(at=(9.6, 37, .093), parts=(WORKS,), edge=(22, 504), r=2.9,
                         bombs=[(8.6, 46.6), (23, 46.6), (37.4, 46.6), (51.8, 46.6), (15.8, 56), (30.2, 56), (44.6, 56)]),
          "wide": dict(at=(13.5, 20.6, .0555), parts=(WORKS, HOUSES), edge=(22, 684), r=2,
                       bombs=[(8, 28.4), (16.5, 31.6), (24.5, 26.4), (32.5, 31.2), (40.5, 27), (48, 31.8), (56, 27.6)])}


def bomb(b, x, y, r):
    b.dot(x, y, r, "y")
    c, s = .5 ** .5, r * .42
    n = [(x + (r * u - v) * c, y - (r * u + v) * c) for u, v in ((.8, s), (1.32, s), (1.32, -s), (.8, -s))]
    b.poly(n, "y")
    px, py, q = x + r * 1.32 * c, y - r * 1.32 * c, r * .2                   # the fuse, in pixels
    for i, j in ((.9, -.9), (1.9, -1.9), (3, -2.5), (4.1, -2.2), (5, -1.4)):
        b.box(px + i * q - q * .5, py + j * q - q * .5, q, q, "y")


def draw(shape):
    b, l = tl.Board(shape, PAPER), LAYOUT[shape]
    f = next((WORK / "sources").glob("commons-lossing*"), None)
    im = Image.open(f).convert("RGB") if f else tl.commons(TITLE, WORK, 1920)
    n = im.size[0] / 1280
    x0, ground, k = l["at"]
    c = im.crop([round(v * n) for v in (540, 220, 1240, 220 + GROUND)]).resize((round(700 * k * S), round(GROUND * k * S)), Image.LANCZOS)
    g = np.asarray(c.convert("L").filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255
    p = b.p
    around = np.asarray(c.convert("L").filter(ImageFilter.GaussianBlur(45)), np.float32) / 255
    g = g - .55 * (around - .62)                                             # the lines of the engraving, sharper
    a = tl.clean(tl.poster(g, (.5, .635, .8), (p["m"], p["s"], p["q"], p["g"])), 7)
    mask = Image.new("L", c.size, 0)
    d = ImageDraw.Draw(mask)
    for q in l["parts"]:
        d.polygon([(x * k * S, y * k * S) for x, y in q], fill=255)
    b.im.paste(Image.fromarray(a), (round((x0 - l["edge"][0] * k) * S), round((ground - GROUND * k) * S)), mask)
    b.box(0, ground, 64, 64)
    for x, y in l["bombs"]:
        bomb(b, x, y, l["r"])
    return b.image()
