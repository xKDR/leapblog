"""The blind spot in Indian arbitration: Fees, power, and structural oversights (27 February 2025).

Shows   A real statue of Justice, cut out against plain paper, with three straps of banknotes in one
        pan of her scales. The notes are drawn.
Yellow  The fees.
Finding "courts intervene and appoint retired judges as arbitrators, who unilaterally determine their
        own fees", and "Judges who design (or are expected to design) and implement arbitration
        appointment rules often later serve as arbitrators themselves".
Picture Justice, on the dome of the Old Bailey (Central Criminal Court), London, made 1905-1906 by
        F. W. Pomeroy, who died in 1924, so the sculpture is in the public domain. Two photographs of
        the same statue, one for each shape, both CC BY 2.0 and both on Wikimedia Commons:
        square  File:Statue of Justice - The Old Bailey - 8705733140.jpg, Ronnie Macdonald, 2013
        wide    File:The scales of justice (4984060658).jpg, James Cridland, 2010
Rights  The option the editor picked used File:Justice-2060093 1920.jpg (CC0). Neither its Commons page nor
        its Pixabay page names the statue or its sculptor; Pixabay gives only "Busan, South Korea". The
        statue could not be shown to be free to use, so this one took its place.
Note    The statue is in London, is not blindfolded and is not in the article. The notes are not a count.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/02/the-blind-spot-in-indian-arbitration"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Statue of Justice by F. W. Pomeroy, 1906, Old Bailey, London: photographs by Ronnie Macdonald and James Cridland, "
          "CC BY 2.0, via Wikimedia Commons, changed.")
ALT = "A statue of Justice holding a sword and scales, with yellow bundles of banknotes in one pan of the scales."
WORK = tl.CACHE / "the-blind-spot-in-indian-arbitration"
ONE = "File:Statue of Justice - The Old Bailey - 8705733140.jpg"
TWO = "File:The scales of justice (4984060658).jpg"


def statue(b, title, box, k, x0, y0, blur, cuts, red=False, chin=None):
    """The gilded figure cut out of its sky and laid in flat tones. box is the part of the full-size
    photograph used, k its enlargement on the 2x canvas, (x0, y0) where its corner goes.
    red reads the tones from the red channel, which shows the gilding best against a bright sky. chin
    is a point of the photograph whose shadow is lightened: in flat black it reads as an open mouth."""
    p = b.p
    im = tl.commons(title, WORK, None).crop(box)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    r, bl, g = a[..., 0], a[..., 2], tl.lum(im)
    solid = ((r - bl) > .06) | ((g < .45) & ((bl - r) < .22))
    if title == ONE:                                        # glints on the gilding, brighter than that sky ever is
        solid |= g > .72
    solid = tl.soft(solid.astype(np.float32), 4)
    solid = np.asarray(Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)), np.float32) / 255
    solid = np.clip((solid - .5) / .2, 0, 1)[..., None]
    tone = r if red else g
    if chin:
        yy, xx = np.mgrid[:tone.shape[0], :tone.shape[1]]
        d = np.hypot((xx - (chin[0] - box[0]) * k) / k, (yy - (chin[1] - box[1]) * k) / k)
        tone = tone + .17 * np.clip((40 - d) / 10, 0, 1) * np.clip((.62 - tl.soft(tone, 6)) / .2, 0, 1)
    art = tl.clean(tl.poster(tl.soft(tone, blur), cuts, (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 11)
    arr = np.asarray(b.im).copy()
    h, w = arr.shape[:2]
    sx, sy = max(0, -x0), max(0, -y0)
    art, solid = art[sy:sy + h - max(0, y0), sx:sx + w - max(0, x0)], solid[sy:sy + h - max(0, y0), sx:sx + w - max(0, x0)]
    part = arr[max(0, y0):max(0, y0) + art.shape[0], max(0, x0):max(0, x0) + art.shape[1]]
    part[:] = (part * (1 - solid) + art * solid).astype(np.uint8)
    b.ground(arr)


def notes(b, cx, base, w, h, gap=.3):
    """Three straps of banknotes, with a thin margin of the paper round them."""
    n = 3
    b.box(cx - w / 2 - gap, base - n * (h + gap), w + 2 * gap, n * (h + gap) + gap, "g")
    for i in range(n):
        t = base - (i + 1) * (h + gap) + gap
        b.box(cx - w / 2, t, w, h, "y")
        b.box(cx - w * .114, t, w * .227, h, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        k = 3200 / 1690
        box = (390, 230, 2100, 1920)
        statue(b, ONE, box, k, 0, 0, 3.5, (.205, .30, .50))
        at = lambda x, y: ((400 + x / .6 - box[0]) * k / 50, (200 + y / .6 - box[1]) * k / 50)
        cx, base = at(873, 972)
        notes(b, cx, base, 6.6, 1.45)
    else:
        f = 3616 / 590
        k = 2.02
        box = (1356, 1050, 2951, 2050)
        statue(b, TWO, box, k, 0, 0, 3.5, (.36, .56, .78), red=True, chin=(2089, 1352))
        s = (480 - 225) * f / 1500
        at = lambda x, y: ((225 * f + x * s - box[0]) * k / 50, (170 * f + y * s - box[1]) * k / 50)
        cx, base = at(1319, 512)
        notes(b, cx, base, 5.2, 1.15, .25)
    return b.image()
