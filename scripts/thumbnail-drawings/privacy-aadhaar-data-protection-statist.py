"""Thumbnail for "Privacy, Aadhaar, data protection: Statist liberalism and the danger to liberty" (2018-09-14).

Shows: the torch of the Statue of Liberty, from an engraving of 1885, with its flame shut in a drawn cage.
The wide picture also shows, in quiet tones, ships from the harbour of the same engraving, moved outward
from where the engraver put them and drawn larger, to fill the frame.

Yellow: the flame: liberty, guarded until it is a prisoner. The article: "The fight for privacy as a means
to protect individual liberty has ... led us to a point where state power on the whole, has been arguably
strengthened vis-a-vis society."

The real picture: "New York, the torch of the Statue of Liberty, as it will appear when completed, on
Bedloe's Island", wood engraving, Frank Leslie's Illustrated Newspaper, 20 June 1885, Library of Congress,
public domain, Wikimedia Commons. The visitors on the balcony are left out, though traces show through.

Illustrative: the statue is American and stands for the word liberty in the title. The cage is drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/09/privacy-aadhaar-data-protection-statist"
PAPER = "blush"
KIND = "real picture"
CREDIT = "The torch of the Statue of Liberty, engraving in Frank Leslie's Illustrated Newspaper, 20 June 1885, Library of Congress, public domain, via Wikimedia Commons, changed."
ALT = "The torch of the Statue of Liberty from an old engraving, its yellow flame shut inside a cage."
WORK = tl.CACHE / "privacy-aadhaar-data-protection-statist"

# the outlines' units to drawing pixels, and where they start
LAYOUT = {"square": (2.1, 617, 400), "wide": (1.16, 1058, 220)}
# ships of the same engraving (box in its pixels) and where each one's middle falls in the wide picture
SHIPS = (((796, 983, 910, 1037), (2480, 930)), ((722, 1058, 915, 1182), (2800, 1260)),
         ((856, 1043, 932, 1101), (3040, 880)), ((650, 1198, 757, 1300), (2270, 1470)),
         ((843, 1258, 954, 1342), (2900, 1600)), ((313, 1103, 404, 1180), (560, 1130)),
         ((272, 1266, 408, 1336), (330, 1520)), ((650, 1198, 757, 1300), (950, 1430)))

TORCH = 'File:New York - the torch of the Statue of "Liberty," as it will appear when completed, on Bedloe\'s Island LCCN94507535.jpg'
# outlines in the engraving, in units of 0.72 of its pixels from the point (180, 160)
FLAME = [(88, 45), (127, 52), (160, 68), (180, 73), (210, 71), (237, 75), (267, 93), (290, 117), (310, 143), (319, 150), (321, 133), (317, 113),
         (303, 92), (287, 89), (301, 79), (330, 81), (367, 110), (393, 140), (413, 170), (420, 180), (413, 157), (415, 140), (422, 120), (413, 100),
         (408, 80), (419, 60), (447, 83), (473, 85), (497, 95), (513, 120), (547, 153), (580, 183), (597, 213), (601, 243), (597, 277), (583, 310),
         (567, 337), (553, 353), (367, 359), (347, 353), (330, 330), (320, 300), (300, 299), (273, 290), (247, 267), (230, 233), (220, 207),
         (197, 183), (170, 157), (153, 127), (140, 103), (103, 72)]
NECK = [(352, 352), (560, 348), (566, 392), (560, 396), (560, 600), (366, 600), (366, 402), (352, 396)]
REST = [(85, 590), (150, 560), (215, 560), (236, 538), (262, 556), (310, 548), (366, 556), (440, 556), (500, 540), (540, 526), (572, 552), (640, 560),
        (690, 544), (734, 562), (790, 574), (855, 590), (826, 650), (812, 710), (832, 820), (860, 850), (856, 872), (800, 888), (778, 908), (643, 934),
        (600, 957), (576, 989), (595, 1024), (595, 1043), (571, 1067), (564, 1117), (586, 1153), (619, 1195), (652, 1276), (674, 1353), (665, 1429),
        (638, 1514), (633, 1591), (648, 1714), (652, 1811), (392, 1811), (405, 1724), (381, 1676), (379, 1643), (400, 1610), (400, 1524), (376, 1486),
        (348, 1429), (329, 1376), (317, 1348), (326, 1324), (314, 1286), (324, 1253), (286, 1229), (276, 1195), (305, 1164), (371, 1153), (324, 1091),
        (286, 1029), (276, 986), (290, 967), (319, 976), (352, 1057), (346, 1034), (359, 986), (324, 934), (290, 918), (150, 918), (132, 885),
        (80, 868), (84, 848), (108, 826), (130, 740), (122, 660)]


def harbour(b, im, f):
    """The harbour's ships, cut from the engraving drawn 1.6 times the scale of the torch."""
    p = b.p
    for box, (cx, cy) in SHIPS:
        part = im.crop(box)
        part = part.resize((round(part.width * f * 1.6), round(part.height * f * 1.6)), Image.LANCZOS)
        g = tl.soft(tl.lum(part), 1.5)
        tones = tl.clean(tl.poster(g, (.42, .6), (tl.mix(p["m"], p["s"], .6), p["s"], p["g"])), 3)
        ink = np.any(tones != np.array(p["g"]), axis=2)
        yy, xx = np.mgrid[:part.height, :part.width]
        inside = ((xx / part.width - .5) ** 2 + (yy / part.height - .5) ** 2) < .3          # round off the box's corners
        b.im.paste(Image.fromarray(tones), (cx - part.width // 2, cy - part.height // 2),
                   Image.fromarray(((ink & inside) * 255).astype(np.uint8)))


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    k, ox, oy = LAYOUT[shape]
    im = tl.commons(TORCH, WORK, 1280)
    if shape == "wide":
        harbour(b, im, k / .72)
    im = im.crop((180, 160, 1000, 1560))
    im = im.resize((round(im.width / .72 * k), round(im.height / .72 * k)), Image.LANCZOS)
    g = tl.lum(im).copy()
    U = lambda *v: [round(i * k) for i in v]
    # the visitors drawn in front of the torch's neck are left out: the neck is carried down over them
    x, xx, y, yy = U(360, 562, 402, 428)
    strip = g[y:yy, x:xx].mean(0)
    top, bottom = U(428, 556)
    g[top:bottom, x:xx] = strip
    g = tl.soft(g, 2.5)

    def mask(*shapes):
        m = Image.new("L", im.size, 0)
        for pts in shapes:
            ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=255)
        return m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 127 else 0)
    stone = tl.clean(tl.poster(g, (.36, .55, .74), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), 7)
    fire = tl.clean(tl.poster(g, (.42,), (p["m"], p["y"])), 7)
    b.im.paste(Image.fromarray(stone), (ox, oy), mask(NECK, REST))
    b.im.paste(Image.fromarray(fire), (ox, oy), mask(FLAME))
    d = b.d
    at = lambda x, y: (x * k + ox, y * k + oy)
    # the cage: bars from the balcony's rail to a domed top
    left, right, rail, shoulder, crown, t = 74, 862, 560, 8, -118, 14
    cx = (left + right) / 2
    for i in range(7):
        u = -1 + i / 3
        x = cx + u * (cx - left)
        pts = [at(x, rail), at(x, shoulder)] + [at(cx + u * (cx - left) * np.cos(a), shoulder + (crown - shoulder) * np.sin(a)) for a in np.linspace(0, np.pi / 2, 40)]
        d.line(pts, fill=p["m"], width=round(t * k), joint="curve")
    for y in (shoulder, rail - 8):
        d.rectangle([*at(left - 12, y - 11), *at(right + 12, y + 11)], fill=p["m"])
    d.ellipse([*at(cx - 20, crown - 34), *at(cx + 20, crown + 6)], fill=p["m"])
    return b.image()
