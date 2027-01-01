"""Thumbnail for "An annotated reading list on the Indian bankruptcy reform, 2018" (2018-08-14).

Shows: the card catalogue of a library, a long wall of small drawers. The wide picture takes a wider, lower
part of the same photograph and so colours six drawers that are whole within it.

Yellow: six drawers, one for each of the article's six headings. The article: "We have categorised the
articles and papers in themes that broadly reflect the evolution of the IBC reform process".

The real picture: "card catalog", photograph by Stuart Caie, 2009, CC BY 2.0, Wikimedia Commons. The reading
room and floor on the right are left out and the near labels are blank.
https://commons.wikimedia.org/wiki/File:2009_3962573662_card_catalog.jpg

Illustrative: the six drawers were chosen by eye. The picture says reading list, not bankruptcy.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/08/an-annotated-reading-list-on-indian"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Library card catalogue. Photograph by Stuart Caie, 2009, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "A long wall of library card catalogue drawers, six of them in yellow."
WORK = tl.CACHE / "an-annotated-reading-list-on-indian"

CATALOGUE = "File:2009 3962573662 card catalog.jpg"
# six drawer fronts, one for each of the article's six headings, in pixels of the photograph at 1920
DRAWERS = ([(366, 148), (762, 352), (758, 936), (364, 922)], [(775, 1022), (1014, 1017), (1016, 1470), (774, 1592)],
           [(1018, 20), (1164, 112), (1160, 500), (1016, 402)], [(1180, 572), (1284, 625), (1280, 940), (1178, 945)],
           [(1378, 995), (1446, 990), (1446, 1240), (1376, 1270)], [(1278, 1385), (1362, 1326), (1360, 1610), (1274, 1664)])
CARDS = ([(568, 342), (684, 387), (684, 494), (568, 448)], [(564, 1145), (675, 1126), (675, 1232), (564, 1260)],       # the near labels, left blank
         [(899, 498), (966, 518), (966, 602), (899, 580)], [(903, 1104), (965, 1093), (965, 1180), (903, 1192)],
         [(1090, 90), (1130, 110), (1130, 195), (1090, 165)], [(1102, 580), (1146, 596), (1146, 668), (1102, 655)],
         [(1093, 1072), (1138, 1064), (1138, 1134), (1093, 1142)], [(1091, 1570), (1135, 1546), (1135, 1612), (1091, 1638)])


# for the wide picture: six drawers that are whole within it, and the near labels left blank
WIDE_DRAWERS = (DRAWERS[3], DRAWERS[4], [(772, 372), (1012, 475), (1008, 945), (770, 940)],
                [(1017, 1016), (1171, 1009), (1168, 1398), (1016, 1440)], [(1450, 712), (1529, 755), (1528, 940), (1448, 942)],
                [(1535, 1002), (1586, 1000), (1586, 1166), (1535, 1182)])
WIDE_CARDS = (CARDS[0], CARDS[1], CARDS[2], CARDS[3], [(1093, 1072), (1138, 1064), (1138, 1134), (1093, 1142)],
              [(1102, 580), (1146, 596), (1146, 668), (1102, 655)], [(1224, 652), (1266, 672), (1266, 732), (1224, 718)])
# the right of the wall, in the photograph: past it the reading room, left out
EDGE = ((1358, 88), (1472, 300), (1691, 487), (1726, 576), (1807, 754), (1810, 1158), (1419, 1632), (1920, 1640), (1920, 80))


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    left, top, wide, high = (332, 90, 1540, 1540) if shape == "square" else (0, 362, 1920, 1080)
    size = b.im.size
    k = size[0] / wide
    im = tl.commons(CATALOGUE, WORK, 1920).crop((left, top, left + wide, top + high)).resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.soft(a[..., 0] * .6 + a[..., 1] * .4, 4)
    g = g - .8 * (tl.soft(g, 160) - .55)             # even light: the photograph is dark at its lower left

    def mask(shapes):
        m = Image.new("L", size, 0)
        for pts in shapes:
            ImageDraw.Draw(m).polygon([((x - left) * k, (y - top) * k) for x, y in pts], fill=255)
        return np.asarray(m) > 127
    cuts = (.36, .41, .74, .98)
    dark = tl.mix(p["m"], p["s"], .5)
    out = tl.poster(g, cuts, (p["m"], dark, p["s"], p["q"], p["g"]))
    lit = tl.poster(g, (.38,), (p["m"], p["y"]))
    six = mask(DRAWERS if shape == "square" else WIDE_DRAWERS)
    out[six] = lit[six]
    out = tl.clean(out, 11)
    out[mask(CARDS if shape == "square" else WIDE_CARDS)] = p["g"]
    if shape == "wide":
        out[mask([EDGE])] = p["g"]
        b.ground(out)
        return b.image()
    room = Image.fromarray(out)                      # the reading room behind and the table: left out
    ImageDraw.Draw(room).polygon([(v * 2, w * 2) for v, w in ((1066, -2), (1184, 218), (1412, 512), (1448, 588), (1532, 690), (1536, 1110), (1130, 1602), (1602, 1602), (1602, -2))],
                                 fill=p["g"])
    for card in (((937, 588), (965, 594), (965, 642), (937, 636)), ((1120, 975), (1146, 972), (1146, 1032), (1120, 1036)),
                 ((1036, 1354), (1058, 1341), (1058, 1402), (1036, 1415))):             # the labels of the three small yellow drawers
        ImageDraw.Draw(room).polygon([(v * 2, w * 2) for v, w in card], fill=p["g"])
    b.ground(np.asarray(room))
    return b.image()
