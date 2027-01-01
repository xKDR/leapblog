"""Instant cross-border payments vs. current account inconvertibility (21 September 2021).

Shows   The real coasts between India and Singapore, with an old rupee and an old Straits Settlements dollar. A
        payment leaves the rupee and stops at a barrier in the sea. Only dots go on to the dollar.
Yellow  The payment that sets out and the barrier that stops it.
Finding "barriers to convertibility on the current account can render this connectivity illusory."
Picture One rupee, East India Company, 1835, photograph by Windrain, 2024, CC0; one dollar, Straits Settlements,
        1904, photograph by 5snake5, 2019, CC0; both Wikimedia Commons. Land from Mapzen terrain tiles (NASA SRTM
        and other open data).
Illustrative  The coins are of 1835 and 1904, while the article is about phone payments. They cover part of India
        and Singapore's own place. The barrier's position means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/09/instant-cross-border-payments-vs"
PAPER = "sage"
KIND = "real picture"
CREDIT = "One rupee, East India Company, 1835: photograph by Windrain, 2024, CC0, via Wikimedia Commons. One dollar, Straits Settlements, 1904: photograph by 5snake5, 2019, CC0, via Wikimedia Commons. Terrain: Mapzen terrain tiles, from NASA SRTM and other open data. All recoloured and changed."
ALT = "A yellow payment from an old Indian rupee stops at a barrier in the sea before it reaches an old Singapore dollar."
WORK = tl.CACHE / "instant-cross-border-payments-vs"
S = tl.U * tl.SS


RUPEE_AT, DOLLAR_AT = (.7506, .2494, .2425), (.486, .500, .470)   # where each coin lies in its photograph


def coin(b, im, cx, cy, r, at):
    """A coin cut out of its photograph (centre and radius in `at`, as shares of the width) and laid at (cx, cy)."""
    p, n = b.p, round(r * 100)
    w = im.size[0]
    x, y, q = (v * w for v in at)
    im = im.crop((round(x - q), round(y - q), round(x + q), round(y + q))).resize((n, n), Image.LANCZOS)
    g = tl.lum(im)
    g = tl.soft(g, 2)
    v = g[n // 5:-n // 5, n // 5:-n // 5]
    lo, hi = np.percentile(v, 3), np.percentile(v, 97)
    art = Image.fromarray(tl.poster((g - lo) / (hi - lo), (.2, .4, .66), (p["m"], tl.mix(p["m"], p["s"], .6), p["s"], p["g"])))
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse([1, 1, n - 2, n - 2], fill=255)
    b.dot(cx, cy, r + 1.3, "g"); b.dot(cx, cy, r + .55, "m")
    b.im.paste(art, (round(cx * 50 - n / 2), round(cy * 50 - n / 2)), m)


def draw(shape):
    """The sea between India and Singapore, a coin of each place, and a barrier across the payment."""
    b = tl.Board(shape, PAPER)
    p = b.p
    # the map's middle and width in degrees; the two coins and their radius; the barrier's height
    (lon, lat, deg), (ax, ay), (zx, zy), r, h = {"square": ((90.5, 8.5, 34), (13.2, 17.5), (50.8, 46.5), 9.2, 23),
                                                 "wide": ((91, 10, 52), (13, 13), (51, 23), 9.4, 21)}[shape]
    size = tl.SIZES[shape]
    el = np.asarray(Image.fromarray(tl.terrain(lon, lat, deg, shape, WORK).el).resize(size, Image.BILINEAR)).astype(np.int16)
    land = tl.soft((el > 0).astype(np.float32), 2.5) > .5
    b.ground(Image.fromarray(np.where(land[..., None], np.array(p["q"]), np.array(p["g"])).astype(np.uint8)))
    at = lambda f: (ax + (zx - ax) * f, ay + (zy - ay) * f)
    b.line([at(0), at(.5)], 2.4, "y")
    for f in (.595, .65, .705):
        x, y = at(f); b.box(x - .8, y - .8, 1.6, 1.6)
    coin(b, tl.commons("File:1 Rupee William IV - 1835.png", WORK, 1280), ax, ay, r, RUPEE_AT)
    coin(b, tl.commons("File:Straits Settlements, One Dollar, Edward VII, 1904, - reverse.jpg", WORK, 1280), zx, zy, r, DOLLAR_AT)
    x, y = at(.5)
    w = 4.8
    b.box(x - w / 2 - .7, y - h / 2 - .7, w + 1.4, h + 1.4, "g")
    b.box(x - w / 2, y - h / 2, w, h, "y")
    for i in range(4):
        v = y - h / 2 + 1.6 + i * 5.2
        b.poly([(x - w / 2, v + 2), (x + w / 2, v), (x + w / 2, v + 2.2), (x - w / 2, v + 4.2)])
    return b.image()
