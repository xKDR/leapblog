"""Thumbnail for "Towards better enforcement by regulatory agencies in India" (2021-03-25).

Shows: an old traffic signal with one of its three lamps lit, beside three orders of a regulator.

Yellow: one lamp and one order in three, the third of SEBI's orders that were overruled for unfair
procedure. The article: "we found that 33% of SEBI orders were over-ruled on failure to adhere to
principles of natural justice", in the orders of the Securities Appellate Tribunal from October 2019 to
March 2020.

The real picture: a traffic signal in Weirton, West Virginia, United States. Photograph by Cutlass, 2025,
CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Traffic_light,_Weirton,_West_Virginia,_05-25-2025.jpg

Illustrative: the signal is American and is only a sign for enforcement; it is not in the article. In the
photograph the top lamp, the red one, was lit. Here the three lamps are drawn over and the middle one is
lit. The three orders are drawn and copy no real document.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/03/towards-better-enforcement-by"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A traffic signal in Weirton, West Virginia, United States. Photograph by Cutlass, 2025, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old traffic signal with the middle one of its three lamps lit yellow, beside three documents, one of them yellow."

WORK = tl.CACHE / "towards-better-enforcement-by"
S = tl.U * tl.SS
BOX = (100, 120, 884, 1254)                              # the signal, in a window of the photograph whose corner is at (1450, 720)
SIGNAL = [(458, 150), (470, 140), (550, 125), (552, 180), (566, 200), (560, 235), (512, 265), (512, 292), (530, 306), (585, 345), (640, 356), (700, 378),
          (680, 425), (680, 446), (868, 466), (864, 500), (835, 545), (820, 585), (750, 603), (712, 640), (682, 660), (684, 700), (874, 722),
          (870, 770), (842, 826), (775, 850), (725, 890), (722, 918), (684, 935), (686, 963), (878, 992), (874, 1030), (838, 1075), (770, 1105),
          (735, 1150), (710, 1184), (688, 1184), (706, 1196), (664, 1248), (292, 1244), (330, 1186), (306, 1188), (290, 1200), (268, 1186),
          (240, 1135), (190, 1108), (140, 1090), (118, 1040), (112, 985), (125, 970), (318, 956), (306, 934), (270, 930), (240, 890), (190, 850),
          (140, 838), (115, 790), (110, 720), (125, 712), (318, 694), (314, 672), (265, 668), (240, 625), (190, 598), (145, 585), (118, 540),
          (108, 470), (125, 460), (294, 436), (322, 372), (395, 350), (440, 318), (478, 292), (458, 262)]
LAMPS = ((516, 515, 103), (519, 780, 104), (529, 1040, 104))


def signal(p, tall, fine):
    """The signal in flat tones, `tall` cells high, with its outline as a mask; fine makes the smoothing smaller."""
    im = tl.commons("File:Traffic light, Weirton, West Virginia, 05-25-2025.jpg", WORK, None)
    im = im.crop((1450 + BOX[0], 720 + BOX[1], 1450 + BOX[2], 720 + BOX[3]))
    h = round(tall * S); k = h / im.height; w = round(im.width * k)
    im = im.resize((w, h), Image.LANCZOS)
    spot = lambda x, y: ((x - BOX[0]) * k, (y - BOX[1]) * k)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([spot(*q) for q in SIGNAL], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14 * fine)).point(lambda v: 255 if v > 127 else 0)
    g = tl.soft(np.asarray(im, np.float32)[..., 0] / 255, 6 * fine)  # in red light the yellow paint is pale
    art = Image.fromarray(tl.clean(tl.poster(g, (.3, .5, .74), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 15 if fine == 1 else 9))
    d = ImageDraw.Draw(art)
    for i, (x, y, r) in enumerate(LAMPS):
        (cx, cy), q = spot(x, y), r * k
        d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=p["y"] if i == 1 else p["m"])
    return art, m, k


def order(b, x, y, w, h, u, lines, k, ink):
    """An order: a page with a heading and lines of text, the last one short."""
    b.box(x, y, w, h, k)
    b.box(x + 2 * u, y + 1.9 * u, 4.5 * u, 1.1 * u, ink)
    for j in range(lines):
        b.box(x + 2 * u, y + (4.3 + j * 1.8) * u, (6.5 if j < lines - 1 else 4) * u, .8 * u, ink)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":                                # each order stands beside its lamp
        art, m, k = signal(b.p, 54, 1)
        b.im.paste(art, (round(5 * S), round(5 * S)), m)
        places = [(59 - 10.5, 5 + (y - BOX[1]) * k / S - 11 / 2, 10.5, 11, 1, 3) for y in (515, 780, 1045)]
    else:                                                # the three orders stand in a row, as large as the frame allows
        art, m, k = signal(b.p, 31.6, .62)
        b.im.paste(art, (round(3.4 * S), round(2.2 * S)), m)
        places = [(29 + i * 10.9, 9.6, 9.8, 16.8, .9333, 7) for i in range(3)]
    for i, (x, y, w, h, u, lines) in enumerate(places):
        order(b, x, y, w, h, u, lines, "y" if i == 1 else "m", "m" if i == 1 else "g")
    return b.image()
