"""Describing Delhi's air quality crisis (13 October 2016).

Shows   The Qutb Minar in Delhi, in a photograph of about 1890, under a sky filling with dust. There are 140
        specks, one for each microgram of fine dust (PM2.5) in a cubic metre of Delhi's air at night.
Yellow  The specks of dust.
Finding The air is worst at night, not by day: "The average PM 2.5 concentration from 6 p.m. to 9 a.m. is 140
        µg/m3, whereas the average PM 2.5 concentration from 9 a.m. to 6p.m. is 108 µg/m3."

The real picture: "Delhi. Kutub Minar", a photochrom print published by the Photoglob Co. of Zurich in about
1890, Library of Congress, LCCN 2017657609, public domain, Wikimedia Commons. Cropped above the people at the
foot of the arch, and recoloured.
https://commons.wikimedia.org/wiki/File:Delhi._Kutub_Minar_LCCN2017657609.jpg

Illustrative: the places and sizes of the specks are random. The five places where the dust was measured do not
include the Qutb Minar, which stands for the city.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/10/describing-delhis-air-quality-crisis"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The Qutb Minar, Delhi. Photochrom print published by the Photoglob Co., about 1890, Library of Congress, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An old photograph of the Qutb Minar and a ruined arch in Delhi, with the sky around them full of yellow specks of dust."

WORK = tl.CACHE / "describing-delhis-air-quality-crisis"
SPECKS = 140
# left, top, right, bottom on the copy 1920 wide
PART = {"square": (31, 46, 1889, 1904), "wide": (31, 130, 1889, 1175)}


def found(b, part):
    """The photograph in flat tones with its sky taken out, and where the sky is."""
    im = tl.commons("File:Delhi. Kutub Minar LCCN2017657609.jpg", WORK, 1920).crop(part)
    w, h = b.w, b.h
    im = im.resize((w, h), Image.LANCZOS)
    g = tl.lum(im)
    s = tl.soft(g, 1.6)
    rough = tl.soft(np.abs(g - tl.soft(g, 14)) * 6, 8)                   # the sky is the smooth part that reaches the top
    low = (w // 4, h // 4)
    sky = Image.fromarray((((rough < .16) & (s > .6)) * 255).astype(np.uint8)).resize(low).filter(ImageFilter.MinFilter(3)).point(lambda v: 255 if v > 127 else 0)
    k = w / (part[2] - part[0]) / 4
    for x, y in ((45, 60), (640, 1400 if h == w else 1150)):             # a point in the open sky, and one in the arch
        ImageDraw.floodfill(sky, (round((x - part[0] + 31) * k), max(2, round((y - part[1]) * k))), 90)
    sky = sky.point(lambda v: 255 if v == 90 else 0)
    wide_sky = np.asarray(sky.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.ModeFilter(5)).resize((w, h), Image.BICUBIC)) > 127
    near = np.asarray(sky.filter(ImageFilter.MaxFilter(5)).resize((w, h), Image.BICUBIC)) > 127
    through = Image.new("L", (w, h), 0)                                  # the sky low down in the arch, between the trees
    ImageDraw.Draw(through).polygon([((x - part[0]) * 4 * k, (y - part[1]) * 4 * k) for x, y in ((374, 1480), (893, 1480), (893, 1890), (482, 1890), (470, 1640), (374, 1640))], fill=255)
    open_ = near | (wide_sky & (s > .6)) | ((np.asarray(through) > 0) & (s > .55))
    open_ = np.asarray(Image.fromarray((open_ * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(9))) > 127
    c = np.clip(s + .9 * (s - tl.soft(g, 30)), 0, 1)                     # bring out the joints of the stone
    p = b.p
    a = tl.clean(tl.poster(c, (.33, .46, .6), [p["m"], tl.mix(p["m"], p["s"], .5), p["q"], p["g"]]), 5)
    a[open_] = p["s"]                                                    # a dull evening sky
    return a, open_


def draw(shape):
    b = tl.Board(shape, PAPER)
    a, sky = found(b, PART[shape])
    b.im = Image.fromarray(a).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    b.d = ImageDraw.Draw(b.im)
    rng, specks = np.random.default_rng(140), []
    sizes = np.sort(rng.choice([.26, .36, .5, .68, .9], SPECKS, p=[.26, .27, .23, .15, .09]))[::-1] * (1 if shape == "square" else .84)
    for r in sizes:                                                      # the largest first, each clear of the others
        for _ in range(20000):
            x, y = rng.uniform(1.4, b.cols - 1.4), 1.4 + (b.rows - 2.8) * rng.random() ** .72
            u, v, m = int(x * tl.U), int(y * tl.U), int((r + .25) * tl.U)
            if not sky[max(0, v - m):v + m + 1, max(0, u - m):u + m + 1].all():
                continue
            if all((x - p) ** 2 + (y - q) ** 2 > (r + t + .45) ** 2 for p, q, t in specks):
                specks.append((x, y, r))
                break
        else:
            raise SystemExit("no room left for a speck")
    for x, y, r in specks:
        b.dot(x, y, r, "y")
    return b.image()
