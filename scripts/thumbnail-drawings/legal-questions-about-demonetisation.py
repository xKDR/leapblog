"""Legal questions about demonetisation: What happens to the assets that back extinguished rupee notes (18 November 2016).

Shows   A real vault stacked with gold bars, with a large label hung in front of it. The line on the label
        where a name should stand is blank.
Yellow  The gold: what backs the notes, and what is left over when notes are never brought back.
Finding The law does not say who gets the surplus: "there is legal uncertainty on what happens to the surplus
        reserves or income accruing to RBI, whether as a result of a one-time demonetisation event or due
        to its regular operations."
The real picture: "Photograph of a vault with gold bars", about 1935, photographer not named, the National
Archives of the United States (NARA 296609), public domain, Wikimedia Commons. Cropped and recoloured.
https://commons.wikimedia.org/wiki/File:Photograph_of_a_vault_with_gold_bars_-_NARA_-_296609.jpg
Illustrative: the photograph comes from an American archive, whose page does not say which vault it is. It is
not the Reserve Bank of India. The article names bullion as one of the three usual kinds of asset.
The label is drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/legal-questions-about-demonetisation"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A vault with gold bars, about 1935. Photographer not named, US National Archives, public domain, via Wikimedia Commons, "
          "changed.")
ALT = "A vault stacked to the ceiling with yellow gold bars, and hanging in front of it a large label with a blank dotted line for a name."

WORK = tl.CACHE / "legal-questions-about-demonetisation"
S = tl.U * tl.SS
# the stacks of bars on the copy 1280 wide
GOLD = [[(58, 128), (336, 172), (338, 318), (388, 322), (386, 838), (60, 978)],
        [(588, 220), (800, 250), (804, 340), (804, 420), (768, 424), (766, 560), (726, 570), (752, 582), (728, 706), (594, 756)],
        [(800, 226), (826, 198), (1274, 134), (1274, 756), (924, 690), (880, 560), (844, 424), (804, 420)]]
CROP = {"square": (62, 12, 1022, 972), "wide": (62, 124, 1270, 804)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    x0, y0, x1, y1 = CROP[shape]
    w, h = b.im.size
    k = w / (x1 - x0)
    im = tl.commons("File:Photograph of a vault with gold bars - NARA - 296609.jpg", WORK, 1280)
    g = tl.soft(tl.lum(im.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS)), 5)
    m = Image.new("L", (w, h), 0)
    for ring in GOLD:
        ImageDraw.Draw(m).polygon([((x - x0) * k, (y - y0) * k) for x, y in ring], fill=255)
    gold = np.asarray(m) > 127
    out = tl.poster(g, (.2, .36), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"]))
    far = tl.soft(g, 60)                                                 # each bar against the light that falls on its part of the wall
    bars = tl.poster(g - far * .55, (.125,), (p["m"], p["y"]))
    dark = g < .16
    out[gold] = bars[gold]
    out[gold & dark] = p["m"]
    b.ground(tl.clean(out, 9))
    x, y, w, h = (17, 24, 30, 19) if shape == "square" else (19.5, 11, 25, 15.5)          # the label on its string
    mid, c = x + w / 2, 3.4
    b.line([(mid, 0), (mid, y + 2.5)], 1.1); b.line([(mid, 0), (mid, y + 2.5)], .5, "g")
    edge = lambda o: [(x + c - o * .4, y - o), (x + w - c + o * .4, y - o), (x + w + o, y + c - o * .4), (x + w + o, y + h + o), (x - o, y + h + o), (x - o, y + c - o * .4)]
    b.poly(edge(.8)); b.poly(edge(0), "g")
    b.dot(mid, y + 2.9, 1.5); b.dot(mid, y + 2.9, .7, "g")
    b.line([(mid, y - .8), (mid, y + 2.3)], .5)
    b.box(x + 3.5, y + h * .42, w * .3, 1.3, "s")
    n = round((w - 7) / 2)
    for i in range(n + 1):                                               # the blank where a name should stand
        b.box(x + 3.5 + i * (w - 8.1) / n, y + h * .74, 1.1, 1.1)
    return b.image()
