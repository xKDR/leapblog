"""Thumbnail for "Lessons from the COVID-19 vaccine procurement of 2021" (2021-11-15).

Shows: a glass syringe from a first aid book of 1909 with fourteen drawn vials, five full and nine
empty.

Yellow: the five vials, the five buyers of fourteen that got bids. The count is exact. The article:
"Tenders to procure COVID-19 vaccines were published by 14 para-statal agencies. Of these, five were
successful in attracting bids", and it names them: Karnataka, Odisha, MCGM, Maharashtra and Rajasthan.

The real picture: "Jeringa de Pravaz", plate from a first aid book by Cecilia Grierson, Buenos Aires,
1909, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Grierson_162a_Jeringa_de_Pravaz.jpg

Illustrative: a full vial means that a bid came, not that vaccine was bought: the article could not
see purchases. The syringe is much older than the story. Its needle is from the same plate, joined on
and made shorter. In the wide picture the syringe stands upright beside the vials.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/11/lessons-from-covid-19-vaccine"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Glass syringe. Plate from a first aid book by Cecilia Grierson, Buenos Aires, 1909, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old glass syringe with fourteen vaccine vials, five of them filled with yellow and nine empty."

WORK = tl.CACHE / "lessons-from-covid-19-vaccine"
BUYERS, BIDS = 14, 5


def vial(b, x, y, k, full):
    """A glass vaccine vial 14 wide and 27 high (times k): crimped cap, neck, stepped shoulder."""
    B = lambda a, c, w, h, col: b.box(x + a * k, y + c * k, w * k, h * k, col)
    B(3, 0, 8, 3.4, "m"); B(3, 3.9, 8, 1.4, "m")
    B(4.2, 5.3, 5.6, 1.9, "m")
    B(2, 7, 10, 2, "m"); B(1, 8, 12, 19, "m"); B(0, 9, 14, 17, "m")
    B(1.2, 10.2, 11.6, 14.6, "g")
    if full:
        B(1.2, 12.4, 11.6, 12.4, "y")


def syringe(length, upright):
    """The syringe of the 1909 plate with a needle put on, `length` drawing pixels long, lying on its side or upright.
    Returns its ink and the glass and metal inside its outline, 0 to 1. The needle is shortened by a third."""
    im = tl.commons("File:Grierson 162a Jeringa de Pravaz.jpg", WORK, 500).convert("L")
    barrel, needle = im.crop((36, 24, 186, 954)), im.crop((394, 436, 468, 842))
    tip, hub = needle.crop((0, 0, 74, 140)), needle.crop((0, 262, 74, 406))
    up = Image.new("L", (150, 284 + 930 - 26), 255)
    up.paste(tip, (36, 0)); up.paste(hub, (36, 140))
    up.paste(barrel, (0, 284 - 26), Image.eval(barrel, lambda v: 255 if v < 250 else 0))
    flat = up if upright else up.rotate(-90, expand=True)
    size = (round(flat.width * length / flat.height), length) if upright else (length, round(flat.height * length / flat.width))
    ink = np.asarray(flat.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.4)), np.float32) / 255
    solid = Image.fromarray(((np.asarray(flat) < 128) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    edge = Image.new("L", (flat.width + 2, flat.height + 2), 0)
    edge.paste(solid, (1, 1))
    ImageDraw.floodfill(edge, (0, 0), 90)
    body = Image.fromarray(((np.asarray(edge)[1:-1, 1:-1] != 90) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).resize(size, Image.LANCZOS)
    return np.clip((.62 - ink) / .2, 0, 1)[..., None], np.asarray(body, np.float32)[..., None] / 255


# the syringe: length, upright or not, its place in drawing pixels; the vials: size, left edge, width of the
# seven, top, height of a row
LAYOUT = {"square": (2700, False, (250, 480), .47, 5, 54, 23.6, 16.6),
          "wide": (1470, True, (190, 165), .45, 10.4, 50, 3.4, 17.1)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    length, upright, (x0, y0), k, left, across, top, row = LAYOUT[shape]
    ink, body = syringe(length, upright)
    arr = np.asarray(b.im).copy()
    part = arr[y0:y0 + ink.shape[0], x0:x0 + ink.shape[1]]
    part[:] = (part * (1 - body) + np.array(b.p["s"]) * body).astype(np.uint8)
    part[:] = (part * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
    b.ground(arr)
    step = (across - 14 * k) / 6
    for i in range(BUYERS):
        vial(b, left + (i % 7) * step, top + (i // 7) * row, k, i < BIDS)
    return b.image()
