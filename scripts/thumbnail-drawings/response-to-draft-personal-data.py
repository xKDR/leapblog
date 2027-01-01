"""Thumbnail for "Response to the draft Personal Data Protection Bill, 2018" (2018-10-20).

Shows: real street cameras on a pole, one of them shining on a phone that holds a person's record.

Yellow: the camera's beam and the phone's screen: personal data that is still watched. The article asks the
bill to "Provide checks on the State's use of personal data and build stronger provisions pertaining to
state surveillance".

The real picture: "CCTV cameras in Mumbai", photograph by Punit Rajpal, 2018, CC0, Wikimedia Commons.
Commons describes them as cameras in Matunga (W), part of the city's surveillance network. The sky is cut away.
https://commons.wikimedia.org/wiki/File:CCTV_cameras_in_Mumbai.jpg

Illustrative: the article is about the bill and access to data, not street cameras. The cameras stand for
surveillance. The beam and the phone are drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/10/response-to-draft-personal-data"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Street cameras in Mumbai. Photograph by Punit Rajpal, 2018, CC0, via Wikimedia Commons, changed."
ALT = "Street cameras on a pole, one of them casting a yellow beam onto a phone that shows a person's record."
WORK = tl.CACHE / "response-to-draft-personal-data"

# cells for the photograph's whole height, where its left and top edges fall, the phone's corner
LAYOUT = {"square": (61.5, 27, 2.5, 6, 34), "wide": (49, 32, 1.2, 9, 5)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S, p = tl.U * tl.SS, b.p
    high, x0, y0, x, y = LAYOUT[shape]
    k = 5184 / 1400
    im = tl.commons("File:CCTV cameras in Mumbai.jpg", WORK, None).crop(tuple(round(v * k) for v in (420, 70, 780, 700)))
    im = im.crop((60, 70, 1200, 2333))
    c = high / 2263                                             # cells to one pixel of the photograph
    im = im.resize((round(1140 * c * S), round(2263 * c * S)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4)
    m = Image.fromarray(((g > .2) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
    sky = m.copy()
    for spot in ((3, 3), (sky.width - 3, sky.height - 3), (3, sky.height - 3)):
        ImageDraw.floodfill(sky, spot, 90)
    solid = sky.point(lambda v: 0 if v == 90 else 255).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7))
    edge = solid.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 127 else 0)
    white = tuple(tl.mix(p["g"], (255, 255, 255), 0))
    out = tl.clean(tl.poster(g, (.3, .5, .66), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], white)), 11)
    out[np.asarray(solid) < 128] = p["m"]
    at = lambda u, v: (x0 + (u - 60) * c, y0 + (v - 70) * c)
    lx, ly = at(505, 1405)                                      # the lens
    b.poly([(lx, ly + .2), (lx, ly + 1.4), (x + 14, y + 23.4), (x + 14, y + 11)], "y")        # the beam
    b.im.paste(Image.fromarray(out), (round(x0 * S), round(y0 * S)), edge)
    b.d = ImageDraw.Draw(b.im)
    b.box(x, y, 15, 26, "m"); b.box(x + 1.4, y + 2.7, 12.2, 19, "y"); b.box(x + 6.2, y + 23, 2.6, 1.7, "g")
    b.dot(x + 7.5, y + 7, 2.2, "m"); b.box(x + 4.2, y + 10.2, 6.6, 2.8, "m")   # the record of a person
    b.box(x + 3.4, y + 15, 8.2, 1.3, "m"); b.box(x + 3.4, y + 17.8, 5.4, 1.3, "m")
    return b.image()
