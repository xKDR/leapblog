"""Thumbnail for "TRAI's consultation towards a net neutrality framework in India" (2017-01-23).

Shows: a real network plug. From its eight wires run eight lanes of data, drawn as square packets. Seven
lanes carry the same few packets, and one is packed full.

Yellow: the lane that is let through ahead of the others. The question in the article is how far an
internet company may favour some traffic: "blocking, degradation or prioritisation of specific traffic,
which often form the focus of the net neutrality debate."

The real picture: "Stecker RJ45 568B", the plug of a network patch cable. Photograph by Markus Bärlocher, 2014, CC0,
Wikimedia Commons. Cut out and recoloured, with its wires drawn over in the paper's colours.
https://commons.wikimedia.org/wiki/File:Stecker_RJ45_568B.jpg

Illustrative: in a real cable the wires work in pairs and do not each carry a different service. The
number of packets is invented.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/trais-consultation-towards-net"
PAPER = "blush"
KIND = "real picture"
CREDIT = "The plug of a network cable. Photograph by Markus Bärlocher, 2014, CC0, via Wikimedia Commons, changed."
ALT = "A network plug with eight lanes of square packets running out of it. One lane is yellow and packed full, the others are thinly filled."

WORK = tl.CACHE / "trais-consultation-towards-net"
S = tl.U * tl.SS

# traced on an enlargement of the photograph (1.5 times, its top 150 rows cut off)
RUBBER = [(-20, 202), (188, 208), (205, 148), (290, 138), (312, 142), (385, 132), (455, 134), (520, 128), (585, 124), (610, 118), (878, 86),
          (878, 526), (600, 508), (560, 502), (500, 500), (440, 494), (360, 488), (290, 480), (215, 470), (188, 440), (180, 398), (-20, 384)]
PLASTIC = [(876, 88), (1160, 80), (1185, 94), (1690, 74), (1718, 90), (1718, 140), (1706, 160), (1718, 180), (1718, 440), (1732, 462), (1728, 520),
           (1700, 528), (1180, 530), (876, 526)]
WIRES = [(1225, 205, 160), (1215, 235, 200), (1215, 262, 243), (1215, 290, 280), (1225, 318, 322), (1290, 366, 360), (1240, 400, 400), (1232, 447, 440)]
PINS = (1535, 1692)

# plug: x of the left edge, y of its middle, cells for each pixel of the tracing
LAYOUT = {"square": dict(plug=(-12.4, 32, .0300), bend=(40, 45.4), pitch=6.5, packet=2.5, gaps=(5.1, 2.95)),
          "wide": dict(plug=(-4.2, 18, .0240), bend=(37.6, 42), pitch=3.8, packet=1.9, gaps=(4.1, 2.25))}
FAVOURED = 2


def plug(b, x, cy, z):
    f = WORK / "sources" / "commons-stecker-rj45-568b.jpg"                 # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Stecker RJ45 568B.jpg", WORK, 1280)
    im = im.crop((0, 150, 1200, 560))
    k = z * S                                                            # pixels of the drawing for one of the tracing
    size = (round(1800 * k), round(615 * k))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 3)
    p, y = b.p, cy - 307 * z
    tones = ((RUBBER, (.37, .72), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"])),
             (PLASTIC, (.44, .56, .74), (tl.mix(p["m"], p["s"], .75), p["s"], p["q"], p["g"])))
    for part, cuts, cols in tones:
        mask = Image.new("L", size, 0)
        ImageDraw.Draw(mask).polygon([(u * k, v * k) for u, v in part], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 127 else 0)
        b.im.paste(Image.fromarray(tl.clean(tl.poster(g, cuts, cols), 9)), (round(x * S), round(y * S)), mask)
    ends = []
    for i, (x0, y0, y1) in enumerate(WIRES):
        c, w = ("y", 21 * z) if i == FAVOURED else ("m", 17 * z)
        b.line([(x + x0 * z, y + y0 * z), (x + (x0 + 150) * z, y + y1 * z), (x + PINS[1] * z, y + y1 * z)], w, c)
        ends.append((x + PINS[1] * z, y + y1 * z))
    return ends


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    ends = plug(b, *L["plug"])
    x0, x1 = L["bend"]
    cy, a = L["plug"][1], L["packet"]
    for i, (ex, ey) in enumerate(ends):
        y, mine = cy + (i - 3.5) * L["pitch"], i == FAVOURED
        c = "y" if mine else "m"
        b.line([(ex, ey), (x0, ey), (x1, y), (x1 + 1, y)], .62 if mine else .34, c)
        gap = L["gaps"][mine]
        x = x1 + 1
        while x < b.cols + 1:
            b.box(x, y - a / 2, a, a, c)
            x += gap
    return b.image()
