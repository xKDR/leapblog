"""Thumbnail for "Keshav Desiraju" (2021-12-05), a tribute.

Shows: a southern veena from a book of 1891, with its sound drawn as rings of dots that grow smaller
and fade as they rise.

Yellow: the sound, what he listened to and what stays after the music ends. The article: "Finally,
Keshav was a terrific listener ... His ability to listen was the foundation of the rest of the above",
and "He explored the beauty of literature, music, and museums."

The real picture: plate from C. R. Day, The Music and Musical Instruments of Southern India and the
Deccan, 1891, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:The_Music_and_Musical_Instruments_of_Southern_India_and_the_Deccan_(page_139_crop).jpg

Illustrative: the article names music, but not the veena. The link is that he wrote
a life of the singer M. S. Subbulakshmi (Of Gifted Voice, HarperCollins, 2021), which the article does
not mention; the book was checked in published reviews.
The end of the neck is a small carved head, as on any southern veena. The number of dots means nothing.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/12/keshav-desiraju"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A southern veena. Plate from C. R. Day, The Music and Musical Instruments of Southern India and the Deccan, 1891, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "A southern Indian veena lying on its side, with three rings of dots rising from it like sound."

WORK = tl.CACHE / "keshav-desiraju"
PLATE = "File:The Music and Musical Instruments of Southern India and the Deccan (page 139 crop).jpg"


def veena(p, width):
    """The southern veena of the 1891 plate in flat tones, `width` drawing pixels wide, and the mask that cuts it out."""
    im = tl.commons(PLATE, WORK, 1280).crop((70, 412, 1215, 785))
    a = np.asarray(im, np.float32)
    ground = np.median(a[-20:, 400:800].reshape(-1, 3), 0)
    far = np.abs(a - ground).sum(-1)
    solid = Image.fromarray(((far > 70) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    edge = Image.new("L", (im.width + 2, im.height + 2), 0)
    edge.paste(solid, (1, 1))
    ImageDraw.floodfill(edge, (0, 0), 90)                    # what the paper cannot reach is the instrument
    m = Image.fromarray(((np.asarray(edge)[1:-1, 1:-1] != 90) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))
    size = (width, round(im.height * width / im.width))
    m = m.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 127 else 0)
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 2.5)
    out = tl.clean(tl.poster(g, (.30, .44, .66), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 7)
    return Image.fromarray(out), m


# the middle of the rings; each ring: radius, size of a dot, colour, how many dots, the angle at which it starts;
# the veena: its width and place in drawing pixels. The wide rings are flatter, with the same number of dots.
LAYOUT = {"square": ((32, 37.5), [(12.5, 1.9, "y", 11, .08), (19, 1.5, "y", 16, .08), (25.5, 1, "s", 21, .08)], (2760, 220, 1760)),
          "wide": ((32, 40), [(26, 1.5, "y", 11, .35), (31.2, 1.25, "y", 16, .296), (36.4, .9, "s", 21, .267)], (2500, 350, 895))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    (cx, cy), rings, (width, x0, y0) = LAYOUT[shape]
    for r, t, k, n, start in rings:
        lo = start * math.pi
        for i in range(n):
            u = lo + (math.pi - 2 * lo) * i / (n - 1)
            x, y = cx - r * math.cos(u), cy - r * math.sin(u)
            b.box(x - t / 2, y - t / 2, t, t, k)
    art, m = veena(b.p, width)
    b.im.paste(art, (x0, y0), m)
    return b.image()
