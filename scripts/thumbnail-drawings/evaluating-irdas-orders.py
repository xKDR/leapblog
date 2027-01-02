"""Evaluating IRDA's orders (2 November 2016).

Shows   The same umbrella twice, with a price tag hanging from each. One tag carries ten coins. The other
        carries only an exclamation mark, the sign of a warning.
Yellow  The price tags: what each insurer had to pay for the same offence.
Finding "There is some evidence that IRDAI has issued different penalties for similar offences." Two life
        insurers settled claims in the same wrong way: one "was issued a warning, the latter had to pay a fine
        of Rs.100,000".

The real picture: "Parasol", French, 1860s, The Metropolitan Museum of Art,
photographed by the museum (DP272977), CC0, Wikimedia Commons. Cut out, set upright, recoloured and used twice.
https://commons.wikimedia.org/wiki/File:Parasol_MET_DP272977.jpg

Illustrative: the umbrella stands for insurance and is not in the article. The ten coins stand for the fine of
100,000 rupees, ten thousand to a coin.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/11/evaluating-irdas-orders"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A French parasol of the 1860s, The Metropolitan Museum of Art, photographed by the museum, CC0, via Wikimedia Commons, changed.")
ALT = ("The same old lace umbrella twice. The yellow price tag on one shows ten coins, and the tag on the other only "
       "an exclamation mark.")

WORK = tl.CACHE / "evaluating-irdas-orders"
S = tl.U * tl.SS
# where the parasol lies in the photograph, 1280 wide
CLOTH = [(262, 322), (300, 388), (350, 414), (480, 422), (500, 474), (560, 508), (640, 520), (700, 508), (790, 512), (820, 565), (850, 602), (900, 602), (975, 566),
         (1030, 597), (1072, 552), (1092, 515), (932, 312), (862, 240), (800, 190), (775, 166), (745, 156), (660, 168), (285, 280)]
STICK = [(636, 500), (656, 500), (654, 520), (531, 890), (520, 962), (480, 962), (486, 900)]
TIP = [(752, 100), (796, 100), (796, 168), (746, 168)]



def parasol(b, cx, top, w):
    """The parasol set upright, its cloth w cells wide, its tip at cx, top. Returns the lower end of its stick."""
    im = tl.commons("File:Parasol MET DP272977.jpg", WORK, 1280)
    g = tl.lum(im)
    edge = np.median(g[:, np.r_[0:230, 1100:1260]], axis=1)              # the grey ground behind it, row by row
    ground = np.convolve(np.pad(edge, 15, "edge"), np.ones(31) / 31, "valid")[:, None]
    zone = Image.new("L", im.size, 0)
    for part in (CLOTH, STICK, TIP):
        ImageDraw.Draw(zone).polygon(part, fill=255)
    keep = (tl.soft(np.abs(g - ground), 1) > .05) & (np.asarray(zone) > 0)
    keep = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(7))
    k = w * S / 815                                                      # the cloth is 815 wide in the photograph
    turn = lambda i, fill: i.rotate(18, Image.BICUBIC, center=(770, 106), fillcolor=fill)
    size = (round(im.width * k), round(im.height * k))
    c = np.clip(g + .8 * (g - tl.soft(g, 25)), 0, 1)
    c = turn(Image.fromarray((c * 255).astype(np.uint8)), 0).resize(size, Image.LANCZOS)
    keep = turn(keep, 0).resize(size, Image.LANCZOS).point(lambda v: 255 if v > 127 else 0)
    p = b.p
    tones = tl.poster(tl.soft(np.asarray(c, np.float32) / 255, 2), (.34, .52, .66), [p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"]])
    x, y = cx * S - 770 * k, top * S - 106 * k
    # a dark line round it, so that the pale stick stands out
    rim = keep.filter(ImageFilter.MaxFilter(9))
    b.im.paste(Image.new("RGB", size, p["m"]), (round(x), round(y)), rim)
    b.im.paste(Image.fromarray(tones), (round(x), round(y)), keep)
    t = np.radians(18)
    dx, dy = (500 - 770) * np.cos(t) + (955 - 106) * np.sin(t), -(500 - 770) * np.sin(t) + (955 - 106) * np.cos(t)
    return cx + dx * k / S, top + dy * k / S


def tag(b, x, y, w, h, tie):
    """A price tag hanging from the point `tie`; x is its middle and y its top."""
    b.line([tie, (x, y + w * .17)], w * .035)
    c = w * .26
    b.poly([(x - w / 2 + c, y), (x + w / 2 - c, y), (x + w / 2, y + c), (x + w / 2, y + h), (x - w / 2, y + h), (x - w / 2, y + c)], "y")
    b.dot(x, y + w * .17, w * .075, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    w, top, xs, sizes, drop = (25.4, 5.4, (18, 46), ((12, 22), (7, 10)), 2) if shape == "square" else (17.6, 2.2, (19, 45), ((6.6, 11.6), (4.2, 6)), 1.1)
    for i, (cx, (tw, h)) in enumerate(zip(xs, sizes)):
        x, end = parasol(b, cx, top, w)
        ty = end + drop
        tag(b, x, ty, tw, h, (x, end - .3))
        y0, room = ty + tw * .34, h - tw * .34 - tw * .1
        if i == 0:                                                       # ten coins: 100,000 rupees
            step = room / 5
            for j in range(10):
                u, v, r = x + (-.5 + j % 2) * tw * .4, y0 + (j // 2 + .5) * step, step * .46
                b.dot(u, v, r); b.dot(u, v, r * .74, "y"); b.dot(u, v, r * .42)
        else:                                                            # a warning
            b.poly([(x - tw * .11, y0), (x + tw * .11, y0), (x + tw * .07, y0 + room * .6), (x - tw * .07, y0 + room * .6)])
            b.dot(x, y0 + room * .84, tw * .11)
    return b.image()
