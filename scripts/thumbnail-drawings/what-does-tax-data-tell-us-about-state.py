"""Thumbnail for "What does the tax data tell us about the state of the economy?" (2017-01-16).

Shows: a real old petrol pump beside two stacks of squares. Each square is one percentage point of the
rise in excise duty over the year before: about 45 points in April to October 2016, and about 34 in
November. Excise duty comes mostly from petrol, diesel and crude oil.

Yellow: the part of the rise that came from higher duty rates, and the petrol in the glass of the pump.
The four black squares are what is left, the part that could speak of a growing economy. In November
there is none. The article: "With ARM 45, 33.7 ... Without ARM (estimate) 4.22, 0", where ARM is the
extra money from higher rates. The squares are rounded: 45 is 41 and 4, and 33.7 is 34 and 0.

The real picture: "Visible gas pump, Centreville, Alabama", photograph by John Margolies, 1979, John Margolies
Roadside America photograph archive, Library of Congress, public domain, Wikimedia Commons. Cut out and
recoloured. https://commons.wikimedia.org/wiki/File:Visible_gas_pump,_Centreville,_Alabama_LCCN2017707804.tif

Illustrative: the pump is an American one and stands for petrol. How full its glass is means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/what-does-tax-data-tell-us-about-state"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("An old petrol pump in Centreville, Alabama. Photograph by John Margolies, 1979, Library of Congress, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old petrol pump with yellow petrol in its glass, beside two tall stacks of yellow squares. Only the first "
       "stack has a few black squares at its foot.")

WORK = tl.CACHE / "what-does-tax-data-tell-us-about-state"
S = tl.U * tl.SS


def upper(pts):                                                           # traced on two enlargements of the photograph
    return [(200 + x / 2, 150 + y / 2) for x, y in pts]


def lower(pts):
    return [(200 + x / 1.6833, 900 + y / 1.6842) for x, y in pts]


PUMP = [upper([(692, 85), (720, 70), (800, 66), (850, 74), (872, 95), (870, 130), (838, 148), (832, 215), (920, 232), (990, 262), (1030, 300),
               (1040, 340), (1025, 375), (1001, 395), (999, 935), (1013, 950), (1010, 975), (985, 995), (900, 1015), (845, 1018), (842, 1050),
               (836, 1060), (830, 1600)])
        + lower([(697, 0), (697, 180), (707, 228), (697, 235), (700, 330), (715, 530), (745, 800), (765, 900), (800, 940), (845, 960),
                 (850, 1040), (880, 1300), (890, 1330), (892, 1410), (950, 1445), (950, 1465), (880, 1490), (700, 1500), (500, 1495),
                 (380, 1480), (310, 1460), (345, 1420), (345, 1320), (360, 1290), (385, 1050), (400, 960), (450, 930), (480, 890),
                 (515, 710), (550, 480), (568, 235), (572, 180), (578, 0)])
        + upper([(697, 1050), (695, 1030), (702, 1005), (640, 1015), (570, 1026), (522, 1024), (518, 1003), (500, 1003), (440, 1000),
                 (385, 1020), (330, 1000), (310, 992), (290, 990), (288, 1010), (248, 1010), (250, 975), (270, 958), (310, 950), (440, 950),
                 (500, 952), (525, 940), (546, 920), (550, 395), (515, 365), (508, 330), (520, 295), (570, 255), (640, 232), (725, 215),
                 (722, 140), (692, 125)]),
        upper([(570, 1240), (590, 1238), (620, 1265), (635, 1300), (665, 1330), (668, 1360), (690, 1345), (708, 1350), (705, 1380), (680, 1390),
               (665, 1415), (665, 1450), (682, 1475), (675, 1500), (655, 1515), (657, 1605), (580, 1605), (575, 1580), (585, 1500),
               (592, 1430), (580, 1400), (600, 1370), (590, 1345), (605, 1320), (600, 1285), (572, 1255)]),
        lower([(490, 60), (550, 60), (540, 165), (500, 165)]),
        lower([(785, 900), (800, 880), (830, 880), (915, 888), (940, 930), (930, 945), (895, 940), (895, 975), (930, 985), (930, 1010),
               (890, 1025), (892, 1200), (900, 1215), (895, 1255), (875, 1270), (868, 1200), (858, 1030), (845, 1000), (845, 935),
               (815, 928), (790, 920)])]
HOSE = (upper([(266, 1010), (264, 1100), (257, 1280), (238, 1450), (222, 1600)])
        + lower([(183, 250), (150, 480), (115, 740), (80, 900), (63, 1050), (75, 1170), (150, 1290), (230, 1410), (290, 1450), (322, 1420),
                 (325, 1250), (335, 1080), (385, 850), (420, 650), (450, 500), (490, 330), (515, 160)]))
GLASS = upper([(577, 402), (640, 340), (720, 316), (800, 308), (900, 327), (973, 402), (973, 905), (900, 890), (790, 882), (650, 888), (577, 905)])
RODS = [upper([(558, 395), (553, 920)]), upper([(652, 310), (648, 892)]), upper([(796, 290), (792, 884)]), upper([(927, 315), (926, 897)]),
        upper([(997, 372), (996, 935)])]
X0, Y0, X1, Y1 = 222, 176, 768, 1796

# pump: x, foot, height; grid: x, base, size of a square, its pitch; across: squares in a row
LAYOUT = {"square": dict(pump=(7, 57.6, 51.6), stacks=((32.2, 57.6), (48.1, 57.6)), cell=3, across=3, lie=False),
          "wide": dict(pump=(5, 32, 28.4), stacks=((21.6, 15.6), (21.6, 32)), cell=3.2, across=4, lie=True)}


def pump(b, x, foot, h):
    f = WORK / "sources" / "commons-visible-gas-pump-centreville-alabama-lccn2017707804.jpg"       # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Visible gas pump, Centreville, Alabama LCCN2017707804.tif", WORK, 1280)
    k = h * S / (Y1 - Y0)
    size = (round((X1 - X0) * k), round((Y1 - Y0) * k))
    a = np.asarray(im.crop((X0, Y0, X1, Y1)).resize(size, Image.LANCZOS), np.float32) / 255
    g = tl.soft(a[..., 0] * .5 + a[..., 1] * .3 + a[..., 2] * .2, 3)       # the red paint comes out in the middle tones
    at = lambda pts: [((u - X0) * k, (v - Y0) * k) for u, v in pts]
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    for part in PUMP:
        d.polygon(at(part), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 127 else 0)
    p = b.p
    tones = Image.fromarray(tl.clean(tl.poster(g, (.24, .36, .47), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9))
    d = ImageDraw.Draw(tones)
    d.polygon(at(GLASS), fill=p["y"])
    for rod in RODS:
        d.line(at(rod), fill=p["m"], width=round(7 * k))
    where = (round(x * S), round(foot * S - size[1]))
    hose = [(where[0] / S + u / S, where[1] / S + v / S) for u, v in at(tl.drawing_tools().smooth(HOSE, 6))]
    b.line(hose, 19 * k / S, "m")
    b.im.paste(tones, where, mask)
    b.line(hose[-18:], 19 * k / S, "m")


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    c, n = L["cell"], L["across"]
    for (x, y), rates, left in zip(L["stacks"], (41, 34), (4, 0)):
        for i in range(rates + left):
            u, v = (i // n, n - 1 - i % n) if L["lie"] else (i % n, i // n)
            b.box(x + u * c, (y - (v + 1) * c + .45), c - .45, c - .45, "m" if i < left else "y")
    if L["lie"]:
        b.box(4.4, 32, 55.2, .7)
    else:
        b.box(5, 57.6, 54, .8)
    pump(b, *L["pump"])
    return b.image()
