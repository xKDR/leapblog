"""Thumbnail for "Concerns with Delhi Metro" (14 December 2018).

Shows: a real station of the Delhi metro with nobody on its steps, and eight squares, five filled.

Yellow: five riders out of eight, and the sign of the metro. The article: Shanghai gets "5.49 million rides
per km of track against Delhi's 3.41"; 3.41 is 0.62 of 5.49, and five in eight is 0.625.

The real picture: Kalkaji Mandir station, Delhi Metro. Photograph by varunshiv, 2011, CC BY 2.0, Wikimedia
Commons, File:Kalkaji Mandir (Delhi Metro).jpg.

Changed and illustrative: the station's name is painted out and the sign with the train is ours. The empty
steps are as photographed, in 2011, and say nothing about how full the station is."""
import pathlib
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/12/concerns-with-delhi-metro"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Kalkaji Mandir station, Delhi Metro. Photograph by varunshiv, 2011, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "A Delhi metro station with empty steps, a yellow metro sign, and eight squares of which five are yellow."
WORK = tl.CACHE / "concerns-with-delhi-metro"

# the part of the photograph (900 wide): left, top, width; blur and speck filter; the sign (left, top, side); the riders' top
LAYOUT = {"square": (322, 2, 574, 5, 11, (3.8, 3.8, 13), 50), "wide": (0, 62, 900, 3.2, 7, (4, 2.6, 10), 28.2)}


def dash(b, x, y, w, h, k="m", t=.5, gap=1.25):
    """A dotted outline: small squares, evenly spaced, one on every corner."""
    for (x0, y0, x1, y1) in ((x, y, x + w - t, y), (x, y + h - t, x + w - t, y + h - t), (x, y, x, y + h - t), (x + w - t, y, x + w - t, y + h - t)):
        n = max(1, round(max(x1 - x0, y1 - y0) / gap))
        for i in range(n + 1):
            b.box(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, t, t, k)


def front(b, cx, y, k, k2, u=1.0):
    """The front of a metro train, 16 wide and 19 high."""
    B = lambda a, c, w, h, q: b.box(cx + a * u, y + c * u, w * u, h * u, q)
    B(-6, 0, 12, 1, k); B(-7, 1, 14, 1, k); B(-8, 2, 16, 14, k); B(-7, 16, 14, 1, k)
    B(-5, 2.2, 10, 1.5, k2)
    B(-6.2, 5, 5.7, 5.4, k2); B(.5, 5, 5.7, 5.4, k2)
    B(-6, 12.3, 2, 2, k2); B(4, 12.3, 2, 2, k2)
    for i in range(3):
        B(-6 - i * .9, 17 + i, 2, 1, k); B(4 + i * .9, 17 + i, 2, 1, k)
    B(-6, 18, 12, .9, k)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    left, top, side, blur, speck, (sx, sy, ss), foot = LAYOUT[shape]
    im = tl.commons("File:Kalkaji Mandir (Delhi Metro).jpg", WORK, 1920)
    k = im.size[0] / 900
    tall = side * b.h / b.w
    im = im.crop((round(left * k), round(top * k), round((left + side) * k), round((top + tall) * k))).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    out = tl.poster(tl.soft(g, blur), (.17, .33, .52), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"]))
    out[(a[..., 2] - a[..., 0] > .08) & (g > .42)] = p["g"]
    b.ground(tl.clean(out, speck))
    u = lambda x, y: ((x - left) / side * b.cols, (y - top) / side * b.cols)
    q = lambda *pts, c: b.poly([u(*t) for t in pts], c)
    q((359, 268), (426, 234), (426, 255), (359, 286), c="m")          # the name over the door
    if shape == "square":
        b.poly([(4.2, 31.4), (11.6, 27.6), (11.6, 29.2), (4.2, 33)], "m")
    else:
        q((42, 298), (156, 280), (158, 302), (43, 320), c="q")        # the name on the wing of the station
    # the sign of a metro station
    f = ss / 13
    b.box(9.6 if shape == "square" else sx + 5.8 * f, 15 if shape == "square" else sy + 11.2 * f, 1.4 * f, 6 * f, "m")
    b.box(sx, sy, ss, ss, "y")
    front(b, *((10.3, 5.2) if shape == "square" else (sx + 6.5 * f, sy + 1.4 * f)), "m", "y", .55 * f)
    # riders
    w, gap = 5, 1.9
    x0 = (64 - 8 * w - 7 * gap) / 2
    for i in range(8):
        x, y = x0 + i * (w + gap), foot
        b.box(x - .6, y - .6, w + 1.2, w + 1.2, "m")
        if i < 5:
            b.box(x, y, w, w, "y")
        else:
            dash(b, x, y, w, w, "g", .6, 1.1)
    return b.image()
