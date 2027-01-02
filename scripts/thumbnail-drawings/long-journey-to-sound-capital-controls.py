"""Thumbnail for "Long journey to sound capital controls on foreign currency borrowing" (2016-11-18).

Shows: a real parasol of the 1850s, turned upright, in heavy rain. It keeps one dollar coin dry. The other
coins stand in the rain.

Yellow: the one dollar coin that is covered, the borrowing that must be insured against a fall in the rupee.

Finding: a committee asked that all Indian firms that borrow in dollars insure against the exchange rate, and
the rule came late and for a few firms only. The article: "Even then, RBI mandated hedging only for
infrastructure firms that borrow for less than 5 years."

The real picture: "Parasol", European, 1850-59, silk, ivory, wood and metal, The Metropolitan Museum of Art,
accession number 56.30.2, CC0, Wikimedia Commons. The silk is cut out, turned and recoloured; the stick and
the tip are drawn again over the real ones.
https://commons.wikimedia.org/wiki/File:Parasol_MET_56.30.2_CP4.jpg

Illustrative: the coins are drawn, and one in three or one in five is not a share from the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/long-journey-to-sound-capital-controls"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A European parasol of silk, ivory, wood and metal, 1850-59, The Metropolitan Museum of Art, CC0, via Wikimedia Commons, "
          "changed.")
ALT = "An old silk parasol in the rain. It covers one yellow dollar coin, and the other coins stand in the rain."

WORK = tl.CACHE / "long-journey-to-sound-capital-controls"
S = tl.U * tl.SS
TIP, END, TURN = (250, 456), (1700, 1524), -53.6                          # the stick on the picture 1920 wide, and its turn
# scale of the silk (cells per 1000 pixels of the picture), where the stick meets it, foot of the stick, coins, ground
LAYOUT = {"square": dict(k=27, top=(32, 11), foot=40.6, coins=(11, 32, 53), r=6.4, ground=57),
          "wide": dict(k=17, top=(32, 5.4), foot=21.6, coins=(8, 20, 32, 44, 56), r=4.2, ground=33)}


def picture():
    """The photograph, from the cache when it is there: a redraw then needs no network."""
    kept = next((WORK / "sources").glob("commons-parasol-met-56-30-2*"), None)
    return Image.open(kept).convert("RGB") if kept else tl.commons("File:Parasol MET 56.30.2 CP4.jpg", WORK, 1920)


def silk():
    """The silk of the parasol, cut out and turned upright: brightness, mask, and where its crown is."""
    im = picture()
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    m = ((a.max(-1) - a.min(-1) > .13) | (tl.lum(im) < .35)) * 255
    m = Image.fromarray(m.astype(np.uint8)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15))
    hit = m.copy()
    ImageDraw.floodfill(hit, (760, 900), 99)                               # the silk alone, without the stick
    m = Image.fromarray(((np.asarray(hit) == 99) * 255).astype(np.uint8))
    crown = (478, 620)
    turn = lambda i, f: i.rotate(TURN, Image.BICUBIC, center=crown, translate=(960 - crown[0], 300 - crown[1]), fillcolor=f)
    return turn(im, (255, 255, 255)), turn(m, 0)


def coin(b, x, y, r, k):
    """A coin with a dollar sign of square pixels."""
    b.dot(x, y, r, k)
    ink = "m" if k == "y" else "g"
    b.dot(x, y, r * .84, ink); b.dot(x, y, r * .74, k)
    u = r * .155
    rows = ("..#..", ".####", "#....", ".###.", "....#", "####.", "..#..")
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                b.box(x + (i - 2.5) * u, y + (j - 3.5) * u, u + .02, u + .02, ink)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, k, (cx, cy) = b.p, at["k"], at["top"]
    im, mask = silk()
    n = round(k * 1.92 * S), round(k * 1.76 * S)
    im, mask = im.resize(n, Image.LANCZOS), mask.resize(n, Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
    x0, y0 = round(cx * S - 960 / 1000 * k * S), round(cy * S - 300 / 1000 * k * S)
    on = np.asarray(mask) > 0
    cols = np.where(on.any(0))[0]
    left, right = (x0 + cols[0]) / S, (x0 + cols[-1]) / S
    low = lambda x: (y0 + np.where(on[:, min(max(round(x * S) - x0, 0), n[0] - 1)])[0].max()) / S
    # the rain: none under the silk, and it stops above the coins
    t, long, gap, n_ = (.6, 2.2, 3.6, 4) if shape == "square" else (.45, 1.7, 2.9, 6)
    first = 2.6 if shape == "square" else 3.8
    for side in (-1, 1):
        for i in range(n_):
            x = b.cols / 2 + side * (b.cols / 2 - first - i * gap)
            for j in range(20):
                y = (3.2 if shape == "square" else 2) + (j + (i % 2) * .5) * long * 2.1
                if left - .5 < x < right + .5 or y + long > at["ground"] - 2 * at["r"] - 1:
                    continue
                b.box(x - t / 2, y, t, long, "s")
    b.line([(cx, cy - .17 * k), (cx, cy)], .034 * k, "m")                   # the tip and the stick
    b.line([(cx, cy), (cx, at["foot"])], .036 * k, "m")
    r = .062 * k
    b.line([(cx + r - r * np.cos(a), at["foot"] + r * np.sin(a)) for a in np.linspace(0, np.pi, 40)], .036 * k, "m")
    g = tl.lum(im)
    even = np.where(on, g, g[on].mean())                                   # even out the light, which falls from the right
    g = .45 + (tl.soft(g, 3) - tl.soft(even, 160)) * 1.25 + (tl.soft(even, 160) - g[on].mean()) * .3
    tone = tl.poster(g, (.39, .47, .57), (p["m"], tl.mix(p["m"], p["s"], .35), tl.mix(p["m"], p["s"], .8), p["q"]))
    b.im.paste(Image.fromarray(tl.clean(tone, 7)), (x0, y0), mask)
    for c in at["coins"]:
        coin(b, c, at["ground"] - at["r"], at["r"], "y" if abs(c - cx) < 1 else "m")
    return b.image()
