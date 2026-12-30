"""Solar and batteries have beaten coal pricing in coal's game.

Shows: the solar parks at Bhadla, Rajasthan, from a satellite, every field of panels black on the
desert, joined by a dotted link to a row of batteries under a drawn sun.
Yellow: the batteries, their link to the park, and the sun. Batteries are what made solar power firm.
Finding: in a tender for power that mimics a coal plant, solar with batteries came in 10 per cent
cheaper than new coal ("solar with batteries came in 10 per cent cheaper than new coal", the
editors' abstract; "solar power and batteries achieved a lower price than new coal", first line).
Picture from: Sentinel-2, scene S2A_42RYR_20261227_0_L2A, 27 December 2026. Copernicus Sentinel data,
free to use and change, with the credit below.
Checked: OpenStreetMap places Bhadla Solar Park at 27.538 N, 71.917 E, inside both pictures.
Illustrative: five batteries is not a count, and the link is not a real line. Bhadla is a well-known
example of a solar park; the article does not name it, and it is not the site of the tender.
Not verified: which of the fields belong to the Bhadla park itself and which to its neighbours.
Panels are picked out by colour, so a few dark patches of scrub and the canal are black too.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/10/solar-and-batteries-have-beaten-coal"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Bhadla solar park, Rajasthan, India. Contains modified Copernicus Sentinel data 2026."
ALT = ("The Bhadla solar park in Rajasthan seen from a satellite, its panels black on the desert, "
       "joined by a dotted yellow line to a row of five yellow batteries under a yellow sun.")
WORK = tl.CACHE / "solar-and-batteries-have-beaten-coal"

# how far the fetched picture reaches each way (km), and the window of it that is used (10 m a pixel):
# 12.8 km square, or 20 km wide
HALF = {"square": 9, "wide": 10}
WINDOW = {"square": (370, 240, 1650, 1520), "wide": (0, 480, 2000, 1605)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.satellite(71.94, 27.50, HALF[shape], WORK, "2025-12-30", "2026-12-30")
    im = im.resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS, box=WINDOW[shape])
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    blue = a[..., 2] - (a[..., 0] + a[..., 1]) / 2
    panel = tl.soft((((blue > -0.12) & (g < 0.62)) | (g < 0.40)).astype(np.float32), 3) > 0.5
    base = tl.poster(tl.soft(g, 2.5), [0.60, 0.69], [p["s"], p["q"], p["g"]])
    base[panel] = p["m"]
    b.ground(tl.clean(base, 9))

    # the sun; the row of batteries (x0, y0); the link's corner and its end inside the park
    if shape == "square":
        sx, sy, x0, y0, bend, end = 53, 10, 5, 50, 33, 44
    else:
        sx, sy, x0, y0, bend, end = 56, 7.5, 3, 26.5, 36.5, 21.9
    b.dot(sx, sy, 4.3, "g"); b.dot(sx, sy, 3.6, "y")
    b.ring(sx, sy, 5.6, 22, 0.28, "y")
    b.box(x0 - 1, y0 - 1, 21, 8, "g")
    for i in range(5):
        x = x0 + i * 4
        b.box(x, y0, 3, 5, "y"); b.box(x + 1, y0 - 0.5, 1, 0.5, "y")
        b.box(x + 0.5, y0 + 1, 2, 0.5, "m"); b.box(x + 0.5, y0 + 2.25, 2, 0.5, "m")
    b.box(x0, y0 + 5.5, 19, 0.5, "m")
    y = y0 + 2.5
    b.path([(x0 + 19.5, y), (bend, y), (bend, end)], "y", 0.6, 1.4)
    return b.image()
