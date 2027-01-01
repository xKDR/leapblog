"""Thumbnail for "Applicability of the IBC to public sector enterprises: The case of Hindustan Antibiotics Ltd" (2020-02-18).

Shows: a real antibiotic bottle from a museum, turned upright, beside three demands for payment.

Yellow: the three demands. The article: "Three public sector banks have sent recovery notices to the company under
the Securitisation and Reconstruction of Financial Assets and Enforcement of Securities Interest Act, 2002
(SARFAESI Act)." The authors' view: "We believe that there is nothing in the IBC that precludes its use by PSEs."

The real picture: a bottle of the antibiotic Terramycin with its carton. Wellcome Collection (L0058544), CC BY 4.0,
via Wikimedia Commons. Only the bottle is kept.
https://commons.wikimedia.org/wiki/File:Bottle_of_Terramycin_with_original_contents_and_original_car_Wellcome_L0058544.jpg

Illustrative: the bottle is not one made by Hindustan Antibiotics. A plain label and a cross are drawn over the
maker's label. The picture shows the unpaid debt, not the government's ownership. The notices went out under
SARFAESI, not under the IBC.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/02/applicability-of-ibc-to-public-sector"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A bottle of the antibiotic Terramycin with its carton. Photograph from the Wellcome Collection (L0058544), CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An old antibiotic bottle with a cross on its label beside three yellow demands for payment."

WORK = tl.CACHE / "applicability-of-ibc-to-public-sector"

VIAL = "File:Bottle of Terramycin with original contents and original car Wellcome L0058544.jpg"

def arc(p, q, lift, n=40):
    """Points from p to q on a curve that rises by `lift` in the middle."""
    return [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - 4 * lift * t * (1 - t)) for t in (i / n for i in range(n + 1))]

def vial(p, height):
    """The small bottle of the photograph, turned upright, in flat tones, with a plain label drawn over its maker's."""
    im = tl.commons(VIAL, WORK)
    k = im.size[0] / 3840
    cx, cy, r = 2933 * k, 1326 * k, 748 * k
    im = im.crop([round(v) for v in (cx - r, cy - r, cx + r, cy + r)]).rotate(-29, Image.BICUBIC).resize((1496, 1496), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 2.6)
    g[1085:] = g[1085:].clip(.3)                              # a printed number under the glass goes
    out = tl.clean(tl.poster(g, (.27, .42, .6), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)
    art = Image.fromarray(out)
    d = ImageDraw.Draw(art)
    L, R = lambda y: 522 + (y - 590) * .03, lambda y: 966 + (y - 590) * .026
    band = lambda y0, y1, c: d.polygon(arc((L(y0), y0), (R(y0), y0 + 2), 46) + arc((R(y1), y1 + 2), (L(y1), y1), 40), fill=c)
    band(590, 1022, p["m"])
    band(606, 1006, p["g"])
    band(606, 660, p["m"]); band(950, 1006, p["m"])
    x, y = 747, 766                                            # a cross, the sign for medicine
    c, t = .9996, .0279                                        # turned back, so that it stands upright at the end
    for w, h in ((34, 100), (100, 34)):
        d.polygon([(x + u * c + v * t, y - u * t + v * c) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))], fill=p["m"])
    m = Image.new("L", art.size, 0)
    half = [(-181, 318), (-182, 385), (-170, 415), (-138, 436), (-136, 462), (-166, 490), (-196, 524), (-212, 566), (-217, 612), (-217, 800),
            (-214, 1020), (-210, 1098), (-198, 1128), (-168, 1150), (-110, 1170), (-55, 1181), (0, 1185)]
    lean = lambda y: 734 + (y - 300) * .0285                   # the bottle leans a little in the photograph
    smooth = tl.drawing_tools().smooth
    top = [(-181, 318), (-178, 302), (-160, 286), (-120, 272), (-60, 262), (0, 258)]
    left = [tuple(q) for q in smooth(top[::-1])] + [tuple(q) for q in smooth(half[:4])] + [tuple(q) for q in smooth(half[4:])]
    shape = [(lean(y) + x, y) for x, y in left] + [(lean(y) - x, y) for x, y in reversed(left)]
    d.line(shape + shape[:2], fill=p["m"], width=9, joint="curve")
    ImageDraw.Draw(m).polygon(shape, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    box = (440, 230, 1060, 1210)
    art, m = art.rotate(-1.6, Image.BICUBIC, center=(748, 740)).crop(box), m.rotate(-1.6, Image.BICUBIC, center=(748, 740)).crop(box)
    k = height / 930
    size = (round(art.size[0] * k), round(art.size[1] * k))
    return Image.fromarray(tl.clean(np.array(art.resize(size, Image.NEAREST)), 13)), m.resize(size, Image.LANCZOS)

def notice(b, x, y, k=1.0):
    """A demand for payment, 20 x 15.2 cells at k = 1: a yellow sheet with a banknote on it."""
    w, h, f = 20, 15.2, 4
    P = lambda u, v: (x + u * k, y + v * k)
    B = lambda u, v, ww, hh, c="m": b.box(x + u * k, y + v * k, ww * k, hh * k, c)
    b.poly([P(0, 0), P(w - f, 0), P(w, f), P(w, h), P(0, h)], "y")
    b.poly([P(w - f, 0), P(w, f), P(w - f, f)], "m")
    B(2, 2.2, w * .42, 1.5); B(2, 5, w * .6, 1)
    B(2, h - 7.4, w - 4, 5.4)
    B(2.9, h - 6.5, w - 5.8, 3.6, "y"); b.dot(x + w / 2 * k, y + (h - 4.7) * k, 1.35 * k)
    B(4, h - 5.2, 1, 1); B(w - 5, h - 5.2, 1, 1)


# the bottle's height and centre in cells, then each notice's corner and size
LAYOUT = {"square": (51, (18.5, 32), [(37.5, 6.7 + i * 17.7) for i in range(3)], 1),
          "wide": (32, (10.5, 18), [(22.2 + i * 13.2, 13.1) for i in range(3)], .62)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    height, (cx, cy), at, k = LAYOUT[shape]
    art, m = vial(b.p, height * S)
    b.im.paste(art, (round(cx * S - art.size[0] / 2), round(cy * S - art.size[1] / 2)), m)
    for x, y in at:
        notice(b, x, y, k)
    return b.image()
