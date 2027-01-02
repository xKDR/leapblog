"""Developing public policy leaders for a better tomorrow (24 May 2019).

Shows: Muir Central College, Allahabad, on an old postcard, a graduate's square cap in the sky above it,
and a row of 24 months below, 12 of them filled.
Yellow: the cap, and the 12 months of the one-year course.
Finding: "there stands a lack of quality public policy professionals in the country". The months: "they
offer two-year degree programmes" and the new school offers "a one-year postgraduate programme".
The real picture: postcard of Muir Central College by Raphael Tuck and Sons, about 1922, from TuckDB
Postcards, CC BY 4.0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Muir_Central_College,_Allahabad.jpg
Illustrative: the college stands for higher education. It is not the school in the article, which is the
Indian School of Public Policy. The maker and the date of the postcard are as the option notes gave them.
Changed: the sky, the printed caption and the ground are removed and the building is put in flat tones. The
wide picture keeps the main building and leaves off the low wing and the tree at the two ends.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "announcements/2019/05/developing-public-policy-leaders-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Muir Central College, Allahabad. Postcard by Raphael Tuck and Sons, about 1922, from TuckDB Postcards, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An old Indian college with a large yellow graduate's cap above it and a row of 24 months below, 12 of them yellow."
WORK = tl.CACHE / "developing-public-policy-leaders-for"


# crop of the postcard (1000 wide): left, right; the building's left and width in cells; the ground line; the cap's
# centre and width; the months' top and height
LAYOUT = {"square": (97, 905, 0, 64, 53, (21.5, 16.8), 31, 57, 2.2),
          "wide": (113, 887, 18, 44, 30.8, (17, 10.4), 24, 32.8, 2.1)}


def cap(b, cx, cy, s, top="y", under="m", tassel="m", halo="g", e=.035):
    """A graduate's square cap, s cells wide, its board centred at (cx, cy)."""
    h = s * .27
    b.poly([(cx - s * .27, cy + h * .35), (cx + s * .27, cy + h * .35), (cx + s * .27, cy + s * .33),
            (cx + s * .14, cy + s * .385), (cx, cy + s * .4), (cx - s * .14, cy + s * .385), (cx - s * .27, cy + s * .33)], under)
    e *= s
    b.poly([(cx, cy - h - e), (cx + s / 2 + 2 * e, cy), (cx, cy + h + e), (cx - s / 2 - 2 * e, cy)], halo)
    b.poly([(cx, cy - h), (cx + s / 2, cy), (cx, cy + h), (cx - s / 2, cy)], top)
    x = cx + s * .4
    b.line([(cx, cy), (x, cy + h * .22)], s * .025, tassel if top != tassel else halo)
    b.line([(x, cy + h * .22), (x, cy + s * .22)], s * .025, tassel)
    b.box(x - s * .035, cy + s * .2, s * .07, s * .12, tassel)
    b.dot(cx, cy, s * .03, tassel if top != tassel else halo)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, u = b.p, tl.U * tl.SS
    x0, x1, left, wide, ground, (cx, cy), size, my, mh = LAYOUT[shape]
    y0, y1 = 4, 502                                                        # the college, from the tower's top to the grass
    im = tl.commons("File:Muir Central College, Allahabad.jpg", WORK, 1280)
    k = im.size[0] / 1000
    im = im.crop((round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k)))
    h = wide * (y1 - y0) / (x1 - x0)
    im = im.resize((round(wide * u), round(h * u)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 3)
    out = tl.poster(g, (.3, .46, .6, .72), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"]))
    at = lambda x, y: ((x - x0) * wide * u / (x1 - x0), (y - y0) * wide * u / (x1 - x0))
    sky = Image.new("L", im.size, 0)                                       # the sky, and the trees at both ends
    d = ImageDraw.Draw(sky)
    d.polygon([at(*q) for q in ((90, 0), (632, 0), (622, 90), (610, 236), (612, 412), (492, 414), (484, 396), (462, 356), (436, 356), (412, 400),
                                (408, 424), (330, 422), (326, 408), (300, 404), (276, 340), (236, 334), (214, 372), (212, 402), (180, 404), (178, 432),
                                (110, 438), (116, 505), (90, 505))], fill=255)
    d.polygon([at(*q) for q in ((684, 0), (920, 0), (920, 505), (884, 505), (884, 394), (864, 356), (822, 364), (820, 290), (784, 228), (752, 228), (716, 290),
                                (716, 352), (700, 360), (702, 236), (694, 90))], fill=255)
    m = np.asarray(sky) > 0
    out[m & (g > .4)] = p["g"]
    out = tl.clean(out, 9)
    b.im.paste(Image.fromarray(out), (round(left * u), round((ground - h) * u)))
    b.d = ImageDraw.Draw(b.im)
    b.box(0, ground, 64, .8, "m")
    cap(b, cx, cy, size, "y", "m", "m", "g", .02)
    w, gap = 1.6, .8
    x = (64 - 24 * w - 23 * gap) / 2
    for i in range(24):
        b.box(x + i * (w + gap), my, w, mh, "y" if i < 12 else "s")
    return b.image()
