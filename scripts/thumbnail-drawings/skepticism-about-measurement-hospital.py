"""Skepticism about measurement: Hospital beds edition (24 June 2020).

Shows   A long hospital ward with two rows of made beds, from a photograph of a model. Under it, four breathing
        machines in dotted outline, because they were not there.
Yellow  The places where the ventilators should have been.
Finding "In the seven districts where the CAG audited district hospitals, the CAG *found no ventilators*."
Picture Model of the Lister Ward, Glasgow Royal Infirmary. Photograph from the Wellcome Collection, CC BY 4.0,
        Wikimedia Commons, File:Model of the Lister Ward. Wellcome M0000718.jpg
Illustrative  The ward is a model of an old one in Glasgow, not a hospital in Uttar Pradesh. Four machines is
        illustrative: the number found was zero. The wide picture shows less of the ceiling.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/06/skepticism-about-measurement-hospital"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Model of the Lister Ward, Glasgow Royal Infirmary. Photograph from the Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "A hospital ward with two rows of beds, and under it four yellow spaces with dotted outlines of missing breathing machines."
WORK = tl.CACHE / "skepticism-about-measurement-hospital"
WARD = "File:Model of the Lister Ward. Wellcome M0000718.jpg"
# the part of the photograph (700 wide) from top to bottom; machines: width, height, gap of their yellow places
LAYOUT = {"square": ((52, 357), 12.5, 15, 2.4), "wide": ((172, 347), 8.5, 9.4, 4)}


def dotted(b, pts, k="m", t=.7, gap=1.45):
    """A dotted outline of small squares along straight runs, evenly spaced from corner to corner."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, round(max(abs(x1 - x0), abs(y1 - y0)) / gap))
        for i in range(n + 1):
            b.box(x0 + (x1 - x0) * i / n - t / 2, y0 + (y1 - y0) * i / n - t / 2, t, t, k)


def ventilator(b, cx, top, f):
    """A breathing machine that is not there: the dotted outline of a screen on a stand, 9.5f wide and 11.6f high."""
    P = lambda u, v: (cx + u * f, top + v * f)
    dotted(b, [P(-4.4, 0), P(4.4, 0), P(4.4, 7.2), P(-4.4, 7.2), P(-4.4, 0)], "m", .75 * f, 1.46 * f)
    b.line([P(-2.9, 3.6), P(-1.3, 3.6), P(-.5, 1.9), P(.6, 5.3), P(1.4, 3.6), P(2.9, 3.6)], .6 * f, "m")
    for v in (8.3, 9.75):
        b.box(cx - .375 * f, top + v * f, .75 * f, .75 * f, "m")
    dotted(b, [P(-2.93, 11.2), P(2.93, 11.2)], "m", .75 * f, 1.46 * f)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    (v0, v1), size, tall, gap = LAYOUT[shape]
    im = tl.commons(WARD, WORK, 1920)
    k = im.size[0] / 700
    im = im.crop((round(104 * k), round(v0 * k), round(594 * k), round(v1 * k)))
    w = b.w * tl.SS
    h = round(w * im.size[1] / im.size[0])
    im = im.resize((w, h), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4)
    cols = (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])
    low, high = tl.poster(g, (.2, .38, .6, .955), cols), tl.poster(g, (.2, .38, .58, .74), cols)
    cut = Image.new("L", im.size, 0)                     # the floor and the beds keep their whites; walls and ceiling go plain
    at = lambda u, v: ((u - 104) / 490 * w, (v - v0) / (v1 - v0) * h)
    ImageDraw.Draw(cut).polygon([at(*q) for q in ((90, 270), (292, 228), (402, 228), (600, 270), (600, 360), (90, 360))], fill=255)
    out = tl.clean(np.where((np.asarray(cut) > 0)[..., None], low, high), 13)
    art = Image.fromarray(out)
    d = ImageDraw.Draw(art)
    drop = (v0 - 52) / 490 * 1600                        # these shapes were read off the square, in its own pixels
    for pts in (((0, 0), (1600, 0), (1600, 45), (1500, 98), (1068, 318), (900, 400), (720, 310), (512, 318), (165, 145), (0, 45)),
                ((360, 262), (504, 322), (504, 480), (360, 505)), ((720, 300), (880, 300), (880, 520), (720, 520)),
                ((560, 320), (720, 310), (714, 436), (560, 436))):
        d.polygon([(x * tl.SS, (y - drop) * tl.SS) for x, y in pts], fill=p["g"])
    d.ellipse([(1274 * 2, (940 - drop) * 2), (1300 * 2, (966 - drop) * 2)], fill=p["q"])
    b.im.paste(art, (0, 0))
    y = h / (tl.U * tl.SS)
    b.box(0, y, 64, 1, "m")
    n, f = 4, tall / 15
    x0 = (64 - n * size - (n - 1) * gap) / 2
    top = y + 1 + (b.rows - y - 1 - tall) / 2
    for i in range(n):
        x = x0 + i * (size + gap)
        b.box(x, top, size, tall, "y")
        ventilator(b, x + size / 2, top + 1.9 * f, f)
    return b.image()
