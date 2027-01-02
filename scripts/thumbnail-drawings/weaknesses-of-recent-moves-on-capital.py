"""Weaknesses of recent moves on capital controls for outbound capital flows (29 October 2016).

Shows   A sailing ship ready to leave a harbour, with a heavy chain hung across its way out. The coin on its
        sail says what it carries.
Yellow  The chain: the controls on money going abroad.
Finding Indians may invest abroad only with many permissions, and the new proposal keeps them: "The Indian
        regulatory framework governing capital outflows is complex, fragmented and unduly restrictive".

The real picture: "Frigate (PSF)", a pen drawing made for the American school-book publisher Pearson Scott
Foresman and given by the firm to the public domain. Artist and date are not named. Wikimedia Commons. Two tiny
figures on the deck are left out, and it is recoloured.
https://commons.wikimedia.org/wiki/File:Frigate_(PSF).png

Illustrative: the ship and the chain stand for capital and the controls on it, and are not in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/10/weaknesses-of-recent-moves-on-capital"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A frigate under sail. Pen drawing from the school books of Pearson Scott Foresman, artist and date not named, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old drawing of a sailing ship with a coin on its sail. A heavy yellow chain between two posts bars its way out of the harbour."

WORK = tl.CACHE / "weaknesses-of-recent-moves-on-capital"
S = tl.U * tl.SS


def ship(b, x, y, w):
    """The ship in black line, w cells wide with its corner at x, y. Its waterline is at .735 w below y."""
    im = tl.commons("File:Frigate (PSF).png", WORK, 1920)
    g = np.array(im.convert("L"))
    g[1165:1222, 585:652] = 255                                          # two figures on the deck
    size = (round(w * S), round(w * S * im.height / im.width))
    ink = Image.fromarray(255 - g).resize(size, Image.LANCZOS).point(lambda v: 255 if v > 105 else 0)
    b.im.paste(Image.new("RGB", size, b.p["m"]), (round(x * S), round(y * S)), ink)


def chain(b, a, z, sag, n, size):
    """A hanging chain of n links from a to z: links seen from the front and from the side in turn."""
    t = np.linspace(0, 1, 600)
    xs, ys = a[0] + (z[0] - a[0]) * t, a[1] + (z[1] - a[1]) * t + sag * 4 * t * (1 - t)
    along = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))])
    step = along[-1] / n
    at = lambda d: np.array([np.interp(d, along, xs), np.interp(d, along, ys)])
    L = step * .78                                                       # half the length of a link
    def rounded(c, d, l, h):                                             # a bar with round ends, l by h from its middle
        e = np.array([-d[1], d[0]])
        return [tuple((c + d * (s * (l - h) + h * np.cos(u)) + e * h * np.sin(u)) * S)
                for s, r in ((1, (-np.pi / 2, np.pi / 2)), (-1, (np.pi / 2, 3 * np.pi / 2))) for u in np.linspace(*r, 24)]
    def link(i, front):
        c, d = at((i + .5) * step), at((i + .6) * step) - at((i + .4) * step)
        d, o = d / np.hypot(*d), .28 * size                              # o: the black outline
        if front:
            h, t = .62 * size, .36 * size
            layers = ((L + o, h + o, 120), (L, h, 255), (L - t, h - t, 120), (L - t - o, .02, 0))
        else:
            layers = ((L + o * .6, .24 * size + o, 120), (L - o * .4, .24 * size, 255))
        paint = Image.new("L", b.im.size, 0)
        dr = ImageDraw.Draw(paint)
        for l, h, v in layers:
            dr.polygon(rounded(c, d, l, h), fill=v)
        for k, lo, hi in (("m", 60, 200), ("y", 199, 256)):
            b.im.paste(Image.new("RGB", b.im.size, b.p[k]), (0, 0), paint.point(lambda v: 255 if lo < v < hi else 0))
    for i in range(0, n, 2):
        link(i, True)
    for i in range(1, n, 2):
        link(i, False)


def coin(b, x, y, r):
    for f, k in ((1, "m"), (.84, "g"), (.66, "m"), (.54, "g")):
        b.dot(x, y, r * f, k)
    b.box(x - r * .22, y - r * .22, r * .44, r * .44)


def waves(b, top, seed):
    """Short runs of square pixels on the water."""
    rng = np.random.default_rng(seed)
    for j in range(int((b.rows - top) / 2.6)):
        x = rng.uniform(-3, 3)
        while x < b.cols:
            n = rng.integers(2, 6)
            for i in range(n):
                b.box(x + i * .9, top + 1.3 + j * 2.6, .5, .5, "q")
            x += n * .9 + rng.uniform(3, 8)


def post(b, x, y, w, h):
    b.box(x - w / 2, y, w, h); b.box(x - w * .72, y - w * .28, w * 1.44, w * .55)


def draw(shape):
    b = tl.Board(shape, PAPER)
    (sea, x, y, w, cap, half, top, sag, n, size) = ((42, 8.3, 6.2, 47.4, 43, 4.4, 45.4, 9.5, 13, 3) if shape == "square" else
                                                    (26, 15.6, 1.6, 32.8, 20, 3.4, 21.8, 8, 15, 2.5))
    b.box(0, sea, b.cols, b.rows - sea, "s")
    waves(b, sea + (4 if shape == "square" else 2.6), 29)
    ship(b, x, y, w)
    coin(b, x + w * .617, y + w * .345, w * .066)                        # on the main sail
    for px in (7, 57):
        post(b, px, cap, half, b.rows - cap)
    chain(b, (8.6, top), (55.4, top), sag, n, size)
    return b.image()
