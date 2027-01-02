"""Thumbnail for "Measuring outputs v. outcomes: Did the restriction on foreign investment in Rupee-debt
work?" (2017-01-06).

Shows: an old engraving of an electric lamp whose switch has been turned. The lamp has not lit: its rays
are only dotted.

Yellow: the switch, which is the rule the Reserve Bank made in February 2015. Making the rule is the output. The light
that did not come is the outcome. The article: "Our ex-post impact analysis of the intervention ... finds
no evidence of having achieved its intended outcome of channelising foreign capital from the short to
long end of the corporate bond market."

The real picture: "The Edison Incandescent Lamp detached from and screwed in socket", engraving, 1883,
maker not known, public domain, Wikimedia Commons. The right-hand lamp is cut out and recoloured, and
its switch is drawn over, larger than it was.
https://commons.wikimedia.org/wiki/File:The_Edison_Incandescent_Lamp_detached_from_and_screwed_in_socket.jpg

Illustrative: the lamp is a picture of cause and effect and is not in the article.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/measuring-outputs-v-outcomes-did"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The Edison incandescent lamp, engraving, 1883, maker not known, public domain, via Wikimedia Commons, changed: "
          "the switch is drawn larger.")
ALT = "An old electric lamp whose yellow switch has been turned. The lamp is dark, and its rays are only dotted lines."

WORK = tl.CACHE / "measuring-outputs-v-outcomes-did"
S = tl.U * tl.SS
X0, Y0, X1, Y1 = 830, 170, 1100, 912                                     # the right-hand lamp, on a copy 1280 wide
GLASS = [(961, 212), (1000, 220), (1035, 245), (1060, 290), (1070, 345), (1064, 400), (1045, 460), (1022, 520), (1008, 580), (1002, 655),
         (918, 655), (915, 590), (900, 530), (875, 470), (853, 400), (845, 345), (853, 290), (878, 248), (920, 220)]

# lamp: middle, foot, cells for each pixel of the copy; rays: how far from the middle of the bulb they start and end
LAYOUT = {"square": dict(size=.8, lamp=(32, 57.6, .0618), rays=(10.6, 17.6), ground=(12, 40)),
          "wide": dict(size=.55, lamp=(32, 32, .0305), rays=(6, 9.6), ground=(12, 40))}


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    cx, foot, z = L["lamp"]
    f = WORK / "sources" / "commons-the-edison-incandescent-lamp-detached-from-and-screwed-in-so.jpg"   # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else \
        tl.commons("File:The Edison Incandescent Lamp detached from and screwed in socket.jpg", WORK, 1280)
    im = im.crop((X0, Y0, X1, Y1))
    k = z * S
    size = (round((X1 - X0) * k), round((Y1 - Y0) * k))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 2.5)
    at = lambda pts: [((u - X0) * k, (v - Y0) * k) for u, v in pts]
    glass = Image.new("L", size, 0)
    ImageDraw.Draw(glass).polygon(at(tl.drawing_tools().smooth(GLASS + GLASS[:1], 8)), fill=255)
    solid = Image.fromarray(((g < .90) * 255).astype(np.uint8))           # everything but the paper, without its gaps
    edge = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    edge.paste(solid, (1, 1))
    edge.paste(255, (1, 1), glass)
    ImageDraw.floodfill(edge, (0, 0), 90)
    mask = Image.fromarray(((np.asarray(edge)[1:-1, 1:-1] != 90) * 255).astype(np.uint8))
    ImageDraw.Draw(mask).rectangle([(1031 - X0) * k, (740 - Y0) * k, size[0], (870 - Y0) * k], fill=0)        # the switch, drawn below
    mask = mask.filter(ImageFilter.ModeFilter(7))
    tones = tl.clean(tl.poster(g, (.36, .55, .78), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 5)
    dark = tl.clean(tl.poster(g, (.52, .70, .80), (p["s"], tl.mix(p["m"], p["s"], .5), tl.mix(p["m"], p["s"], .22), p["m"])), 5)
    tones = np.where((np.asarray(glass) > 127)[..., None], dark, tones)    # no light in the bulb: its tones are turned round
    X, Y = cx - (958 - X0) * z, foot - (905 - Y0) * z
    b.box(L["ground"][0], foot, L["ground"][1], .8)
    b.im.paste(Image.fromarray(tones), (round(X * S), round(Y * S)), mask)
    bx, by = cx, Y + (335 - Y0) * z
    (r0, r1), q = L["rays"], L["size"]
    for i in range(11):                                                  # the light that has not come
        t = math.radians(-205 + 23 * i)
        n = 5
        for j in range(n):
            r = r0 + (r1 - r0) * j / (n - 1)
            b.box(bx + r * math.cos(t) - q / 2, by + 1.08 * r * math.sin(t) - q / 2, q, q, "s")
    sx, sy = cx + (1026 - 958) * z, Y + (805 - Y0) * z                     # the switch, turned upright
    m = 24 * z
    b.box(sx - .2, sy - .55 * m, 2.2 * m, 1.1 * m, "m")
    for grow, c in ((.5, "m"), (0, "y")):
        b.poly([(sx + 3.1 * m + (1.35 * m + grow) * math.cos(t), sy + (2.9 * m + grow) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80)], c)
    for i in range(5):                                                   # the turn
        t = math.radians(-60 + i * 25)
        b.box(sx + 2.6 * m + 4.6 * m * math.cos(t) - q / 2, sy + 4.6 * m * math.sin(t) - q / 2, q, q, "y")
    return b.image()
