"""An analysis of the SEBI WhatsApp orders: Some observations on regulation-making and adjudication (27 May 2021).

Shows   A real brass balance. A chat message with a share-price chart is in one pan and a page of rules in the other.
Yellow  The message: was it inside information or only gossip?
Finding The officer imposed "a penalty of Rs. 15 lakh", and "the Securities Appellate Tribunal (SAT) set aside the
        SEBI order. [...] for information to be UPSI, the recipient had to *know* that it was UPSI."
Picture Brass balance scale, about 1845, by Henry N. Hooper and Company and O. P. Drake. The Metropolitan Museum
        of Art, CC0, Wikimedia Commons, File:Balance scale MET DP318014.jpg
Illustrative  The two pans are level, but the article does not say the case was evenly balanced. The chart is no
        real share price. The balance is American and stands for weighing a case.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/05/an-analysis-of-sebi-whatsapp-orders"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Brass balance scale, about 1845, by Henry N. Hooper and Company and O. P. Drake. The Metropolitan Museum "
          "of Art, CC0, via Wikimedia Commons, changed.")
ALT = "An old brass balance with a yellow chat message showing a share-price chart in one pan and a page of text in the other."
WORK = tl.CACHE / "an-analysis-of-sebi-whatsapp-orders"
S = tl.U * tl.SS
# the balance's left, top and width in cells
LAYOUT = {"square": (4.5, 6.5, 55), "wide": (14, 1.2, 36)}


def scales(p, width):
    """The brass balance cut out in flat tones, `width` cells wide, and its mask."""
    f = width / 55
    im = tl.commons("File:Balance scale MET DP318014.jpg", WORK, 1920).crop((310, 120, 1626, 1350))
    w = round(width * S)
    im = im.resize((w, round(w * im.size[1] / im.size[0])), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    brass = tl.soft(((a[..., 0] - a[..., 2]) > .115).astype(np.float32), 2.5 * f) > .5
    d = np.asarray(im.convert("L"), np.float32) / 255
    h = a.shape[0]
    yy, xx = np.mgrid[0:h, 0:w]
    u, v = xx / w * 1316 + 310, yy / h * 1230 + 120                # back to the photograph's own pixels
    foot = (v < 1250 + (1 - np.abs(u - 964) / 110) * 28) & (np.abs(u - 964) < 110)
    plinth = (u > 784) & (u < 1145) & (v > 1194) & (v < 1330) & ~foot
    g = tl.soft(d, 5 * f)
    out = tl.clean(tl.poster(g, (.47, .66), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"])), 9 if f > .8 else 7)
    out[plinth] = p["m"]
    thin = ((v < 440) & (np.abs(u - 964) > 90)) | ((v > 400) & (v < 1135) & (np.abs(u - 964) > 90))
    out[thin] = p["m"]                                             # the beam and the hangers, in one dark tone
    keep = brass | plinth
    return Image.fromarray(out), Image.fromarray((keep * 255).astype(np.uint8))


def draw(shape):
    b = tl.Board(shape, PAPER)
    left, top, width = LAYOUT[shape]
    f = width / 55
    art, m = scales(b.p, width)
    b.im.paste(art, (round(left * S), round(top * S)), m)
    at = lambda u, v: (left + (u - 310) * width / 1316, top + (v - 120) * width / 1316)

    # the chat message, its foot on the left pan
    x, y = at(575, 1165)
    X = lambda a: x + a * f
    Y = lambda a: y + a * f
    bx, by, bw, bh, r, tail = -7.9, -15.4, 15.8, 12.2, 1.8, 3
    b.d.rounded_rectangle([round(X(bx) * S), round(Y(by) * S), round(X(bx + bw) * S) - 1, round(Y(by + bh) * S) - 1],
                          round(r * f * S), fill=b.p["y"])
    b.poly([(X(bx + 2.4), Y(by + bh - 1)), (X(bx + 2.4), Y(by + bh + tail)), (X(bx + 2.4 + tail * 1.5), Y(by + bh - 1))], "y")
    for i, (hi, lo, a, z) in enumerate(((3.2, 8.8, 4.6, 7.6), (1.7, 7.4, 3, 6), (0, 5.4, 1.1, 4.3))):
        cx, cy, cw = -5.7 + i * 4.4, -13.6, 2.6
        b.box(X(cx + cw / 2 - cw * .1), Y(cy + hi), cw * .2 * f, (lo - hi) * f, "m")
        b.box(X(cx), Y(cy + a), cw * f, (z - a) * f, "m")

    # the page of rules, on the right pan
    x, y = at(1350, 1160)
    b.box(X(-5.2), Y(-14.2), 10.4 * f, 14.2 * f, "m")
    b.box(X(-3.6), Y(-12.4), 4.6 * f, 1.2 * f, "g")
    for i in range(4):
        b.box(X(-3.6), Y(-9.9 + i * 2), (7.2 if i < 3 else 4.4) * f, .8 * f, "g")
    return b.image()
