"""Thumbnail for "RBI's alternative route for foreign debt inflows" (2018-11-06).

Shows: a real iron chest some five hundred years old. Coins go in, and three padlocks, one for each year,
hang on its three straps. In the square the coins go in at the top; in the wide picture from the side.

Yellow: the three locks. The finding: "there will be a minimum retention period of 3 years or any other
lock-in period as decided by the RBI", and "During the retention period, the FPI must retain atleast 67%
of its investment".

The real picture: iron chest, 15th to 16th century, Metropolitan Museum of Art, New York (55.61.14), CC0,
Wikimedia Commons. The studio ground is cut away.
https://commons.wikimedia.org/wiki/File:Chest_MET_cdi55-61-14.jpg

Illustrative: the chest is from Europe and has nothing to do with India. The picture does not show that a
third of the money may leave, and the RBI may set a period other than three years.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/11/rbis-alternative-route-for-foreign-debt"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Iron chest, 15th to 16th century, Metropolitan Museum of Art, New York (55.61.14), CC0, via Wikimedia Commons, changed."
ALT = "An old iron chest held shut by three yellow padlocks, with coins going into it."

WORK = tl.CACHE / "rbis-alternative-route-for-foreign-debt"
S = tl.U * tl.SS


def padlock(b, x, y, u=1):
    """A yellow padlock, 7.6 u wide, hung at its shackle's middle (x, y)."""
    r, t = 2.7, 1.2
    def shape(grow, k):
        b.dot(x, y + 1.5 * u, (r + grow) * u, k); b.box(x - (r + grow) * u, y + 1.5 * u, 2 * (r + grow) * u, 3.5 * u, k)
        b.box(x - (3.8 + grow) * u, y + (4 - grow) * u, (7.6 + 2 * grow) * u, (6.2 + 2 * grow) * u, k)
    shape(.55, "m"); shape(0, "y")
    b.dot(x, y + 1.5 * u, (r - t) * u, "m"); b.box(x - (r - t) * u, y + 1.5 * u, 2 * (r - t) * u, 2.5 * u, "m")
    b.dot(x, y + 6.5 * u, .95 * u, "m"); b.box(x - .45 * u, y + 6.5 * u, .9 * u, 2.3 * u, "m")


def chest(p, cells):
    """The chest in flat tones, `cells` wide, and its mask."""
    im = tl.commons("File:Chest MET cdi55-61-14.jpg", WORK, 1920)
    k = im.width / 1280
    im = im.crop([round(v * k) for v in (60, 110, 1210, 1050)])
    w = round(cells * S)
    h = round(w * im.height / im.width)
    u = cells / 52
    odd = lambda n: max(3, round(n * u) // 2 * 2 + 1)
    im = im.resize((w, h), Image.LANCZOS)
    g = tl.lum(im.filter(ImageFilter.GaussianBlur(5 * u)))
    # the chest is the dark thing that touches the middle; the studio ground is pale
    solid = Image.fromarray(((tl.lum(im.filter(ImageFilter.GaussianBlur(3 * u))) < .42) * 255).astype(np.uint8))
    small = solid.resize((w // 4, h // 4), Image.BOX).point(lambda v: 255 if v > 127 else 0)
    small = small.filter(ImageFilter.MaxFilter(odd(5))).filter(ImageFilter.MinFilter(odd(5)))
    ImageDraw.floodfill(small, (w // 8, h // 8), 128)
    m = small.point(lambda v: 255 if v == 128 else 0)
    hole = Image.new("L", (m.width + 2, m.height + 2), 0); hole.paste(m, (1, 1))
    ImageDraw.floodfill(hole, (0, 0), 90)                            # fill what the outside cannot reach
    m = hole.crop((1, 1, m.width + 1, m.height + 1)).point(lambda v: 0 if v == 90 else 255).filter(ImageFilter.ModeFilter(odd(7)))
    m = m.resize((w, h), Image.BICUBIC).point(lambda v: 255 if v > 127 else 0)
    art = tl.clean(tl.poster(g, (.235, .32, .42), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), odd(9))
    return Image.fromarray(art), m


def coin(b, x, y, u=1):
    b.dot(x, y, 4 * u); b.dot(x, y, 3 * u, "g"); b.dot(x, y, 2.3 * u); b.box(x - .7 * u, y - .7 * u, 1.4 * u, 1.4 * u, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide = shape == "wide"
    cells = 39 if wide else 52
    art, m = chest(b.p, cells)
    h = art.height / S
    left, top = (22, (36 - h) / 2) if wide else (6, 61 - h)
    b.im.paste(art, (round(left * S), round(top * S)), m)
    u = cells / 52
    for x, y in ((15.1, 38.3), (24.1, 39.6), (33.5, 41.2)):           # a lock on each of the three straps
        padlock(b, left + (x - 6) * u, top + h + (y - 61) * u, u)
    if wide:                                                         # money going in, from the side
        for y in (9, 18, 27):
            coin(b, 8, y)
            for i in range(3):
                b.box(13.6 + i * 2.3, y - .6, 1.2, 1.2)
    else:                                                            # money going in
        for x in (18, 32, 46):
            coin(b, x, 8.4)
            for i in range(2):
                b.box(x - .6, 14 + i * 2.3, 1.2, 1.2)
    return b.image()
