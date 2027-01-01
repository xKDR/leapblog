"""But clouds got in my way: bias and bias correction of nighttime lights data in the presence of clouds
(11 October 2021).

Shows   The real lights at night of Bombay, Nashik and Pune, seen from space, with a drawn cloud over Bombay. The
        city still shows through the cloud, but dimly. The wide picture shows more country round them.
Yellow  The lights: full yellow in the open and pale under the cloud.
Finding "a downward bias in the radiance, that is associated with the presence of clouds ... e.g. -28% in July for
        Bombay".
Picture NASA Black Marble, 2016, through NASA GIBS. Public domain.
Illustrative  The cloud is drawn, and how much it dims the lights is not to measure. The lights are a composite of
        2016 and do not themselves show the monsoon.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/10/but-clouds-got-in-my-way-bias-and-bias"
PAPER = "black"
KIND = "real picture"
CREDIT = "Night lights: NASA Black Marble, 2016, public domain, changed."
ALT = "The lights of Bombay and the country round it at night, with a drawn cloud dimming those of the city."
WORK = tl.CACHE / "but-clouds-got-in-my-way-bias-and-bias"
S = tl.U * tl.SS


def cloud_mask(size, x, y, w):
    """A cloud with a flat foot, w cells wide, its foot's left end at x and its foot at y."""
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    k = w / 40
    for cx, cy, r in ((7, -7, 7), (15.5, -13.2, 9), (26.5, -11.5, 8), (33.5, -6.5, 6.5)):
        d.ellipse([(x + (cx - r) * k) * S, (y + (cy - r) * k) * S, (x + (cx + r) * k) * S, (y + (cy + r) * k) * S], fill=255)
    d.rectangle([(x + 7 * k) * S, (y - 9 * k) * S, (x + 33.5 * k) * S, y * S], fill=255)
    return np.asarray(m) > 127


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    W, H = b.im.size
    # the middle of the window and its width in km; the cloud's left end, foot and width in cells
    lon, lat, km, (x, y, w) = {"square": (73.2, 18.97, 270, (7.6, 38, 33.5)), "wide": (73.25, 18.96, 360, (13.6, 22, 27))}[shape]
    v = tl.nightlights(lon, lat, km, shape, work=WORK)
    g = tl.lum(v.im)
    nx, ny = W // 16, -(-H // 16)                               # lights as square pixels, 8 px each
    small = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((nx, ny), Image.BOX), np.float32) / 255
    big = lambda a: np.repeat(np.repeat(a, 16, 0), 16, 1)[:H, :W]
    lit, half = big(small > .62), big(small > .36)
    out = np.zeros((H, W, 3), np.uint8)
    out[:] = p["g"]
    out[half] = tl.mix(p["g"], p["y"], .4)
    out[lit] = p["y"]
    c = cloud_mask((W, H), x, y, w)
    out[cloud_mask((W, H), x - .9, y + .9, w + 1.8)] = p["g"]
    out[c] = p["m"]
    out[c & half] = tl.mix(p["m"], p["y"], .22)
    out[c & lit] = tl.mix(p["m"], p["y"], .5)
    b.ground(out)
    return b.image()
