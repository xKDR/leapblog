"""Thumbnail for "Why is India's business history important?" (2018-10-29).

Shows: a real hundi of 1824, the old Indian bill of exchange, joined by dots to a bank card of today.

Yellow: the seal on the hundi and the card, the link between business then and now. The article: "We can
then connect the past with the present by asking, are these hubs similar or are they different?"

The real picture: "Copy of Hoondee in Payment of Moorcroft's Ransom", a later photograph, photographer
unknown, Library of Congress (World Digital Library), public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Copy_of_Hoondee_in_Payment_of_Moorcroft%E2%80%99s_Ransom_WDL11460.png

Illustrative: the article does not mention hundis. This one was signed by William Moorcroft, an Englishman
of the East India Company, to pay a ransom of 11,000 rupees, so it is not an Indian merchant's own paper.
The bank card is drawn and copies no real card.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/10/why-is-indias-business-history-important"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Copy of a hundi signed by William Moorcroft, 1824. Later photograph, photographer unknown, Library of Congress, public domain, via Wikimedia Commons, changed."
ALT = "An old handwritten bill of exchange with a yellow seal, joined by a dotted line to a yellow bank card."

WORK = tl.CACHE / "why-is-indias-business-history-important"
S = tl.U * tl.SS

HUNDI = "File:Copy of Hoondee in Payment of Moorcroft\u2019s Ransom WDL11460.png"

# the paper's left, top and width; the card's left, top and size against the square's; the dots between
LAYOUT = {"square": (5, 5, 54, 19, 45.4, 1, [(31.4, 39.45 + i * 1.95) for i in range(3)]),
          "wide": (3.5, 3.5, 36, 42, 22.5, .75, [(19.5, 27.4)] + [(19.5 + i * 2.4, 29.8) for i in range(9)])}


def draw(shape):
    b = tl.Board(shape, PAPER)
    x0, y0, w, x, y, u, dots = LAYOUT[shape]
    im = tl.commons(HUNDI, WORK, None).convert("RGB").crop((333, 332, 905, 676))
    h = w * 344 / 572
    z = w / 54
    im = im.resize((round(w * S), round(h * S)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 3.5 * z)
    back = tl.soft(tl.lum(im), 90 * z)
    out = np.zeros(g.shape + (3,), np.uint8); out[:] = b.p["q"]
    out[g < back - .11] = b.p["m"]
    b.box(x0 - .9, y0 - .9, w + 1.8, h + 1.8, "m")
    b.im.paste(Image.fromarray(tl.clean(out, 5)), (round(x0 * S), round(y0 * S)))
    # the seal, in yellow
    cx, cy = x0 + (597 - 333) / 572 * w, y0 + (635 - 332) / 344 * h
    rx, ry = 3.5 * z, 2.75 * z
    box = tuple(round(v * S) for v in (cx - rx, cy - ry, cx + rx, cy + ry))
    part = np.asarray(im.crop((box[0] - round(x0 * S), box[1] - round(y0 * S), box[2] - round(x0 * S), box[3] - round(y0 * S))))
    pg = tl.soft(tl.lum(part), 3 * z)
    seal = np.zeros(pg.shape + (3,), np.uint8); seal[:] = b.p["y"]; seal[pg > tl.soft(tl.lum(part), 22 * z) + .05] = b.p["m"]
    m = Image.new("L", (seal.shape[1], seal.shape[0]), 0)
    ImageDraw.Draw(m).ellipse([0, 0, m.width - 1, m.height - 1], fill=255)
    b.d.ellipse([box[0] - 30, box[1] - 30, box[2] + 30, box[3] + 30], fill=b.p["q"])
    b.im.paste(Image.fromarray(tl.clean(seal, 5)), box[:2], m)
    # a bank card, on the same thread
    for dx, dy in dots:
        b.box(dx, dy, 1.2, 1.2, "m")
    R = lambda a, c, d, e, k: b.box(x + a * u, y + c * u, d * u, e * u, k)
    R(0, 0, 26, 14.6, "y")
    R(0, 2.6, 26, 2.8, "m")
    R(2.4, 7.6, 4, 3.2, "m")
    for i in range(4):
        R(9.4 + i * 3.7, 8.5, 2.6, 1.4, "m")
    R(9.4, 11.3, 8, .9, "m")
    return b.image()
