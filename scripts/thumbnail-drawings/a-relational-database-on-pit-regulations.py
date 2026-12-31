"""Mapping insider trading laws: A database for SEBI's Prevention of Insider Trading Regulations (14 February 2025).

Shows   A stock ticker, the machine that once printed share prices, with a paper tape carrying twelve
        marks. In the wide picture the tape runs out of the machine to the left.
Yellow  The tape. Its twelve marks are the twelve amendments.
Finding "Regulations, 2015 (PIT Regulations), which has been amended 12 times between 2018 and 2024."
Picture Edison's ticker for the Gold and Stock Telegraph Company, in the Henry Ford Museum, Dearborn:
        photograph by H. Zimmer, 2004, CC BY 3.0 (his own upload, also GFDL), Wikimedia Commons:
        File:Edison Stock Telegraph Ticker.jpg
        The machine is cut out of its case and recoloured; the tape and its marks are drawn.
Rights  The option the editor picked used File:Thomas Edison stock ticker NMAH-JN2014-3625.jpg. Its page
        calls it public domain "in the United States" only, and the notice inside the file says it "may
        be protected by international copyright laws", so this photograph took its place.
Note    The machine is not in the article: it stands for the share market.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/02/a-relational-database-on-pit-regulations"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Edison stock ticker, Henry Ford Museum, Dearborn: photograph by H. Zimmer, CC BY 3.0, via Wikimedia Commons, changed."
ALT = "An old stock ticker machine with a yellow paper tape that carries twelve black marks."
WORK = tl.CACHE / "a-relational-database-on-pit-regulations"
TICKER = "File:Edison Stock Telegraph Ticker.jpg"

smooth = lambda pts: [tuple(q) for q in tl.drawing_tools().smooth(pts)]

# The outline of the machine, traced on the full-size photograph (its left 300 pixels cut off).
REEL = [(964, 97, 1480, 581), (962, 60, 1468, 540)]          # the reel of paper: its front, and its back edge (ellipses)
SKIRT = [(189, 963), (150, 1000), (121, 1045), (103, 1085), (94, 1135), (93, 1180), (99, 1220), (114, 1254), (141, 1291), (181, 1333), (231, 1370),
         (291, 1403), (361, 1430), (471, 1455), (640, 1479), (750, 1481), (900, 1470), (1070, 1435), (1145, 1415), (1220, 1380), (1274, 1340),
         (1323, 1294), (1353, 1250), (1368, 1200), (1373, 1145), (1368, 1100), (1353, 1056), (1326, 1007), (1289, 967), (1268, 951)]
BODY = [(975, 325), (950, 322), (925, 342), (916, 370), (924, 395), (950, 402), (868, 402), (850, 376), (795, 374), (768, 400), (768, 440), (752, 465),
        (715, 487), (600, 480), (575, 500), (568, 515), (553, 508), (535, 520), (537, 550), (518, 565), (516, 600), (500, 645), (480, 632), (415, 634),
        (400, 655), (400, 725), (302, 728), (289, 745), (289, 770), (263, 785), (261, 806), (268, 818), (244, 830), (243, 850), (225, 852), (201, 898), (188, 948), *smooth(SKIRT), (1269, 915),
        (1255, 870), (1225, 828), (1190, 792), (1182, 760), (1168, 748), (1176, 722), (1165, 690), (1146, 686),
        (1095, 662), (1076, 680), (1073, 622), (1052, 604), (1008, 606), (1060, 576), (1112, 538), (1160, 470), (1160, 400)]
GAP = [(858, 540), (925, 505), (972, 494), (1020, 512), (985, 542), (930, 562), (880, 572)]     # daylight between the two arms
ROD = [[(788, 189), (975, 233), (975, 242), (788, 195)], [(1470, 357), (1640, 411), (1637, 418), (1470, 366)]]


def machine(b, width, left, top):
    """The ticker cut out of its museum case and laid in flat tones, `width` cells wide."""
    p = b.p
    im = tl.commons(TICKER, WORK, None).convert("L").crop((300, 0, 2048, 1536))
    keep = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(keep)
    for part in [BODY, *ROD]:
        d.polygon(part, fill=255)
    d.polygon(GAP, fill=0)
    for part in REEL:
        d.ellipse(part, fill=255)
    x0, y0, x1, y1 = 88, 54, 1644, 1490
    k = width * 50 / (x1 - x0)
    size = (round(width * 50), round((y1 - y0) * k))
    im, keep = (z.crop((x0, y0, x1, y1)).resize(size, Image.LANCZOS) for z in (im, keep))
    g = tl.soft(np.asarray(im, np.float32) / 255, 3)
    art = tl.clean(tl.poster(g, (.24, .42, .60), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), 7)
    m = np.clip((tl.soft(np.asarray(keep, np.float32) / 255, 3) - .35) / .3, 0, 1)[..., None]
    arr = np.asarray(b.im).copy()
    x, y = round(left * 50), round(top * 50)
    part = arr[y:y + size[1], x:x + size[0]]
    part[:] = (part * (1 - m) + art * m).astype(np.uint8)
    b.ground(arr)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        machine(b, 52.5, 6.4, 3.4)
        y = 53.6                                           # the tape, across the foot, as in the picked option
        b.box(0, y, 64, 6, "y")
        for i in range(12):
            b.box(3.4 + i * 4.93, y + 1.6, 2.9, 2.8, "m")
    else:
        y = 15.4                                           # here the tape runs out of the machine, to the left
        b.box(0, y, 36, 4.6, "y")
        for i in range(12):
            b.box(1.2 + i * 2.6, y + 1.3, 1.6, 2, "m")
        machine(b, 34, 28.6, 2.3)
    return b.image()
