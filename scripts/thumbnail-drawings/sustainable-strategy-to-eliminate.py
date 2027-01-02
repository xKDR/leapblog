"""Thumbnail for "Sustainable strategy to eliminate vector-borne diseases" (2017-02-28).

Shows: an old scientific drawing of a mosquito inside a ring of 72 watch posts. Half of the ring is solid.
The other half, ahead of the insect, is only dotted, so the way out is open.

Yellow: the 36 posts that work.

Finding: a disease that has been driven out comes back when nobody is watching for it, and India's watch is
half built. The article: "It must ensure that the eliminated diseases do not re-emerge. This requires a
surveillance system." And: "The government established 72 zonal Malaria offices to conduct entomological
surveillance but only 50% of these are functional." The ring has 72 posts, of which 36 are yellow.

The real picture: "A mosquito (Aedes aegypti)", coloured drawing by A. J. E. Terzi, Wellcome Collection
V0022549, CC BY 4.0, Wikimedia Commons. The file page gives no date. Cut out from its card and recoloured.
https://commons.wikimedia.org/wiki/File:A_mosquito_(Aedes_aegypti)._Coloured_drawing_by_A_Wellcome_V0022549.jpg

Aedes aegypti carries dengue and chikungunya, which the article names. The two diseases in the budget
speech have other carriers: a sandfly for kala-azar and the mosquito Culex quinquefasciatus for filariasis.
Illustrative: which posts stand together. The article gives their number, not their places.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/sustainable-strategy-to-eliminate"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A mosquito (Aedes aegypti). Coloured drawing by A. J. E. Terzi, undated, Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = ("A scientific drawing of a mosquito inside a ring of small squares. The half of the ring behind it is solid and "
       "yellow, and the half in front of it is only dotted.")

WORK = tl.CACHE / "sustainable-strategy-to-eliminate"
S = tl.U * tl.SS
NAME = "A mosquito (Aedes aegypti). Coloured drawing by A Wellcome V0022549.jpg"
POSTS, WORKING = 72, 36


def picture():
    f = next(iter((WORK / "sources").glob("commons-a-mosquito-aedes*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:" + NAME, WORK, 1280)


def mosquito(b, cx, cy, k):
    """The insect cut out of its card, k cells to one pixel of a copy 1280 wide, its waist at cx, cy."""
    im, f = picture(), 1.6                                       # cut out at 1.6 times that copy, then set to size
    w, h = 1280, round(im.size[1] * 1280 / im.size[0])
    im = im.resize((w, h), Image.LANCZOS)
    g = tl.lum(im)
    card = tl.soft(np.asarray(im.convert("L").filter(ImageFilter.MaxFilter(25)), np.float32) / 255, 20)
    rel = np.clip(g / np.maximum(card, .2), 0, 1)
    for x0, y0, x1, y1 in ((0, 1040, 225, h), (1085, 1030, w, h), (0, 1195, w, h), (480, 0, 850, 105),
                           (0, 1070, 360, 1094), (377, 1070, 961, 1094), (978, 1070, w, 1094), (0, 0, w, 7)):
        rel[y0:y1, x0:x1] = 1                                    # the labels, the scale, the torn paper, the ruled line
    yy, xx = np.mgrid[:h, :w]
    rel[(xx > 215) & (xx < 400) & (yy < 3 + (xx - 199) * .54 - 9)] = 1      # a scratch beside a leg
    size = (round(w * f), round(h * f))
    big = tl.soft(np.asarray(Image.fromarray((rel * 255).astype(np.uint8)).resize(size, Image.LANCZOS), np.float32) / 255, 1.6)
    p, ink = b.p, Image.fromarray(((big < .62) * 255).astype(np.uint8))
    flood = Image.new("L", (size[0] + 2, size[1] + 2), 0)        # what the card's ground cannot reach is a wing or the body
    flood.paste(ink.filter(ImageFilter.MaxFilter(5)), (1, 1))
    ImageDraw.floodfill(flood, (0, 0), 90)
    body = Image.fromarray(((np.asarray(flood)[1:-1, 1:-1] != 90) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
    row = np.arange(size[1])[:, None] / f
    legs = np.asarray(ink.filter(ImageFilter.MaxFilter(3))) > 0
    keep = np.where(np.abs(row - 520) < 130, (np.asarray(ink) > 0) | (np.asarray(body) > 0), legs)
    solid = joined((keep * 255).astype(np.uint8), (round(668 * f), round(560 * f)))
    tone = tl.poster(big, (.56, .66), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"]))
    thin = np.broadcast_to(np.abs(row - 520) >= 130, big.shape)
    tone[thin] = p["m"]
    out = (round(w * k * S), round(h * k * S))
    b.im.paste(Image.fromarray(tone).resize(out, Image.LANCZOS), (round((cx - 668 * k) * S), round((cy - 590 * k) * S)),
               Image.fromarray(solid).resize(out, Image.LANCZOS))


def joined(m, at):
    """Only what hangs together with the point `at`: the grain and the marks of the card go."""
    near = Image.fromarray(m).filter(ImageFilter.MaxFilter(7))
    ImageDraw.floodfill(near, at, 128)
    return np.where(np.asarray(near) == 128, m, 0).astype(np.uint8)


def ring(b, cx, cy, rx, ry, t):
    """72 posts at equal steps along an oval: the lower 36 solid, the upper 36 each a small dot."""
    a = np.linspace(0, 2 * np.pi, 20001)
    x, y = cx + rx * np.cos(a), cy + ry * np.sin(a)
    run = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    for i in range(POSTS):
        j = np.searchsorted(run, (i + .5) / POSTS * run[-1])
        if i < WORKING:
            b.box(x[j] - t / 2, y[j] - t / 2, t, t, "y")
        else:
            b.box(x[j] - t / 5, y[j] - t / 5, t * .4, t * .4, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        ring(b, 32, 32, 26.6, 26.6, 1.75)
        mosquito(b, 32, 31.4, .0312)
    else:
        ring(b, 32, 18, 27, 15, 1.35)
        mosquito(b, 32, 17.6, .0186)
    return b.image()
