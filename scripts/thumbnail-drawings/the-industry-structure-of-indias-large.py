"""The industry structure of India's large firms: IT is the biggest industry (13 March 2022).

Shows   A real computer terminal. On its screen stand three factories, one for each of the three industries
        with the largest shares of value added among large firms: information technology, chemicals and mining.
        In the wide picture the same three factories stand a second time, larger, beside the terminal.
Yellow  The tallest factory, which is information technology.
Finding "IT was the most important industry: with 30.92% of the wages and 22.84% of the GVA." The chimneys are
        as tall as the shares in gross value added in the article's table: 22.84, 14.12 and 7.49 per cent.
Illustrative: a factory stands for an industry. The factories grow in width as well as in height, so the gap
looks larger than it is; only the heights are to scale. The terminal is American and stands for computing in
general.

The real picture: a DEC VT100 terminal at the Living Computer Museum. Photograph by Jason Scott, 2013,
CC BY 2.0, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:DEC_VT100_terminal.jpg . It was cut out
by hand and put into flat tones; the maker's name was painted out and the picture on the screen is ours.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/03/the-industry-structure-of-indias-large"
PAPER = "beige"
KIND = "real picture"
CREDIT = "DEC VT100 computer terminal. Photograph by Jason Scott, 2013, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "An old computer terminal with three factories on its screen, the largest of them yellow."

WORK = tl.CACHE / "the-industry-structure-of-indias-large"
S = tl.U * tl.SS
GVA = (22.84, 14.12, 7.49)           # share in gross value added, per cent: IT, chemicals, mining

# the terminal without the room around it, in pixels of the photograph (2776 wide)
EDGE = [(140, 109), (162, 100), (1009, 84), (1508, 65), (1744, 56), (1863, 62), (2322, 157), (2375, 174), (2411, 223),
        (2434, 306), (2434, 450), (2428, 1028), (2421, 1350), (2418, 1382), (2405, 1403), (2381, 1411), (2325, 1422),
        (2351, 1466), (2667, 1930), (2687, 1969), (2687, 2023), (2661, 2052), (2519, 2081), (471, 2372), (441, 2370),
        (414, 2332), (290, 1881), (286, 1737), (303, 1619), (309, 1586), (290, 1540), (191, 1172), (119, 897), (122, 686)]
GLASS = [(479, 437), (490, 419), (523, 407), (1784, 361), (1813, 374), (1823, 404), (1847, 1159), (1834, 1199), (1803, 1231),
         (1747, 1262), (582, 1372), (543, 1356), (523, 1317)]         # the dark opening
SCREEN = [(543, 448), (1786, 402), (1810, 1218), (572, 1323)]         # the picture on it, clockwise from the top left
NAME = [(1968, 1017), (2322, 1012), (2329, 1185), (1968, 1199)]       # the maker's name

# terminal  centre x, centre y, width
# row       left, floor, cells to one per cent, gap, ground line (x, width, thickness); None if there is no second row
LAYOUT = {"square": dict(terminal=(32, 32, 54), row=None),
          "wide": dict(terminal=(19, 18, 32), row=(37.9, 31.2, .6, 1.1, (36.9, 25, .8)))}


def warp(im, quad, size):
    """A flat picture laid onto four corners of the finished drawing."""
    w, h = im.size
    A, B = [], []
    for (x, y), (u, v) in zip(quad, ((0, 0), (w, 0), (w, h), (0, h))):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    c = np.linalg.solve(np.array(A, float), np.array(B, float))
    return im.transform(size, Image.PERSPECTIVE, tuple(c), Image.BICUBIC)


def factory(box, x, floor, w, h, k):
    """A factory w wide whose chimney is h tall, with a saw-tooth roof of two bays and a stepped slope."""
    c = w * .15
    box(x, floor - h, c, h, k)
    for j in range(2):
        for i in range(5):
            box(x + c + j * w * .425, floor - h * .62 + i * h * .048, w * .425 * (i + 1) / 5, h * .05, k)
    box(x, floor - h * .39, w, h * .39, k)
    for j in range(3):
        box(x + w * (.2 + j * .27), floor - h * .27, w * .13, h * .13, "m")


def factories(box, x, floor, scale, gap):
    for i, v in enumerate(GVA):                          # chimney height in proportion to the share
        h = v * scale
        factory(box, x, floor, h * .78, h, "y" if i == 0 else "s")
        x += h * .78 + gap


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    im = tl.commons("File:DEC VT100 terminal.jpg", WORK, 2776)
    if im.width != 2776:
        im = im.resize((2776, 2464), Image.LANCZOS)
    l, t, r, z = 118, 50, 2692, 2376
    cx, cy, width = at["terminal"]
    k, f = width * S / (r - l), width / 54                # f: size beside the square's
    size = (round((r - l) * k), round((z - t) * k))
    ox, oy = round((2 * cx * S - size[0]) / 2), round((2 * cy * S - size[1]) / 2)
    P = lambda pts: [((x - l) * k, (y - t) * k) for x, y in pts]
    g = tl.lum(im.crop((l, t, r, z)).resize(size, Image.LANCZOS))
    cut = round(size[1] * .6)                            # the case is smoothed more than the keys
    g = np.vstack([tl.soft(g, 11 * f)[:cut], tl.soft(g, 3 * f)[cut:]])
    hood = tl.mix(b.p["m"], b.p["s"], .5)
    art = Image.fromarray(tl.clean(tl.poster(g, (.2, .42, .6), (b.p["m"], hood, b.p["s"], b.p["q"])), 7 if f == 1 else 5))
    d = ImageDraw.Draw(art)
    d.polygon(P(NAME), fill=b.p["q"])
    d.polygon(P(GLASS), fill=b.p["m"])
    u = 24                                               # the picture on the glass, 62 x 40 units
    glass = Image.new("RGB", (62 * u, 40 * u), b.p["m"])
    e = ImageDraw.Draw(glass)
    box = lambda x, y, w, h, c: e.rectangle([round(x * u), round(y * u), round((x + w) * u) - 1, round((y + h) * u) - 1], fill=b.p[c])
    factories(box, 4, 36.5, 1.45, 2.6)
    box(2, 36.5, 58, 1, "g")
    q = P(SCREEN)
    art.paste(warp(glass, q, size), (0, 0), warp(Image.new("L", glass.size, 255), q, size))
    for x, y, rx, ry in ((352, 194, 18, 14), (1330, 112, 52, 26)):     # two glints on the hood, painted out
        d.ellipse([(x - rx) * f, (y - ry) * f, (x + rx) * f, (y + ry) * f], fill=hood)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon(P(EDGE), fill=255)
    b.im.paste(art, (ox, oy), mask)
    if at["row"]:
        x, floor, scale, gap, (gx, gw, gh) = at["row"]
        factories(b.box, x, floor, scale, gap)
        b.box(gx, floor, gw, gh)
    return b.image()
