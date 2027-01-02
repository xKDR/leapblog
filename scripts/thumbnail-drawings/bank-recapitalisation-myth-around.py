"""Bank recapitalisation: the myth around growth capital (November 2017).

Shows   A bucket with a hole in its side. Money is poured in and runs out again, so the level never comes near
        the dotted line at the brim.
Yellow  The money put into the public sector banks.
Finding The government's plan of Rs. 2.11 trillion is too small even to make good what the banks' bad loans will
        cost them, so nothing is left to lend: it "is not sufficient to cover even the additional capital of
        Rs. 2.82 trillion required", and to lend again the banks need "Rs. 4.5 trillion of capital".
Numbers The level stands at 47 per cent of the height of the bucket: 2.11 out of the 4.5 trillion rupees needed.
The real picture: Pail (PSF), an ink drawing made for the textbook publisher Pearson Scott Foresman and given to
the public domain, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Pail_(PSF).png
Illustrative: the hole, the stream and the sign of a banknote on the bucket are drawn.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/11/bank-recapitalisation-myth-around"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A pail, ink drawing by Pearson Scott Foresman, date not given, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old metal bucket marked with a banknote. Yellow liquid pours in from above and runs out of a hole in "
       "its side, so that the bucket is less than half full.")

WORK = tl.CACHE / "bank-recapitalisation-myth-around"
S = tl.U * tl.SS
SHARE = 2.11 / 4.5
# on the picture, 500 wide: the wall of the bucket, its mouth (centre and radii), and its height
WALL = [(24, 140), (75, 463), (110, 486), (165, 505), (240, 512), (310, 506), (385, 480), (430, 180), (330, 182), (230, 180), (120, 165)]
MOUTH = (232, 143, 205, 36)
TOP, FOOT = 180, 498


def pail(w):
    """The ink of the picture, w cells wide, smoothed, for the picture is small."""
    f = WORK / "sources" / "commons-pail-psf.png"
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Pail (PSF).png", WORK, 500)
    k = w * S / im.size[0]
    g = im.convert("L").resize((round(w * S), round(im.size[1] * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .9))
    return g.point(lambda v: 255 if v < 128 else 0).filter(ImageFilter.GaussianBlur(1)), k / S


# pail  left, top and width; fall: left and right of the stream, where it starts; pool: middle and half width; floor: left, right
LAYOUT = {"square": dict(pail=(16, 12, 42), fall=(26.5, 31), pool=(11, 7), floor=(3, 61)),
          "wide": dict(pail=(23, 1.2, 29.5), fall=(30.6, 33.8), pool=(17, 7), floor=(4, 60))}


def draw(shape):
    b, l = tl.Board(shape, PAPER), LAYOUT[shape]
    x0, y0, w = l["pail"]
    ink, k = pail(w)
    at = lambda u, v: (x0 + u * k, y0 + v * k)
    foot = at(0, 509)[1]
    wall = [at(*q) for q in WALL]
    b.poly(wall, "g")
    cx, cy, rx, ry = MOUTH
    b.poly([at(cx + rx * np.cos(t), cy + ry * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 120)], "s")
    left, right = l["fall"]                                                  # the stream, into the mouth
    b.box(left, 0, right - left, at(0, cy + 22)[1], "y")
    level = FOOT - SHARE * (FOOT - TOP)
    full = Image.new("L", b.im.size, 0)                                      # the money in the bucket, seen through the wall
    ImageDraw.Draw(full).polygon([(x * S, y * S) for x, y in wall], fill=255)
    a = np.asarray(full).copy()
    a[:round(at(0, level)[1] * S)] = 0
    b.im.paste(b.p["y"], (0, 0, *b.im.size), Image.fromarray(a))
    px, half = l["pool"]                                                     # out of the hole and down to the floor
    hx, hy = at(66, level + 14)
    t = np.linspace(0, 1, 80)
    jet = lambda up: [(hx + 1 + (px - hx) * v, hy + up + (foot - hy - up) * v ** 2.1) for v in t]
    th = 1.5 * w / 42
    outer = [(x - th * v, y) for (x, y), v in zip(jet(-th), t)]
    inner = [(x + th * v, y) for (x, y), v in zip(jet(th), t)]
    b.poly(outer + inner[::-1], "y")
    b.box(px - half, foot - .9, 2 * half, 1, "y")
    b.box(l["floor"][0], foot, l["floor"][1] - l["floor"][0], .8)
    p = (round(x0 * S), round(y0 * S))
    b.im.paste(b.p["m"], (*p, p[0] + ink.size[0], p[1] + ink.size[1]), ink)
    b.dot(hx + th * .7, hy, th * 1.4)
    b.poly([(hx + th * .9, hy - th)] + outer[1:] + inner[1:][::-1] + [(hx + th * .9, hy + th)], "y")
    b.box(px - half, foot - .9, 2 * half, .9, "y")
    for u, v in ((-1.7, 2.6), (-4.4, 3.1), (-3.2, 1.3), (3.2, 1.4)):          # drops
        b.box(px + u * th - .35, foot - .9 - v * th * .8, .7, .7, "y")
    for i in range(12):                                                      # the level that would be needed
        x, y = at(52 + i * 19, 197 - 7 * (1 - i / 11) ** 2)
        b.box(x, y, .55, .55)
    (x, y), (x1, y1) = at(88, 226), at(240, 298)                             # the sign of a banknote
    b.box(x, y, x1 - x, y1 - y); b.box(x + .7, y + .7, x1 - x - 1.4, y1 - y - 1.4, "g")
    b.dot((x + x1) / 2, (y + y1) / 2, (y1 - y) * .25)
    for x2 in (x + 1.9, x1 - 2.9):
        b.box(x2, (y + y1) / 2 - .5, 1, 1)
    return b.image()
