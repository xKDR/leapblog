"""Why do we not see class-action suits in India? The case of consumer finance (3 May 2020).

Shows   A pair of scales dated 1796. A bank's strongbox sits in one pan and a single customer's claim in the
        other, and the claim weighs nothing against it. Eight more claims lie on the floor.
Yellow  The customers' claims. Together they might tip the scales, but they are not weighed together.
Finding "To the best of our knowledge, consumers have not initiated a class-action suit for any of the
        mis-selling episodes in India."
Picture Balance scales dated 1796, watercolour by William Kieckhofel, c. 1940, National Gallery of Art,
        Washington. CC0, Wikimedia Commons: File:William Kieckhofel, Balance Scales, c. 1940, NGA 26741.jpg
Illustrative  The scales are an antique and not from the article. The beam is tilted by us. The strongbox and
        the claims are drawn by us, and nine claims counts nothing.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/05/why-do-we-not-see-class-action-suits-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Balance scales dated 1796, watercolour by William Kieckhofel, c. 1940, National Gallery of Art, Washington, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "Old scales on which a strongbox outweighs one yellow claim, while eight more claims lie on the floor."
WORK = tl.CACHE / "why-do-we-not-see-class-action-suits-in"


def turn(pts, deg, cx, cy):
    a = math.radians(deg)
    return [(cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)) for x, y in pts]


def rect(x, y, w, h):
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


def sheet(b, cx, cy, w, deg, face="y", ink="m"):
    """A claim: one sheet with a folded corner and three lines, turned by deg about its centre."""
    h = w * 1.28
    x, y, f = cx - w / 2, cy - h / 2, w * .28
    T = lambda pts: turn(pts, deg, cx, cy)
    b.poly(T([(x, y), (x + w - f, y), (x + w, y + f), (x + w, y + h), (x, y + h)]), face)
    for i, l in enumerate((.42, .62, .62)):
        b.poly(T(rect(x + w * .19, y + h * (.26 + .2 * i), w * l, h * .085)), ink)


def balance(b, left, top, k, deg):
    """The scales in flat tones, the beam turned by deg (left pan down): px (x, y) of the picture goes to cells."""
    im = tl.commons("File:William Kieckhofel, Balance Scales, c. 1940, NGA 26741.jpg", WORK, 1920)
    n = 50 * k
    im = im.resize((round(im.width * n), round(im.height * n)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    metal = (tl.soft(g, 1.5) < .60) | (tl.soft(a[..., 0] - a[..., 2], 2) > .24)
    tones = tl.clean(tl.poster(tl.soft(g, 3), (.40, .50), (b.p["m"], tl.mix(b.p["m"], b.p["s"], .6), b.p["s"])), 7)

    def piece(pts, dx=0, dy=0, rot=0):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).polygon([(x * n, y * n) for x, y in pts], fill=255)
        m = Image.fromarray(((np.asarray(m) > 127) & metal).astype(np.uint8) * 255)
        art = Image.fromarray(tones)
        if rot:
            c = (970 * n, 727 * n)
            art, m = art.rotate(rot, Image.BICUBIC, center=c), m.rotate(rot, Image.BICUBIC, center=c)
        b.im.paste(art, (round((left + dx * k) * 50), round((top + dy * k) * 50)), m)

    t = math.radians(deg)
    move = lambda x, y: ((x - 970) * math.cos(t) + (y - 727) * math.sin(t) - (x - 970), -(x - 970) * math.sin(t) + (y - 727) * math.cos(t) - (y - 727))
    ld, rd = move(585, 748), move(1362, 742)
    piece(rect(900, 80, 130, 615))                                       # the chain and the frame it hangs in
    piece([(925, 750), (1100, 750), (1100, 980), (925, 980)])            # what hangs below the middle
    at = lambda p, d: (left + (p[0] + d[0]) * k, top + (p[1] + d[1]) * k)
    for d, apex, ends in ((ld, (585, 802), ((420, 1088), (518, 1033), (737, 1040))), (rd, (1362, 794), ((1208, 1044), (1433, 1018), (1527, 1076)))):
        for e in ends:
            b.line([at(apex, d), at(e, d)], .26 * max(k / .0455, .8), "m")
    for hook, pan, d in ((rect(548, 748, 66, 62), rect(380, 995, 400, 165), ld), (rect(1328, 742, 70, 62), rect(1170, 990, 400, 165), rd)):
        piece(hook, *d)
        piece(pan, *d)
    piece([(480, 660), (660, 660), (660, 695), (915, 695), (940, 672), (1000, 672), (1020, 695), (1300, 695), (1300, 660), (1490, 660), (1490, 752),
           (1010, 760), (985, 800), (940, 800), (930, 756), (480, 752)], rot=deg)
    b.d = ImageDraw.Draw(b.im)
    return lambda x, y, d: (left + (x + d[0]) * k, top + (y + d[1]) * k), ld, rd


# cells for a pixel of the picture, the middle of the scales, the top, and the claims on the floor: centre, height, turn
LAYOUT = {
    "square": (.0455, 32, -7.2,
               [(25.5 + i * 7.2, 53.9, d) for i, d in enumerate((-9, 7, -5, 10, -7))] +
               [(36.3 + i * 7.2, 46.6, d) for i, d in enumerate((8, -8, 6))], 5, (5, 57.8, 54)),
    "wide": (.03, 20.9, -4.5,
             [(43 + i * 5.4, 29.3, d) for i, d in enumerate((-9, 7, -5, 10))] +
             [(43 + i * 5.4, 21.9, d) for i, d in enumerate((8, -8, 6, -7))], 4.4, (2.3, 33, 59.5)),
}


def draw(shape):
    """A bank's strongbox against one claim; the other claims lie on the floor, where they weigh nothing."""
    b = tl.Board(shape, PAPER)
    k, middle, top, floor, cw, (fx, fy, fw) = LAYOUT[shape]
    f = k / .0455
    at, ld, rd = balance(b, middle - 971 * k, top, k, 11)
    # the strongbox, in the left pan
    x, y = at(579, 1082, ld)
    w, h = 9 * f, 8 * f
    b.box(x - w / 2, y - h, w, h, "m")
    b.frame(x - w / 2 + .85 * f, y - h + .85 * f, w - 1.7 * f, h - 1.7 * f, "s", .35 * f)
    b.dot(x, y - h / 2, 1.75 * f, "s"); b.dot(x, y - h / 2, 1.1 * f, "m")
    for s in (0, 90):
        b.poly(turn(rect(x - 2.3 * f, y - h / 2 - .22 * f, 4.6 * f, .44 * f), s + 45, x, y - h / 2), "s")
    x, y = at(1368, 1085, rd)
    sheet(b, x, y - 3.1 * f, 4.8 * f, 0)
    for cx, cy, d in floor:
        sheet(b, cx, cy, cw, d)
    b.box(fx, fy, fw, 1.1 if shape == "square" else .8, "m")
    return b.image()
