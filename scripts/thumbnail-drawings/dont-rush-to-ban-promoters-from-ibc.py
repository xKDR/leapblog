"""Don't rush to ban promoters from the insolvency process (November 2017).

Shows   The wheel of a real ship in rough water, in 1934, with nobody at it. The line of dots on the water is its
        course, which wanders.
Yellow  The wheel.
Finding A rule that bars every owner of a failed firm from buying it back would also turn away the people who
        can best save it: "Promoters are often in the best position to turn their firms around, and
        occasionally they are essential to that outcome."
The real picture: aboard a ship on the open sea off Iceland, the steering wheel and air vents, photograph by
Willem van de Poll, 1934, Van de Poll collection, National Archives of the Netherlands, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Aan_boord_van_een_schip_in_volle_zee_stuurrad_met_luchtkokers,_Bestanddeelnr_190-0420.jpg
Recoloured. The dotted course is drawn and invented, and the yellow is laid over the wheel in the photograph. The
ship stands for a firm in trouble, which the article calls "sinking companies"; the real ship was not in trouble as
far as we know.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/11/dont-rush-to-ban-promoters-from-ibc"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Aboard a ship on the open sea off Iceland. Photograph by Willem van de Poll, 1934, CC0, "
          "via Wikimedia Commons, changed.")
ALT = ("The deck of an old ship in rough water with nobody at the wheel. The wheel is yellow, "
       "and a line of dots wanders over the water to the horizon.")

TITLE = "File:Aan boord van een schip in volle zee stuurrad met luchtkokers, Bestanddeelnr 190-0420.jpg"
S = tl.U * tl.SS
WORK = tl.CACHE / "dont-rush-to-ban-promoters-from-ibc"
# on the square crop, 1600 wide: the rim (centre, outer and inner radii, and the part that is not hidden), spokes, handles
RIM = ((1063, 1035), (459, 445), (376, 366), (118, 412))
SPOKES = [[(1060, 650), (1105, 650), (1090, 842), (1052, 842)], [(806, 700), (852, 690), (974, 930), (944, 950)],
          [(660, 896), (676, 930), (946, 1070), (946, 1026)], [(650, 1150), (660, 1190), (822, 1160), (945, 1120), (945, 1094)],
          [(1322, 734), (1362, 770), (1282, 852), (1254, 842)]]
HANDLES = [[(1070, 470), (1080, 453), (1105, 453), (1117, 470), (1108, 545), (1122, 606), (1054, 606), (1071, 550)],
           [(717, 572), (730, 556), (752, 562), (776, 610), (812, 668), (770, 700), (768, 660), (745, 630)],
           [(521, 850), (532, 833), (552, 838), (598, 866), (652, 880), (626, 930), (584, 890), (540, 870)]]
# the canvas bag that hangs in front of the wheel
BAG = [(560, 1338), (640, 1350), (690, 1390), (780, 1422), (860, 1403), (950, 1366), (1032, 1420), (1032, 1620), (500, 1620), (500, 1360)]
# the crop: left, top and width on a copy 960 wide
CROP = {"square": (90, 150, 870), "wide": (0, 346, 960)}
# the course over the water, on the square crop, from the ship to the horizon
COURSE = [(470, 790), (500, 690), (610, 620), (640, 545), (540, 480), (500, 420), (620, 375), (800, 370), (890, 340), (820, 305), (700, 290), (640, 270)]


def draw(shape):
    b = tl.Board(shape, PAPER)
    f = next((WORK / "sources").glob("commons-aan-boord-van-een-schip*"), None)
    im = Image.open(f).convert("RGB") if f else tl.commons(TITLE, WORK, 1920)
    k = im.size[0] / 960
    x, y, w = CROP[shape]
    h = w * b.h / b.w
    g = np.asarray(Image.fromarray((tl.lum(im) * 255).astype(np.uint8)).crop([round(v * k) for v in (x, y, x + w, y + h)])
                   .resize((b.w * tl.SS, b.h * tl.SS), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    p = b.p
    a = tl.clean(tl.poster(g, (.2, .42, .76), (p["m"], p["s"], p["q"], p["g"])), 11)
    b.ground(a)
    scale = b.w * tl.SS / w
    at = lambda u, v: ((90 + u * .54375 - x) * scale, (150 + v * .54375 - y) * scale)
    (cx, cy), (rx, ry), (sx, sy), (a0, a1) = RIM
    t = np.radians(np.linspace(a0, a1, 300))
    parts = [[(cx + rx * np.cos(v), cy + ry * np.sin(v)) for v in t] + [(cx + sx * np.cos(v), cy + sy * np.sin(v)) for v in t[::-1]]]
    wheel = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(wheel)
    for q in parts + SPOKES + HANDLES:
        d.polygon([at(*v) for v in q], fill=255)
    d.polygon([at(*v) for v in BAG], fill=0)
    wheel = wheel.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 127 else 0)
    edge = wheel.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(9))
    b.im.paste(p["m"], (0, 0, *b.im.size), edge)
    b.im.paste(p["y"], (0, 0, *b.im.size), wheel)
    q = np.array(COURSE, float)                                              # a smooth line through the points, as dots that shrink with distance
    for _ in range(4):
        q = np.concatenate([q[:1]] + [np.stack([.75 * u + .25 * v, .25 * u + .75 * v]) for u, v in zip(q, q[1:])] + [q[-1:]])
    run = np.insert(np.cumsum(np.hypot(*np.diff(q, axis=0).T)), 0, 0)
    v = 0
    while v < run[-1]:
        px, py = np.interp(v, run, q[:, 0]), np.interp(v, run, q[:, 1])
        size = 7 + 19 * (py - 270) / 520                                     # in the same units as the crop
        cx, cy = (z / S for z in at(px, py))
        s = size * .54375 * scale / S
        if cy > 1.7:                                                         # the wide one has no horizon, so the line stops short of the edge
            b.box(cx - s / 2, cy - s / 2, s, s)
        v += size * 2
    return b.image()
