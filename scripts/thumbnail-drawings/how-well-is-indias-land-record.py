"""How well is India's land record digitisation programme doing: findings from Rajasthan (December 2017).

Shows   A surveyor's instrument on its tripod, standing in the fields. In front of it one plot, as measured,
        does not match the dotted line that shows it as recorded.
Yellow  The plot as measured, about a fifth larger than on record.
Finding Putting the records on a computer does not make them true. The authors measured 99 plots: "In 24
        percent of the sample parcels, the difference between the area on record as compared to the measured
        area is more than 20 percent", and "Encroachment onto neighbouring land is the most frequently
        observed cause".
The real picture: Transit (PSF), an ink drawing of a surveyor's transit made for the textbook publisher Pearson
Scott Foresman and given to the public domain, Wikimedia Commons. The surveyor is left out, the instrument is
cut out, and the tripod is drawn.
https://commons.wikimedia.org/wiki/File:Transit_(PSF).png
Illustrative: the fields are invented and are not a real village. The yellow plot is 22 per cent larger than
the dotted one, as an example of the 24 per cent of plots that differ by more than 20 per cent.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/12/how-well-is-indias-land-record"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A surveyor's transit, ink drawing by Pearson Scott Foresman, date not given, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old surveyor's instrument on a tripod standing in fields. In front of it a yellow plot of land "
       "lies partly outside the dotted line that marks its recorded boundary.")

WORK = tl.CACHE / "how-well-is-indias-land-record"
S = tl.U * tl.SS
# the instrument without the man, on a copy 1280 wide: twice the distance from the point (430, 0)
HEAD = [(455, 395), (462, 352), (500, 340), (520, 305), (640, 275), (640, 190), (700, 185), (750, 200), (800, 115), (900, 80),
        (1000, 85), (1085, 150), (1210, 70), (1320, 35), (1395, 110), (1385, 215), (1230, 255), (1125, 275), (1120, 385),
        (1075, 425), (1095, 590), (1150, 575), (1185, 640), (1165, 725), (1000, 780), (1125, 785), (1125, 845), (1035, 915),
        (1030, 940), (1065, 975), (1045, 1025), (1010, 1050), (770, 1050), (705, 1010), (705, 950), (735, 918), (700, 912),
        (672, 860), (672, 795), (740, 790), (640, 806), (520, 816), (500, 715), (560, 692), (600, 690), (600, 666), (657, 660),
        (657, 560), (640, 530), (632, 480), (600, 470), (600, 425), (640, 420), (560, 430), (500, 425)]


def instrument(w):
    """The ink and the body of the instrument, w cells wide, and where the tripod is joined to it."""
    f = WORK / "sources" / "commons-transit-psf.png"
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Transit (PSF).png", WORK, 1280)
    dark = Image.fromarray(((tl.lum(im) < .5) * 255).astype(np.uint8))
    body = Image.new("L", im.size, 0)
    ImageDraw.Draw(body).polygon([(430 + x / 2, y / 2) for x, y in HEAD], fill=255)
    ink = Image.fromarray(np.minimum(np.asarray(dark), np.asarray(body)))
    box = (652, 12, 1132, 526)
    size = (round(w * S), round(w * S * (box[3] - box[1]) / (box[2] - box[0])))
    k = w / (box[2] - box[0])
    return [m.crop(box).resize(size, Image.LANCZOS) for m in (ink, body)], ((874 - box[0]) * k, (505 - box[1]) * k, k)


def area(p):
    x, y = np.array(p).T
    return abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))) / 2


def fields(b, at, lines, half, seed=5):
    """Plots of land to the horizon. Some are ploughed, and their furrows run away from us."""
    rng = np.random.default_rng(seed)
    bend = lambda i, x: lines[i] * (1 + .035 * np.sin(x * 1.3 + i * 2) * (0 < i < len(lines) - 1))
    for r in range(len(lines) - 1, 0, -1):
        xs = np.cumsum(rng.uniform(1.5, 3.1, 60)) - half
        xs = xs[xs < half]
        lean = rng.uniform(-.25, .25, len(xs))
        for i in range(len(xs) - 1):
            a, c, la, lc = xs[i], xs[i + 1], lean[i], lean[i + 1]
            edge = lambda u, k: at(a + (c - a) * u + (la + (lc - la) * u) * k, bend(r - 1, a + (c - a) * u) * (1 - k) + bend(r, a + (c - a) * u) * k)
            kind = rng.choice(4, p=(.3, .25, .15, .3))
            b.poly([edge(0, 0), edge(1, 0), edge(1, 1), edge(0, 1)], "qgsg"[kind])
            if kind == 3 and r < len(lines) - 1:
                n = max(3, round((c - a) * 3.2))
                for j in range(1, n):
                    b.line([edge(j / n, .1), edge(j / n, .9)], .42 / lines[r - 1] + .04, "s")
            b.line([edge(0, 0), edge(0, 1)], .3 / lines[r - 1] + .06)
            b.line([edge(0, 1), edge(1, 1)], .3 / lines[r - 1] + .06)


# at      horizon, depth, middle and spread of the fields; lines: how far away their edges are
# plot    left, right, near and far edge of the plot as recorded
# stand   left edge and top of the instrument, its width, and the feet of the tripod
LAYOUT = {"square": dict(at=(27, 41, 32, 17), lines=(.9, 1.16, 1.95, 2.75, 4, 6.5), half=36, plot=(-1.45, .85, 1.36, 1.86),
                         stand=(18, 5, 28), feet=((13.5, 44.6), (32.6, 46), (50.5, 44.6))),
          "wide": dict(at=(14.5, 24, 32, 17), lines=(.9, 1.12, 1.95, 3, 5), half=36, plot=(-1.45, .85, 1.33, 1.79),
                       stand=(24.9, 2.2, 14), feet=((20, 25), (32, 25.9), (44, 25)))}


def draw(shape):
    b, l = tl.Board(shape, PAPER), LAYOUT[shape]
    sky, near, cx, spread = l["at"]
    at = lambda x, z: (cx + spread * x / z, sky + near / z)                 # a point of the field, x across and z away
    b.box(0, at(0, l["lines"][-1])[1], 64, 64, "g")
    fields(b, at, l["lines"], l["half"])
    x0, x1, z0, z1 = l["plot"]
    record = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    front, back = z0 - .11, z1 - .09                                        # as measured it lies elsewhere, and is larger
    wide = 1.22 * area(record) / (back - front)
    found = [(x0 + .3, front), (x0 + .3 + wide, front), (x0 + .3 + wide, back), (x0 + .3, back)]
    b.poly([at(*q) for q in found], "y")
    b.line([at(*q) for q in found + found[:1]], .5)
    line = [at(*q) for q in record]
    for (ax, ay), (ex, ey) in zip(line, line[1:] + line[:1]):
        n = round(np.hypot(ex - ax, ey - ay) / 1.6)
        for i in range(n):
            b.box(ax + (ex - ax) * i / n - .4, ay + (ey - ay) * i / n - .4, .8, .8)
    (ink, body), (hx, hy, k) = instrument(l["stand"][2])
    x, y = l["stand"][:2]
    for side, (fx, fy) in zip((-1, 1, 0), (l["feet"][0], l["feet"][2], l["feet"][1])):
        top, a, c = x + hx + side * 58 * k, 34 * k, 13 * k
        b.poly([(top - a, y + hy), (top + a, y + hy), (fx + c, fy), (fx, fy + 1.2), (fx - c, fy)])
    p = (round(x * S), round(y * S))
    for m, c in ((body, "g"), (ink, "m")):
        b.im.paste(b.p[c], (*p, p[0] + m.size[0], p[1] + m.size[1]), m)
    return b.image()
