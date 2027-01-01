"""Thumbnail for "A maximalist approach to data from the IBC" (16 January 2019).

Shows: a judge's gavel and a real catalogue drawer packed with cards. A dotted line leads from the gavel
into the drawer: what the tribunals do goes on record.

Yellow: the cards, the full record the authors want. The article: "we propose that the Board, along with
the Tribunals, that are adjudicating authorities under the Code, take a maximalist approach to data about
the new insolvency and bankruptcy system."

The real picture: a drawer of the copyright card catalog, Library of Congress, Washington DC. Photograph by
Michael Holley, 2009, public domain, Wikimedia Commons, File:Copyright Card Catalog Drawer.jpg. The drawer
is cut out along outlines read off by hand; lines replace the typing on the front card.

Illustrative: the drawer is American, of copyright records, and stands for records in general. Nothing in
it is from India or the insolvency system. The gavel and the dotted line are drawn."""
import pathlib
import sys
import math

import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/01/a-maximalist-approach-to-data-from-ibc"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A drawer of the copyright card catalog, Library of Congress, Washington DC. Photograph by Michael Holley, 2009, public domain, via Wikimedia Commons, changed."
ALT = "A catalogue drawer packed with yellow cards, and a dotted line leading into it from a judge's gavel."
WORK = tl.CACHE / "a-maximalist-approach-to-data-from-ibc"

S = tl.U * tl.SS
def gavel(b, cx, cy, s, k="m"):
    """A small judge's hammer over its block, about s cells wide."""
    a = math.radians(-48)
    def at(u, v):
        return cx + (u * math.cos(a) - v * math.sin(a)) * s, cy - s * .1 + (u * math.sin(a) + v * math.cos(a)) * s
    def bar(u0, v0, u1, v1):
        b.poly([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], k)
    bar(-.3, -.16, .1, .16); bar(-.36, -.23, -.27, .23); bar(.07, -.23, .16, .23)
    bar(-.15, .1, -.05, .62)
    b.box(cx - s * .4, cy + s * .36, s * .42, s * .08, k)


DRAWER = "File:Copyright Card Catalog Drawer.jpg"
# outlines in pixels of a copy 1280 wide
OUTER = [(70, 290), (105, 268), (97, 220), (275, 107), (320, 119), (360, 127), (400, 146), (450, 156), (500, 169), (540, 179), (600, 199),
         (650, 211), (705, 227), (728, 232), (757, 297), (850, 322), (890, 284), (960, 293), (1085, 317), (1098, 325), (1130, 293), (1181, 312),
         (1166, 400), (1153, 436), (1205, 448), (1219, 460), (1218, 480), (1162, 625), (1142, 640), (1115, 643), (1062, 624), (1018, 720),
         (965, 703), (85, 397)]
HOLE = [(1144, 462), (1188, 475), (1196, 486), (1146, 598), (1132, 607), (1112, 606), (1074, 592), (1100, 552), (1128, 520)]
CARDS = ([(97, 220), (275, 107), (320, 119), (360, 127), (400, 146), (450, 156), (500, 169), (540, 179), (600, 199), (650, 211), (705, 227),
          (728, 232), (790, 394), (702, 488), (600, 455), (500, 424), (270, 346), (112, 297)],
         [(890, 284), (960, 293), (1085, 317), (1098, 325), (1000, 490), (985, 572), (712, 490), (742, 452), (790, 400)])
FRONT = [(576, 372), (728, 234), (788, 394), (702, 486), (604, 456)]


# width of the drawer, its left and foot; the gavel's middle and size; where the dotted line starts, and its bend
LAYOUT = {"square": (57, 3.5, 58.5, 23, 14.5, 21, (32, 11), (1, 9)),
          "wide": (44, 3, 33.5, 54, 8.8, 15, (46.3, 5.4), (3, 3.2))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    im = tl.commons(DRAWER, WORK, 1280)
    wide, x0, foot, gx, gy, gs, start, bend = LAYOUT[shape]
    k = wide * S / 1150
    size = (round(1280 * k), round(853 * k))
    left, top = x0 * S - 70 * k, foot * S - 720 * k
    def area(*shapes):
        m = Image.new("L", size, 0)
        d = ImageDraw.Draw(m)
        for pts in shapes:
            d.polygon([(x * k, y * k) for x, y in pts], fill=255)
        return m
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 2.5)
    wood = tl.poster(g, (.42, .56), (b.p["m"], tl.mix(b.p["m"], b.p["s"], .6), b.p["s"]))
    cards = tl.poster(g, (.40, .55), (b.p["m"], tl.mix(b.p["m"], b.p["s"], .6), b.p["y"]))
    c = np.asarray(area(*CARDS)) > 127
    fine = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 1.6)
    cards[(fine < tl.soft(fine, 11) - .028) & (g > .5)] = b.p["m"]        # the edge of each card
    art = np.where(c[..., None], cards, wood).astype(np.uint8)
    face = np.asarray(area(FRONT)) > 127
    art[face] = b.p["y"]
    rows = Image.new("L", size, 0)                     # lines on the front card, in place of its typing
    for i in range(1, 8):
        u, v = 24 * i * .36, 24 * i
        ImageDraw.Draw(rows).line([((590 + u) * k, (359 + v) * k), ((714 + u) * k, (247 + v) * k)], fill=255, width=round(9 * k))
    inner = tl.soft(face.astype(np.float32), 14) > .93
    art[(np.asarray(rows) > 127) & inner] = b.p["m"]
    m = area(OUTER)
    ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in HOLE], fill=0)
    b.im.paste(Image.fromarray(tl.clean(art, 5)), (round(left), round(top)), m)
    at = lambda x, y: ((left + x * k) / S, (top + y * k) / S)
    gavel(b, gx, gy, gs)
    end = at(806, 330)                                  # the open place in the drawer
    b.curve(start, (end[0] + bend[0], bend[1]), (end[0], end[1] - 3), "m", 1.3 * gs / 21, 2.7 * gs / 21)
    return b.image()
