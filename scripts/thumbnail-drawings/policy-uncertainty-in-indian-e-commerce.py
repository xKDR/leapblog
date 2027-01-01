"""Thumbnail for "Policy uncertainty in Indian e-commerce" (2019-08-27).

Shows: a real arrow weathervane standing on a delivery parcel. A ring of dots round its pole shows that
it turns.

Yellow: the arrow, the policy that points a new way each time the wind changes. The article: "When firms
are unclear about the future economic environment, they hold back on investing till uncertainty
declines."

The real picture: an arrow weathervane, maker unknown, 19th century, Smithsonian American Art Museum,
CC0, Wikimedia Commons. Its black ground and stand are cut away and it is turned level.
https://commons.wikimedia.org/wiki/File:Arrow_Weathervane_SAAM-1986.65.359_1.jpg

Illustrative: the vane is old and not from India. It stands for change in general and does not show which
rules changed. The pole, the parcel and the ring are drawn."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/08/policy-uncertainty-in-indian-e-commerce"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Arrow weathervane, maker unknown, 19th century. Smithsonian American Art Museum, CC0, via Wikimedia Commons, changed."
ALT = "A yellow arrow weathervane on a delivery parcel, with a ring of dots round its pole."

WORK = tl.CACHE / "policy-uncertainty-in-indian-e-commerce"

def vane(p, wide):
    """The arrow `wide` cells long, in yellow and black, cut out of its black ground and turned level."""
    im = tl.commons("File:Arrow Weathervane SAAM-1986.65.359 1.jpg", WORK, 1280)
    w, h = im.size
    im = im.crop((0, round(h * .1), w, round(h * .7)))
    k = wide * 50 / (w * .905)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).rotate(-5.2, Image.BICUBIC, expand=True)
    g = tl.soft(tl.lum(im), 5)
    m = Image.fromarray(((g > .05) * 255).astype(np.uint8))
    for step in (ImageFilter.MaxFilter, ImageFilter.MinFilter):        # close small gaps in the shadows
        for _ in range(3):
            m = m.filter(step(9))
    m = m.filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.MaxFilter(13))
    x0, y0, x1, y1 = m.getbbox()
    d = ImageDraw.Draw(m)                                 # the museum's stand below the shaft, and the pin above it
    W = x1 - x0
    d.rectangle([x0 + W * .48, SHAFT[1] * 50 + y0, x0 + W * .70, m.height], fill=0)
    d.rectangle([x0 + W * .53, 0, x0 + W * .62, SHAFT[0] * 50 + y0], fill=0)
    edge = Image.new("L", (m.width + 2, m.height + 2), 0)
    edge.paste(m.point(lambda v: 255 if v > 127 else 0), (1, 1))
    ImageDraw.floodfill(edge, (0, 0), 90)                 # holes inside the arrow are shadow, not paper
    m = Image.fromarray(((np.asarray(edge)[1:-1, 1:-1] != 90) * 255).astype(np.uint8))
    art = tl.clean(tl.poster(g, (.15,), (p["m"], p["y"])), 13)
    top = round(SHAFT[0] * 50 + y0)                       # the shaft's edge, redrawn where the pin was
    art[top:top + 11, round(x0 + W * .53):round(x0 + W * .62)] = p["m"]
    keep = m.copy()                                       # the arrow only: no loose specks beside it
    ImageDraw.floodfill(keep, (round(x0 + W * .2), round(y0 + 2.5 * 50)), 120)
    m = keep.point(lambda v: 255 if v == 120 else 0)
    box = m.getbbox()
    return Image.fromarray(art).crop(box), m.crop(box)

SHAFT = (4.28, 6.9)                                       # top and bottom of the shaft at the pivot, in cells

# arrow: length, left, top; pole: x and length; parcel: top, width, height, tape, label (x, y, w, h);
# ring: height, half-width, half-depth, dots; floor
LAYOUT = {"square": (51, 5.5, 7.5, 34.4, 32, 36.5, 34, 20, (6, 7), (4, 12, 9, 4.2), 27.5, 17, 3.8, 34, 56.5),
          "wide": (42, 11, 2.5, 34.8, 22, 21.5, 34, 11.5, (6, 4.5), (4, 5.2, 9, 4.2), 17.3, 17, 2.6, 34, 33)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    long, left, top, pole, shaft, y, w, h, tape, label, ry, rx, rz, dots, floor = LAYOUT[shape]
    art, m = vane(b.p, 51)
    if long != 51:
        size = (round(art.width * long / 51), round(art.height * long / 51))
        art, m = art.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)
    b.box(pole - .8, top + 2.6 * long / 51, 1.6, shaft, "m")
    b.im.paste(art, (round(left * 50), round(top * 50)), m)
    # the parcel it stands on
    x = pole - w / 2
    b.box(x, y, w, h, "m")
    b.box(x + 1.2, y + 1.2, w - 2.4, h - 2.4, "s")
    b.box(pole - tape[0] / 2, y + 1.2, tape[0], tape[1], "q")
    lx, ly, lw, lh = label
    b.box(x + lx, y + ly, lw, lh, "g")
    for i in range(2):
        b.box(x + lx + 1, y + ly + 1 + i * 1.5, lw - 2 - 2.5 * i, .7, "m")
    # its turning: a ring of dots seen from the side, passing behind the pole
    pts = [(pole + rx * math.cos(t), ry + rz * math.sin(t)) for t in [i * math.pi / 1000 for i in range(2001)]]
    far = [0]
    for p, q in zip(pts, pts[1:]):
        far.append(far[-1] + math.dist(p, q))
    for i in range(dots):                                 # equal steps along the ring
        px, py = pts[int(np.searchsorted(far, far[-1] * (i + .5) / dots))]
        b.box(px - .45, py - .45, .9, .9, "m")
    b.box(4, floor, 56, 1.2, "m")
    return b.image()
