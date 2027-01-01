"""Thumbnail for "The three tiers of government in public health" (2020-08-17).

Shows: a real old medicine chest with three tiers of drawers under its jars, and a health cross in its
open lid.

Yellow: the three tiers of drawers, for the union, the states and the cities. The article: "every
function should be placed at the lowest level of government where it can possibly be performed".

The real picture: "French or Italian Medicine chest", Wellcome Collection, image M0020084, CC BY 4.0,
Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:French_or_Italian_Medicine_chest._Wellcome_M0020084.jpg

Changed: the health cross, the yellow and the black knobs are drawn, and the patterned lining of the lid
is painted over. The square leaves out the chest's two side wings. The wide picture shows them, in
their own tones, without the small latch rod that hangs from the left one; each wing has one small drawer of
its own, which is not part of the count.

Illustrative: the chest is European and not from the article. Its top tier has two drawers and the others
have one, as in the real chest; that means nothing.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/08/the-three-tiers-of-government-in-public"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("French or Italian medicine chest, 17th century. Photograph: Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "An old wooden medicine chest with a health cross in its open lid and three tiers of yellow drawers."

WORK = tl.CACHE / "the-three-tiers-of-government-in-public"

# outlines on the photograph, 1920 pixels wide
CHEST = [(622, 88), (898, 88), (900, 82), (1000, 82), (1002, 88), (1282, 88), (1278, 741), (1260, 746), (1306, 822), (1304, 1290),
         (1324, 1400), (1324, 1439), (575, 1439), (575, 1370), (592, 1366), (602, 1280), (606, 820), (622, 748), (624, 738)]
LEFT = [(109, 831), (127, 827), (128, 820), (187, 807), (200, 792), (225, 780), (260, 774), (290, 772), (303, 776), (317, 770), (318, 756),
        (340, 744), (341, 720), (348, 715), (370, 715), (387, 721), (387, 738), (397, 747), (397, 762), (388, 776), (405, 786), (413, 792),
        (408, 768), (415, 761), (427, 758), (426, 740), (450, 736), (474, 740), (474, 760), (488, 767), (487, 787), (481, 797), (500, 804),
        (562, 811), (562, 818), (584, 821), (580, 1298), (545, 1300), (380, 1251), (350, 1246), (320, 1254), (230, 1281), (150, 1302),
        (137, 1298), (107, 1298)]
RIGHT = [(1326, 826), (1417, 807), (1421, 792), (1421, 785), (1435, 777), (1434, 760), (1457, 753), (1483, 759), (1483, 777), (1502, 787),
         (1516, 782), (1513, 770), (1513, 762), (1525, 754), (1522, 732), (1547, 726), (1570, 732), (1570, 749), (1584, 760), (1584, 771),
         (1595, 776), (1596, 792), (1612, 804), (1616, 800), (1615, 795), (1617, 786), (1634, 780), (1632, 762), (1657, 756), (1683, 762),
         (1682, 781), (1700, 790), (1700, 807), (1696, 821), (1735, 832), (1742, 829), (1791, 842), (1847, 860), (1831, 907), (1841, 925),
         (1841, 940), (1831, 952), (1842, 985), (1832, 987), (1838, 1030), (1827, 1062), (1836, 1090), (1825, 1121), (1834, 1150),
         (1825, 1190), (1834, 1210), (1822, 1230), (1830, 1255), (1820, 1277), (1832, 1332), (1770, 1326), (1540, 1252), (1355, 1301),
         (1317, 1295)]
HINGES = [(584, 866, 606, 952), (582, 1160, 606, 1246), (1302, 869, 1322, 949), (1300, 1157, 1320, 1243)]


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, wide = b.p, shape == "wide"
    left, right = (90, 1865) if wide else (560, 1360)        # the part of the photograph that is used
    top, k = 86, (1590 if wide else 2680) / (1442 - 86)
    im = tl.commons("File:French or Italian Medicine chest. Wellcome M0020084.jpg", WORK, 1920).crop((left, 0, right, 1495))
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    dark = tl.mix(p["m"], p["s"], .5)
    pale = tl.mix(p["q"], p["g"], .35)
    art = Image.fromarray(tl.ramp(tl.soft(tl.lum(im), 1.5 if not wide else .9), ((.1, p["m"]), (.26, dark), (.46, p["s"]), (.72, pale))))
    d = ImageDraw.Draw(art)
    at = lambda x, y: ((x - left) * k, (y - top + 86) * k)
    box = lambda x0, y0, x1, y1, c: d.rectangle([*at(x0, y0), *at(x1, y1)], fill=c)
    box(672, 150, 1220, 660, p["m"])                         # the lining of the lid
    cx, cy, r, t = 946, 405, 190, 126
    box(cx - t / 2, cy - r, cx + t / 2, cy + r, p["g"])
    box(cx - r, cy - t / 2, cx + r, cy + t / 2, p["g"])
    for x0, y0, x1, y1 in ((655, 1006, 928, 1094), (974, 1006, 1245, 1098), (657, 1124, 1243, 1186), (665, 1290, 1240, 1367)):
        box(x0 - 5, y0 - 5, x1 + 5, y1 + 5, p["m"])
        box(x0, y0, x1, y1, p["y"])
    for x, y in ((795, 1050), (1107, 1052), (948, 1155), (948, 1328)):
        d.ellipse([*at(x - 21, y - 21), *at(x + 21, y + 21)], fill=p["m"])
    keep = Image.new("L", art.size, 0)
    m = ImageDraw.Draw(keep)
    m.polygon([at(*q) for q in CHEST], fill=255)
    if wide:
        for part in (LEFT, RIGHT):
            m.polygon([at(*q) for q in part], fill=255)
        for x0, y0, x1, y1 in HINGES:
            m.rectangle([*at(x0, y0), *at(x1, y1)], fill=255)
    middle = (977 if wide else 950) - left                   # what stands on the middle of the frame
    b.im.paste(art, (round(b.w - middle * k), round(b.h - (top + 1442) / 2 * k)), keep)
    return b.image()
