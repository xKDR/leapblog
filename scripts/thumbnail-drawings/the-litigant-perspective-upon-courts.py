"""Thumbnail for "The litigant perspective upon courts" (2022-11-28).

Shows: a real brass balance. Five weights of the same size press one pan down. The wide picture also
draws the same five weights large, beside the balance.

Yellow: the five weights, one for each thing a litigant looks for in a court. The article: "The metrics
are independence, efficiency, effectiveness, predictability and access." They are equal because it
assumes "that the litigant assigns equal weights to each of these metrics".

The real picture: an apothecary's balance, Europe, 1901 to 1930. Photograph: Wellcome Collection, CC BY
4.0, Wikimedia Commons. The Commons page gives no photographer and no date for the photograph.
https://commons.wikimedia.org/wiki/File:Apothecary%27s_balance,_Europe,_1901-1930_Wellcome_L0057866.jpg

Illustrative: the balance was made to measure medicines and has nothing to do with a court; it stands for
weighing things up. The weights are ours. Changed: the table under the balance is left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/11/the-litigant-perspective-upon-courts"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("An apothecary's balance, Europe, 1901 to 1930. Photograph: Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "An old brass balance with five equal yellow weights pressing one of its two pans down."

WORK = tl.CACHE / "the-litigant-perspective-upon-courts"
S = tl.U * tl.SS
FIVE = ((1070, 1388), (1230, 1388), (990, 1462), (1150, 1492), (1310, 1462))      # where the weights stand in the photograph


def weight(b, x, y, z=1.0):
    """A brass weight standing at (x, y), z times the size of those in the pan: a round body with a small flat knob."""
    def drum(top, bottom, w, e, k):
        b.d.ellipse([(x - w / 2) * S, (bottom - e) * S, (x + w / 2) * S, (bottom + e) * S], fill=b.col(k))
        b.d.rectangle([(x - w / 2) * S, top * S, (x + w / 2) * S, bottom * S], fill=b.col(k))
        b.d.ellipse([(x - w / 2) * S, (top - e) * S, (x + w / 2) * S, (top + e) * S], fill=b.col(k))
    o, w = .28 * z, 4.6 * z
    drum(y - 4.3 * z, y, w + 2 * o, z + o, "m"); drum(y - 4.3 * z, y, w, z, "y")
    b.d.arc([(x - w / 2) * S, (y - 5.3 * z) * S, (x + w / 2) * S, (y - 3.3 * z) * S], 0, 180, fill=b.col("m"), width=round(o * S))
    drum(y - 5.9 * z, y - 4.4 * z, 1.7 * z + 2 * o, .45 * z + o, "m"); drum(y - 5.9 * z, y - 4.4 * z, 1.7 * z, .45 * z, "y")


def balance(p, k):
    """The balance in flat tones at k drawing pixels to a pixel of a copy 1516 x 2000, and the mask that cuts it out."""
    im = tl.commons("File:Apothecary's balance, Europe, 1901-1930 Wellcome L0057866.jpg", WORK, 2400)
    im = im.resize((round(1516 * k), round(2000 * k)), Image.LANCZOS)
    z = k / (3200 * .88 / 1670)                                        # blurs are in proportion to the size
    a, g = np.asarray(im, np.float32) / 255, tl.lum(im)
    sat = tl.soft(np.clip((a[..., 0] - a[..., 2]) * 3, 0, 1), 2 * z)
    m = (sat > .17) | (g > .42)
    yy, xx = np.mgrid[:g.shape[0], :g.shape[1]] / k
    m &= yy < 1534 + (xx - 45) * (1812 - 1534) / (1290 - 45)           # the table under it goes
    wood = tl.soft(np.clip((a[..., 0] - a[..., 1]) * 3, 0, 1), 5 * z) > .33
    half = tl.mix(p["m"], p["s"], .5)
    out = tl.poster(tl.soft(g, 3 * z), (.27, .42, .60), (p["m"], half, p["s"], p["q"]))
    flat = tl.poster(tl.soft(g, 10 * z), (.2, .5), (p["m"], half, p["s"]))
    wood &= (yy > 1240) & (((xx - 425) / 212) ** 2 + ((yy - 1270) / 128) ** 2 > 1)          # not the left pan
    out[wood] = flat[wood]
    glint = (xx > 1205) & (xx < 1290) & (yy > 1552) & (yy < 1595) & (((xx - 1150) / 266) ** 2 + ((yy - 1428) / 146) ** 2 > 1)
    out[glint], m[glint] = p["m"], True                                # a bracket that shines under the right pan
    return (Image.fromarray(tl.clean(out, 9 if z > .8 else 5)),
            Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5 if z > .8 else 3)))


def draw(shape):
    b = tl.Board(shape, PAPER)
    k = b.h * tl.SS * (.88 if shape == "square" else .9) / 1670        # the balance fills nine tenths of the height
    art, mask = balance(b.p, k)
    middle = 1600 if shape == "square" else 17.4 * S
    left, top = round(middle - 758 * k), round(b.h - 975 * k)          # centred on the balance
    b.im.paste(art, (left, top), mask)
    for x, y in FIVE:
        weight(b, (left + x * k) / S, (top + y * k) / S, k / (3200 * .88 / 1670))
    if shape == "wide":                                                # the same weights, large
        for x, y in ((-5, -6), (5, -6), (-10, 0), (0, 1.4), (10, 0)):
            weight(b, 47.8 + x, 26.6 + y, 1.62)
    return b.image()
