"""Thumbnail for "Pick your poison: Money bill privilege or government shutdown?" (4 January 2019).

Shows: the United States Capitol from an old engraving, boarded up, and below it 21 bars, one for each
shutdown in American history.

Yellow: the boards, and the last three bars, the shutdowns of 2018. The article: "This is the 3rd shutdown
of the US federal government in 2018 and the 21st in American history." Both counts are the article's
and are as of its date; we did not check them against another source.

The real picture: "The Capitol", wood engraving, unknown artist, from The American Cyclopaedia, 1879,
public domain, Wikimedia Commons, File:AmCyc Washington (city) - The Capitol.jpg. The building is cut out
along an outline read off by hand.

Limit: the picture shows the American half of the article only. India's money bill is not in it."""
import pathlib
import sys
import math

from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/01/pick-your-poison-money-bill-privilege"
PAPER = "blush"
KIND = "real picture"
CREDIT = "The United States Capitol. Wood engraving, unknown artist, from The American Cyclopaedia, 1879, public domain, via Wikimedia Commons, changed."
ALT = "The United States Capitol boarded up with yellow planks, over 21 bars of which the last three are yellow."
WORK = tl.CACHE / "pick-your-poison-money-bill-privilege"

# the outline of the building and the two trees, in the 1280 px copy of the engraving
ROOF = [(92, 560), (96, 474), (130, 450), (160, 452), (152, 432), (166, 404), (196, 384), (240, 376), (290, 378), (326, 396),
        (342, 430), (346, 456), (372, 448), (404, 450), (452, 418), (480, 414), (486, 392), (486, 334), (500, 318), (500, 284),
        (512, 262), (524, 250), (528, 214), (545, 180), (582, 150), (584, 102), (596, 76), (592, 54), (600, 29), (609, 54),
        (606, 76), (619, 102), (617, 150), (650, 176), (668, 204), (676, 248), (688, 264), (699, 286), (699, 318), (714, 334),
        (714, 374), (780, 384), (880, 380), (1022, 404), (1046, 404), (1210, 440), (1210, 560), (1000, 584), (880, 596),
        (714, 596), (560, 574), (420, 574), (330, 566), (250, 588), (236, 588), (228, 562)]

# width of the building, its left and top, the floor's overhang, the bars' top and height (all in cells)
LAYOUT = {"square": (54, 5, 10, 1, 48, 5), "wide": (48, 8, 3, 1, 30, 4)}


def capitol(p, w):
    """The engraving cut out along ROOF, w cells wide from the left wing to the right, and its mask."""
    S = tl.U * tl.SS
    im = tl.commons("File:AmCyc Washington (city) - The Capitol.jpg", WORK, 1280)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(ROOF, fill=255)
    box = (92, 28, 1212, 598)
    size = (round(w * S), round(w * S * 570 / 1120))
    g = tl.soft(tl.lum(im.crop(box).resize(size, Image.LANCZOS)), 2.5 * w / 54)
    out = tl.clean(tl.poster(g, (.36, .55, .70), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), 5)
    return Image.fromarray(out), m.crop(box).resize(size, Image.LANCZOS)


def draw(shape):
    b = tl.Board(shape, PAPER)
    w, x0, y0, over, bars, tall = LAYOUT[shape]
    S, f = tl.U * tl.SS, w / 54
    art, m = capitol(b.p, w)
    h = art.size[1] / S
    b.im.paste(art, (round(x0 * S), round(y0 * S)), m)
    fl = y0 + h - .6
    b.box(x0 - over, fl, w + 2 * over, 1.3)

    def board(ax, ay, zx, zy, t):
        L = math.hypot(zx - ax, zy - ay)
        nx, ny = -(zy - ay) / L, (zx - ax) / L
        for e, c in ((t / 2 + .6, "g"), (t / 2, "y")):
            q = (e - t / 2) / L
            a, z = (ax - (zx - ax) * q, ay - (zy - ay) * q), (zx + (zx - ax) * q, zy + (zy - ay) * q)
            b.poly([(a[0] + nx * e, a[1] + ny * e), (z[0] + nx * e, z[1] + ny * e),
                    (z[0] - nx * e, z[1] - ny * e), (a[0] - nx * e, a[1] - ny * e)], c)
        for g in (1.6 / L, 1 - 1.6 / L):
            b.box(ax + (zx - ax) * g - .5, ay + (zy - ay) * g - .5, 1, 1)

    at = lambda x, y: (x0 + (x - 5) * f, y0 + (y - 10) * f)          # positions below: the square's cells
    board(*at(12, 28.2), *at(52, 35.2), 3.6 * f)
    board(*at(12, 35.2), *at(52, 28.2), 3.6 * f)
    for i in range(21):
        b.box(x0 - over + i * (w / 20), bars, w / 27, tall, "y" if i > 17 else "m")
    return b.image()
