"""Thumbnail for "Cost of compliance for clinical establishments" (2017-09-02).

Shows: A real old stethoscope with a large price tag tied to it.

Yellow: the price tag, what the rules cost a small clinic. The article: "the standard may impose a cost of
around Rs.50 per patient, under the 'Realistic' case"

The real picture: Allison's differential binaural stethoscope, London, photograph by the Wellcome
Collection, undated. CC BY 4.0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Allison%E2%80%99s_differential_binaural_stethoscope,_London,_England_Wellcome_L0058150.jpg

Illustrative or chosen: The tag and its string are drawn, and the tag carries no figure. The stethoscope is
a historical one and stands for doctors in general.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/09/cost-of-compliance-for-clinical"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Allison's differential binaural stethoscope, London, date not given. Photograph, Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "An old stethoscope with a large yellow price tag tied to it."
WORK = tl.CACHE / "cost-of-compliance-for-clinical"
S = tl.U * tl.SS


def stethoscope(b, cx, cy, h, turn):
    """The photograph cut out from its pale ground, h cells tall before it is turned, its middle at cx, cy."""
    im = tl.commons("File:Allison’s differential binaural stethoscope, London, England Wellcome L0058150.jpg", WORK, 1280)
    w = h * im.size[0] / im.size[1]
    im = im.resize((round(w * S), round(h * S)), Image.LANCZOS).rotate(turn, Image.BICUBIC, expand=True, fillcolor=(225, 225, 225))
    g = tl.soft(tl.lum(im), 2)
    a = np.asarray(im, np.float32)
    ivory = tl.soft(np.clip((a[..., 0] - a[..., 2]) / 60, 0, 1), 3) > .45
    mask = Image.fromarray((((g < .5) | ivory) * 255).astype(np.uint8))
    art = tl.clean(tl.poster(g, (.30, .42), (b.p["m"], tl.mix(b.p["m"], b.p["s"], .5), b.p["s"])), 9)
    b.im.paste(Image.fromarray(art), (round((cx * S) - im.size[0] / 2), round((cy * S) - im.size[1] / 2)), mask)


def tag(b, x, y, w, h, turn):
    """A price tag tied by its eye at x, y: a yellow card with the sign for money, a note, on it."""
    t = np.radians(turn)
    at = lambda u, v: (x + u * np.cos(t) - v * np.sin(t), y + u * np.sin(t) + v * np.cos(t))
    quad = lambda u, v, p, q, k: b.poly([at(u, v), at(u + p, v), at(u + p, v + q), at(u, v + q)], k)
    c = w * .3
    b.poly([at(*q) for q in ((-w / 2 + c, -2.6), (w / 2 - c, -2.6), (w / 2, -2.6 + c), (w / 2, h - 2.6), (-w / 2, h - 2.6), (-w / 2, -2.6 + c))], "y")
    b.dot(x, y, 1.15, "m"); b.dot(x, y, .6, "g")
    nw, nh = w * .68, w * .4
    top = h * .36
    quad(-nw / 2, top, nw, nh, "m"); quad(-nw / 2 + .9, top + .9, nw - 1.8, nh - 1.8, "y")
    b.dot(*at(0, top + nh / 2), nh * .22, "m")
    for s in (-1, 1):
        quad(s * nw * .31 - .5, top + nh / 2 - .5, 1, 1, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    (sx, sy, sh, turn), (tx, ty, w, h), string = {
        "square": ((20.5, 32, 56, -24), (43, 33, 18, 25), ((26.6, 30.6), (34, 20), (43, 33))),
        "wide": ((21, 18, 31, -24), (43, 11.5, 14.5, 20), ((24.3, 17.6), (34, 3.5), (43, 11.5)))}[shape]
    stethoscope(b, sx, sy, sh, turn)
    tag(b, tx, ty, w, h, -8)
    b.curve(*string, "m", .6, 1.15)
    return b.image()
