"""Thumbnail for "Measuring institutional capacity in property tax systems: A case study of ten cities in
India" (2021-04-08).

Shows: houses on the riverfront of Varanasi, one of the ten cities in the article, from a photograph of the
1860s, with a measuring rule laid along the river. The wide picture shows a little more of the riverfront.

Yellow: the rule. It has ten long divisions, one for each city. The article: "There is a deficit in
property tax collection across all the cities in the sample", so a city's capacity to collect has to be
measured and not assumed.

The real picture: "Benares, General View of Bathing Ghats (LACMA M.90.24.60)", photograph by Samuel Bourne,
late 1860s, Los Angeles County Museum of Art, public domain, Wikimedia Commons. Cropped to the houses,
the sky cleared, and recoloured.
https://commons.wikimedia.org/wiki/File:Benares,_General_View_of_Bathing_Ghats_LACMA_M.90.24.60.jpg

Illustrative: one city stands for the ten. The rule is drawn, says "measured" and carries no result. The
river is a flat band.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/measuring-institutional-capacity-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Varanasi from the river. Photograph by Samuel Bourne, late 1860s, Los Angeles County Museum of Art, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "Old houses crowded along the riverfront of Varanasi, with a large yellow measuring rule laid along the water below them."

WORK = tl.CACHE / "measuring-institutional-capacity-in"
S = tl.U * tl.SS


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:Benares, General View of Bathing Ghats LACMA M.90.24.60.jpg", WORK, None)
    shore = 972                                            # the waterline in the photograph
    # the window on the photograph, and where its waterline falls and the rule lies, in cells
    x0, wide, line, rule, deep = (205, 565, 38, 45, 12) if shape == "square" else (178, 590, 25, 27.2, 7.4)
    k = 3200 / wide
    top = round(shore - line * S / k)
    im = im.crop((x0, top, x0 + wide, shore)).resize((3200, line * S), Image.LANCZOS)
    g = tl.lum(im)
    near, far, size = (3, 9, 13) if shape == "square" else (2.4, 7, 9)
    art = tl.clean(tl.poster(tl.soft(g, near), (.285, .385, .49), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), size)
    sky = Image.fromarray((((tl.soft(g, far) > .565) & (tl.soft(g, far) < .76)) * 255).astype(np.uint8))
    sky = sky.filter(ImageFilter.MaxFilter(9))             # the sky is what the top edge can reach
    d = ImageDraw.Draw(sky); d.rectangle([0, 0, 3200, round((745 - top) * k)], fill=255)
    ImageDraw.floodfill(sky, (5, 5), 128)
    art[np.asarray(sky) == 128] = p["g"]
    b.im.paste(Image.fromarray(art), (0, 0))
    b.box(0, line, 64, b.rows - line, "q")
    b.box(0, line, 64, .8)
    b.box(0, rule, 64, deep)
    b.box(0, rule + 1, 64, deep - 2, "y")
    long, half, short = (6, 4, 2.6) if shape == "square" else (3.7, 2.6, 1.7)
    for i in range(41):                                    # ten divisions, each in four
        x = 2 + i * 1.5
        b.box(x - .3, rule + 1, .6, long if i % 4 == 0 else half if i % 2 == 0 else short)
    return b.image()
