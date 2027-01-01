"""Energy transition investment in India and in the world (30 March 2022).

Shows   A wind turbine above the palms in Tamil Nadu, with a stack of coins beside it that is only part built.
Yellow  The 4 coins that are there, out of 15: the $14 billion that India put into the energy transition in 2021,
        of the $53 billion that its share of the world's emissions calls for. The dotted outline is the other 11.
Finding "If we relate this to the Indian share in world CO2 emissions of 7%, this should be at $53 billion. By these
        two normative yardsticks, then, energy transition investment in India needs to be 1.6 or 3.8 times bigger
        than it is." 4 in 15 is rounded from 14 in 53 (26.7 and 26.4 per cent). By the article's other yardstick, the
        share of world GDP, the gap is smaller: $14 billion of $23 billion.
Picture "A windmill farm closeup Tamil Nadu India", at Udumalpet, seen from the highway between Coimbatore and
        Palani, photographed by Thangaraj Kumaravel on 21 July 2011, CC BY 2.0, Wikimedia Commons, File:A windmill farm
        closeup Tamil Nadu India.jpg. The blades and the machine house are drawn again over the photograph, where
        they stand in it; the tip of the upper blade, just outside the photograph, is added.
Left out The smaller turbines and trees far off on the left, a cow, and a painted house, which goes into the trees.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/03/energy-transition-investment-in-india"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A wind turbine near Udumalpet, Tamil Nadu. Photograph by Thangaraj Kumaravel, 2011, CC BY 2.0, "
          "via Wikimedia Commons, changed.")
ALT = ("A wind turbine above palm trees in Tamil Nadu, beside a stack of four yellow coins inside a dotted outline "
       "that has room for fifteen.")

WORK = tl.CACHE / "energy-transition-investment-in-india"
S = tl.U * tl.SS


def coins(b, x, foot, w, n, h, gap):
    """A stack of n coins seen from the side, each with three dark marks on its rim."""
    for i in range(n):
        y = foot - (i + 1) * (h + gap)
        b.box(x + .5, y, w - 1, h, "y"); b.box(x, y + .4, w, h - .8, "y")
        for f in (.25, .5, .75):
            b.box(x + w * f - .25, y + .5, .5, h - 1, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:A windmill farm closeup Tamil Nadu India.jpg", WORK, 1920)
    # the window on the photograph, in its pixels, with sky added above and, in the wide picture, on the left
    X0, Y0, NW, NH = (330, -95, 1270, 1270) if shape == "square" else (1920 - 2240, -98, 2240, 1260)
    k = b.w * tl.SS / NW
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    dark = g < .47
    dark[330:930, 1215:1335] = g[330:930, 1215:1335] < .6
    dark[:, :884] = False                                 # the far turbines and trees are left out
    dark[1118:] = False
    tower = np.zeros_like(dark); tower[330:930, 1215:1335] = True
    dark[:780][~tower[:780]] = False
    m = Image.fromarray((dark * 255).astype(np.uint8))
    d = ImageDraw.Draw(m)
    d.rectangle([1040, 1000, 1500, 1118], fill=255)        # the painted house goes into the trees
    d.rectangle([890, 1085, 1920, 1118], fill=255)

    def lay(mask, blur, cut):
        big = Image.new("L", (NW, NH), 0)
        big.paste(mask.crop((X0, 0, X0 + NW, 1275)), (0, -Y0))
        return big.resize(b.im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur)).point(lambda v: 255 if v > cut else 0)
    q = lambda x, y: ((x - X0) * k / S, (y - Y0) * k / S)
    ground = q(0, 1116)[1]
    b.box(0, ground, b.cols, b.rows - ground, "s")
    b.im.paste(p["m"], (0, 0), lay(m, 1.5, 118))
    lit = ((g > .2) & (g < .47) & dark).astype(np.float32); lit[:780] = 0; lit[1000:] = 0   # the light on the palms
    lit[:930, 1215:1335] = 0
    b.im.paste(tl.mix(p["m"], p["s"], .5), (0, 0), lay(Image.fromarray((tl.soft(lit, 1.5) * 255).astype(np.uint8)), 2, 150))
    for pts in ([(1306, -6), (1309, 0), (1292, 75), (1275, 190), (1259, 318), (1235, 320), (1239, 262), (1262, 150), (1284, 60)],
                [(1238, 328), (1262, 332), (1300, 358), (1345, 415), (1396, 478), (1388, 483), (1330, 430), (1275, 380), (1240, 346)],
                [(1224, 334), (1242, 342), (1232, 384), (1196, 450), (1150, 515), (1111, 569), (1108, 562), (1138, 492), (1176, 412), (1212, 356)],
                [(1245, 318), (1338, 324), (1346, 334), (1345, 356), (1334, 367), (1300, 364), (1250, 348)]):
        b.poly([q(*c) for c in pts], "m")
    b.dot(*q(1238, 332), 1270 / NW * b.cols / 64, "m")
    # one stack: 4 coins there, the other 11 a dotted outline
    foot, t = ground, .75
    w, h, gap, x = (15, 1.75, .55, 6) if shape == "square" else (17, 1.5, .5, 9)
    step = h + gap
    coins(b, x, foot, w, 4, h, gap)
    top, low = foot - 15 * step, foot - 4 * step - .55
    nx, ny = (9, 15) if shape == "square" else (10, 14)
    for i in range(nx + 1):
        b.box(x + i * (w - t) / nx, top, t, t)
    for j in range(1, ny + 1):
        for xx in (x, x + w - t):
            b.box(xx, top + j * (low - t - .5 - top) / ny, t, t)
    return b.image()
