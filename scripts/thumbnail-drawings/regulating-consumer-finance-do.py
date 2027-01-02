"""Regulating consumer finance: do disclosures matter? The case of life insurance (November 2017).

Shows   A pair of spectacles held in front of a policy that is full of small print. Through the glasses only
        one line can be read.
Yellow  The one line that gets through to the reader.
Finding People offered a life insurance policy took in one fact, its rate of return, and tuned out when more
        was added: "The only disclosure that was read and understood by customers was that of returns."
The real picture: Spectacles (PSF), an ink drawing made for the textbook publisher Pearson Scott Foresman and
given to the public domain, Wikimedia Commons. The frame is filled in and its arms are taken away.
https://commons.wikimedia.org/wiki/File:Spectacles_(PSF).png
Illustrative: the policy is invented and copies no real document; its words are bars.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/11/regulating-consumer-finance-do"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Spectacles, ink drawing by Pearson Scott Foresman, date not given, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("A pair of black spectacles in front of a policy covered in small print. Through the lenses only one "
       "line stands out, in yellow.")

WORK = tl.CACHE / "regulating-consumer-finance-do"
S = tl.U * tl.SS
# the edge of each lens, and the gap for the nose, in 1300ths of the width of the spectacles
LEFT = [(112, 90), (150, 55), (225, 32), (305, 30), (410, 45), (480, 74), (524, 118), (540, 170), (532, 240), (502, 312), (452, 370),
        (390, 408), (325, 422), (260, 410), (200, 375), (155, 325), (125, 260), (108, 180)]
RIGHT = [(766, 170), (785, 115), (830, 64), (890, 40), (980, 30), (1070, 40), (1140, 60), (1182, 95), (1196, 160), (1193, 230),
         (1168, 310), (1120, 370), (1050, 412), (985, 425), (920, 412), (860, 372), (807, 310), (776, 240)]
NOSE = [(655, 112), (712, 135), (730, 200), (765, 290), (780, 390), (655, 460), (530, 390), (547, 290), (582, 200), (598, 135)]


def smooth(p, n=12):
    """A soft closed curve through the points."""
    p, out = np.array(p, float), []
    for i in range(len(p)):
        a, b, c, d = (p[(i + k) % len(p)] for k in (-1, 0, 1, 2))
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def spectacles(w):
    """The frame and the lenses as two masks, w cells wide."""
    f = WORK / "sources" / "commons-spectacles-psf.png"
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Spectacles (PSF).png", WORK, 1280)
    ink = Image.fromarray(((tl.lum(im) < .5) * 255).astype(np.uint8)).crop((81, 133, 1183, 688))
    k, pad = 1102 / 1300, 30
    size = (ink.size[0] + 2 * pad, ink.size[1] + 2 * pad)
    at = lambda p: [(x * k + pad, y * k + pad) for x, y in p]
    out = Image.new("L", size, 0)
    out.paste(ink, (pad, pad))
    ImageDraw.floodfill(out, (0, 0), 128)
    frame = out.point(lambda v: 0 if v == 128 else 255)
    d = ImageDraw.Draw(frame)
    for p in ([(-50, 400), (168, 375), (222, 400), (222, 760), (-50, 760)], [(1350, 400), (1142, 378), (1075, 420), (1075, 760), (1350, 760)]):
        d.polygon(at(p), fill=0)                                             # the arms
    lens = Image.new("L", size, 0)
    d = ImageDraw.Draw(lens)
    for p in (LEFT, RIGHT):
        d.polygon([tuple(q) for q in at(smooth(p))], fill=255)
    rim = np.asarray(lens.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 if v > 6 else 0))
    nose = Image.new("L", size, 0)
    ImageDraw.Draw(nose).polygon([tuple(q) for q in at(smooth(NOSE))], fill=255)
    a = np.where(np.asarray(nose) > 0, 0, np.asarray(frame))
    a = np.where(np.asarray(lens) > 0, 0, np.maximum(a, rim))
    frame = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 127 else 0)
    size = (round(w * S), round(w * S * size[1] / size[0]))
    return [m.resize(size, Image.LANCZOS) for m in (frame, lens)]


def words(b, x0, x1, y, h, k, rng, gap=.7, sizes=(.8, 1.6, 2.4, 3.2, 4)):
    x = x0
    while x1 - x > .5:
        w = min(rng.choice(sizes), x1 - x)
        b.box(x, y, w, h, k)
        x += w + gap


# page    left, top, width, height; head: the title bar; text: first line, last line
# glasses left, top, width; line: top and height of the yellow line; near: the lines above and below it
LAYOUT = {"square": dict(page=(11, 4, 42, 56), head=(21, 8.4, 22, 2.4), text=(14.6, 56), glasses=(2.6, 21.2, 58.8),
                         line=(30.2, 5), near=(26.6, 38.1)),
          "wide": dict(page=(6, 2.5, 52, 31), head=(23, 5.9, 18, 1.6), text=(9.8, 29.5), glasses=(9.6, 7.9, 44.8),
                       line=(14.8, 3.8), near=(11.9, 20.9))}


def draw(shape):
    b, l = tl.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h = l["page"]
    b.box(x, y, w, h); b.box(x + .7, y + .7, w - 1.4, h - 1.4, "g")
    b.frame(x + 2, y + 2, w - 4, h - 4, "s", .5)
    b.box(*l["head"])
    rng = np.random.default_rng(4)
    for ty in np.arange(*l["text"], 1.9):
        words(b, x + 5, x + w - 5, ty, .8, "s", rng)
    frame, lens = spectacles(l["glasses"][2])
    at = (round(l["glasses"][0] * S), round(l["glasses"][1] * S))
    seen = tl.Board(shape, PAPER)                                            # what the reader sees through the lenses
    for ty in l["near"]:
        words(seen, 4, 60, ty, 1.3, "q", rng, 1.1, (2, 3, 4.4))
    ty, th = l["line"]
    seen.box(0, ty, 64, th, "y")
    words(seen, l["glasses"][0] + 6.5, 64, ty + th * .36, th * .28, "m", np.random.default_rng(9), 1.2, (2.4, 3.6, 5))
    m = Image.new("L", b.im.size, 0)
    m.paste(lens, at)
    b.im.paste(seen.im, (0, 0), m)
    b.im.paste(b.p["m"], (*at, at[0] + frame.size[0], at[1] + frame.size[1]), frame)
    return b.image()
