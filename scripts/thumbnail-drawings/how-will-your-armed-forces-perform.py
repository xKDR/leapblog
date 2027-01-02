"""How will your armed forces perform? (12 October 2016).

Shows   A heavy gun aimed at a target. The dotted line between them is the shot that has never been fired,
        and the target has no mark on it.
Yellow  The untouched target.
Finding Nobody can know how good an army is until there is a war: "In peace time, years and years go by with no
        feedback loop about performance."

The real picture: "Howitzer (PSF)", a pen drawing made for the American school-book publisher Pearson Scott
Foresman and given by the firm to the public domain. Artist and date are not named. Wikimedia Commons. Cut out
(a soldier beside the gun and the ground are left off), turned to face right, and recoloured.
https://commons.wikimedia.org/wiki/File:Howitzer_(PSF).png

Illustrative: the gun and the target stand for armed forces in general. Neither is in the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/10/how-will-your-armed-forces-perform"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A howitzer. Pen drawing from the school books of Pearson Scott Foresman, artist and date not named, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "A heavy gun aimed at a large yellow target. A dotted line runs from the gun to the target, which has no mark on it."

WORK = tl.CACHE / "how-will-your-armed-forces-perform"
S = tl.U * tl.SS
KEEP = [(0, 0), (1060, 0), (1135, 440), (1130, 560), (985, 600), (975, 690), (960, 740), (820, 745), (790, 800), (1000, 890), (1215, 1040), (1190, 1085),
        (985, 1000), (960, 1070), (800, 1070), (640, 850), (560, 850), (480, 905), (250, 920), (60, 930), (60, 560), (0, 300)]


def gun(b, x, y, w):
    """The gun, w cells wide with its corner at x, y, facing right."""
    im = tl.commons("File:Howitzer (PSF).png", WORK, 1920)
    k = w * S / 1215
    size = (round(im.width * k), round(im.height * k))
    g = tl.lum(im.resize(size, Image.LANCZOS))
    zone = Image.new("L", size, 0)
    ImageDraw.Draw(zone).polygon([(u * k, v * k) for u, v in KEEP], fill=255)
    ink = (g < .55) & (np.asarray(zone) > 0)
    small = tuple(-(-v // 4) for v in size)                              # what the outline encloses, found on a small copy
    shut = Image.fromarray((ink * 255).astype(np.uint8)).resize(small, Image.BOX).point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(3))
    edge = Image.new("L", (small[0] + 2, small[1] + 2), 0)
    edge.paste(shut, (1, 1))
    ImageDraw.floodfill(edge, (0, 0), 90)
    body = edge.point(lambda v: 0 if v == 90 else 255).crop((1, 1, small[0] + 1, small[1] + 1)).filter(ImageFilter.MinFilter(3)).resize(size, Image.BICUBIC)
    out = np.zeros((size[1], size[0], 3), np.uint8)
    out[:] = tl.mix(b.p["q"], b.p["s"], .25)
    out[ink] = b.p["m"]
    mask = Image.fromarray(((np.asarray(body) > 127) | ink).astype(np.uint8) * 255)
    flip = lambda i: i.transpose(Image.FLIP_LEFT_RIGHT)
    pic, mask = flip(Image.fromarray(out).crop((0, 0, round(w * S), size[1]))), flip(mask.crop((0, 0, round(w * S), size[1])))
    b.im.paste(pic, (round(x * S), round(y * S)), mask)


def target(b, x, y, r):
    for f, c in ((1, "m"), (.94, "y"), (.7, "m"), (.64, "y"), (.44, "m"), (.38, "y"), (.15, "m")):
        b.dot(x, y, r * f, c)


def draw(shape):
    b = tl.Board(shape, PAPER)
    (x, y, w), (tx, ty, r) = ((5.2, 27.4, 35.4), (48.6, 14.9, 10)) if shape == "square" else ((4, 3.8, 33.5), (51, 12.4, 9))
    gun(b, x, y, w)
    target(b, tx, ty, r)
    mx, my = x + w * .985, y + w * .035                                  # the muzzle
    far = np.hypot(tx - mx, ty - my)
    n = 3
    for i in range(n):                                                   # the shot nobody has fired
        d = .6 + (far - r - .6) * (i + 1) / (n + 1)
        b.box(mx + (tx - mx) * d / far - .4, my + (ty - my) * d / far - .4, .8, .8)
    return b.image()
