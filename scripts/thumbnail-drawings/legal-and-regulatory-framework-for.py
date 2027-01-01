"""Legal and regulatory framework for laboratory testing in India: A case study for Covid-19 (3 July 2020).

Shows   A laboratory microscope, from a photograph, with a large drawn padlock closed round its arm. The laboratory
        is there, but it may not be used.
Yellow  The padlock: the approvals and limits that kept private laboratories from testing.
Finding "This has resulted in non-utilisation of a bulk of the testing capacity for SARS-CoV-2 in India so far."
Picture A compound microscope. Photograph by Acagastya, CC0, Wikimedia Commons,
        File:Compound Microscope (cropped).JPG
Illustrative  The microscope stands for laboratories in general; Covid-19 tests are not done with one. The padlock
        counts nothing.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/07/legal-and-regulatory-framework-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A compound microscope. Photograph by Acagastya, 2014, CC0, via Wikimedia Commons, changed."
ALT = "A laboratory microscope with a large yellow padlock closed round its arm."
WORK = tl.CACHE / "legal-and-regulatory-framework-for"
S = tl.U * tl.SS
SCOPE = "File:Compound Microscope (cropped).JPG"
# the outline of the microscope, part by part, on a copy 1280 wide, and the holes in it
PARTS = [
    [(336, 122), (472, 122), (470, 390), (546, 418), (546, 434), (562, 436), (590, 438), (640, 440), (680, 460), (800, 460), (802, 478), (860, 512),
     (930, 572), (990, 645), (1040, 740), (1078, 840), (1100, 930), (1110, 1030), (1108, 1130), (1092, 1220), (1072, 1300), (1040, 1368),
     (1005, 1424), (1055, 1552), (1086, 1641), (818, 1641), (818, 1582), (668, 1582), (668, 1634), (606, 1630), (604, 1316), (510, 1312), (272, 1312), (272, 1276),
     (326, 1274), (364, 1204), (440, 1204), (466, 1274), (660, 1272), (660, 1242), (560, 1240), (530, 1214), (530, 1180), (120, 1176), (118, 1128), (280, 1126),
     (282, 1110), (380, 1108), (384, 1078), (364, 1074), (362, 970), (350, 964), (350, 940), (316, 926), (300, 940), (276, 950), (246, 1028), (222, 1028), (212, 1042),
     (140, 1010), (140, 990), (150, 956), (194, 884), (204, 856), (180, 812), (196, 794), (280, 812), (280, 434), (262, 432), (264, 414), (338, 388)],
    [(298, 1312), (506, 1312), (506, 1354), (526, 1356), (524, 1390), (512, 1392), (510, 1416), (482, 1418), (478, 1410), (362, 1412), (362, 1432), (350, 1432),
     (348, 1410), (326, 1410), (322, 1392), (280, 1390), (280, 1354), (298, 1354)],
    [(304, 1590), (320, 1552), (380, 1500), (450, 1458), (510, 1448), (532, 1462), (528, 1500), (570, 1506), (604, 1522), (604, 1552), (572, 1560), (540, 1568),
     (460, 1556), (400, 1600), (330, 1618), (308, 1608)],
    [(274, 1650), (290, 1642), (1206, 1642), (1220, 1654), (1220, 1738), (274, 1738)],
    [(218, 1284), (274, 1282), (274, 1310), (220, 1310)], [(668, 1610), (750, 1610), (750, 1645), (668, 1645)], [(732, 1580), (752, 1580), (752, 1645), (732, 1645)],
    [(286, 1184), (328, 1184), (326, 1274), (282, 1274), (282, 1246), (296, 1240), (286, 1220)], [(1066, 1296), (1156, 1254), (1168, 1282), (1070, 1318)],
]
HOLES = [
    [(472, 826), (560, 824), (564, 858), (648, 866), (656, 886), (820, 888), (838, 856), (872, 846), (912, 862), (952, 910), (976, 980), (984, 1060), (976, 1140),
     (954, 1200), (926, 1226), (880, 1226), (850, 1206), (862, 1170), (852, 1120), (800, 1108), (762, 1114), (746, 1124), (746, 1010), (776, 984), (776, 954),
     (676, 954), (676, 980), (700, 1008), (708, 1014), (708, 1122), (676, 1122), (676, 1078), (640, 1064), (640, 1012), (672, 980), (672, 950), (598, 946),
     (598, 890), (606, 866), (572, 866), (572, 890), (582, 896), (582, 944), (570, 948), (572, 982), (598, 984), (608, 1012), (608, 1062), (592, 1074), (556, 1074),
     (518, 1064), (496, 1066), (494, 1114), (476, 1110), (474, 1072), (438, 1072), (434, 1076), (448, 1070), (448, 968), (464, 962), (464, 938), (480, 930), (478, 880), (470, 850)],
]
# the microscope's left and top in cells, and its size (1 in the square, where it stands 54 cells high)
LAYOUT = {"square": (11.2, 4.8, 1), "wide": (19.25, 1.55, .61)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    x0, y0, f = LAYOUT[shape]
    im = tl.commons(SCOPE, WORK, 1280)
    k = 54 * f * S / 1620
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    for i, q in enumerate(PARTS):
        if i == 0:                                       # the curve of the arm, made smooth between its points
            a, z = q.index((800, 460)) + 2, q.index((1005, 1424))
            q = q[:a] + [tuple(v) for v in tl.drawing_tools().smooth(q[a:z + 1])] + q[z + 1:]
        d.polygon(q, fill=255)
    for q in HOLES:
        d.polygon(q, fill=0)
    box = (110, 116, 1230, 1744)
    size = (round(1120 * k), round(1628 * k))
    im, m = im.crop(box).resize(size, Image.LANCZOS), m.crop(box).resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(3 * f))
    m = m.point(lambda v: 255 if v > 127 else 0)
    g = tl.soft(tl.lum(im), 5 * f)
    out = tl.clean(tl.poster(g, (.3, .45, .62), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 13 if f > .8 else 9)
    at = (round(x0 * S), round(y0 * S))
    b.im.paste(Image.fromarray(out), at, m)

    X = lambda v: x0 + (v - 11.2) * f                    # the square's cells, moved to this shape
    Y = lambda v: y0 + (v - 4.8) * f
    lx, ly, lw, lh = 35.5, 36.5, 17, 14.5
    c, r, t = lx + lw / 2, lw * .31, lw * .15
    cy = ly - r * 1.1
    B = lambda u, v, w, h, col: b.box(X(u), Y(v), w * f, h * f, col)
    for grow, col in ((.7, "g"), (0, "y")):              # the padlock, with a thin margin of paper
        R = r + t / 2 + grow
        b.dot(X(c), Y(cy), R * f, col)
        B(c - R, cy, 2 * R, r * 1.1 + 1, col)
        B(lx - grow, ly - grow, lw + 2 * grow, lh + 2 * grow, col)
    # inside the shackle the arm of the microscope shows through
    layer = Image.new("L", b.im.size, 0)
    dd = ImageDraw.Draw(layer)
    R = r - t / 2
    dd.ellipse([X(c - R) * S, Y(cy - R) * S, X(c + R) * S, Y(cy + R) * S], fill=255)
    dd.rectangle([X(c - R) * S, Y(cy) * S, X(c + R) * S - 1, Y(ly) * S - 1], fill=255)
    under = Image.new("RGB", b.im.size, p["g"])
    under.paste(Image.fromarray(out), at, m)
    b.im.paste(under, (0, 0), layer)
    for j, half in enumerate((1.5, 2.5, 2.5, 2.5, 1.5, 1, 1, 1)):  # the keyhole, in square pixels
        B(c - half, ly + 3.4 + j, 2 * half, 1.02, "m")
    return b.image()
