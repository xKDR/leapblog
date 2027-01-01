"""History of disinvestment in India (21 March 2022).

Shows   An offshore platform of ONGC, a state oil company whose shares the government sold, and the money
        raised from all such sales in each of 29 financial years, from 1991-92 to 2019-20.
Yellow  The money raised each year. The tallest bar is 2017-18, at Rs.95,088 crore. A black square marks each
        of the three years in which nothing was raised: 1993-94, 2006-07 and 2008-09.
Finding The article introduces a working paper "documenting the history of disinvestment of Central Public
        Sector Enterprises (CPSEs) in India between March 1991 to December 2020", and lists among its facts
        "Targets for disinvestment and amounts raised".
Data    Banerjee, Sane, Sharma and Suresh, NIPFP Working Paper 373, 2022: Table 4 (1991-92 to 1998-99), Table 11
        (1999-2000 to 2003-04), Table 15 (2004-05 to 2013-14) and Table 20 (2014-15 to 2019-20), the columns
        "Amount realised". All 29 figures were checked against the paper on 2 January 2027. They are in rupees
        of the day, not adjusted for inflation. The paper also records the sale of ONGC shares.
Picture "ONGC Oil and Gas Processing Platform. Bombay High, South Field", photographed by Nandu Chitnis on 7 March
        2009, CC BY 2.0, Wikimedia Commons, File:ONGC Oil Platform.jpg. The names on two platforms are covered.
Illustrative  The smallest bars are drawn a little taller than they should be, so that they can be seen: all
        below about Rs.2,100 crore in the square and Rs.3,300 crore in the wide picture. The platform is one
        company among many.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/03/history-of-disinvestment-in-india"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("ONGC oil platform, Bombay High. Photograph by Nandu Chitnis, 2009, CC BY 2.0, via Wikimedia Commons, changed. "
          "Data: Banerjee, Sane, Sharma and Suresh, NIPFP Working Paper 373, 2022.")
ALT = ("An offshore oil platform of a state company, with yellow bars for the money the government raised each year "
       "by selling shares in its companies, low for two decades and far higher at the end.")

WORK = tl.CACHE / "history-of-disinvestment-in-india"
S = tl.U * tl.SS

# crore rupees, each financial year from 1991-92 to 2019-20
RAISED = (3038, 1913, 0, 4843, 362, 380, 902, 5371, 1585, 1871, 3268, 2348, 15547, 2765, 1570, 0, 4181, 0, 23553, 22763, 14035,
          23857, 21321, 24348, 24057, 35592, 95088, 78369, 47903)


def platform(b, width):
    """The photograph in the paper's tones, `width` cells wide, in the top left corner."""
    p = b.p
    im = tl.commons("File:ONGC Oil Platform.jpg", WORK, 1920).crop((0, 0, 1920, 1128))
    size = (round(width * S), round(width * S * 1128 / 1920))
    im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    lit = tl.soft(tl.lum(im), 3)
    g = tl.soft(.7 * a[..., 2] + .3 * tl.lum(im), 2.5)                    # through blue, so that the yellow steel is dark
    out = tl.poster(g, (.2, .34, .5, .74), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"]))
    k = width * S / 1920
    y = np.arange(size[1])[:, None] / k
    blue = tl.soft(np.clip((a[..., 2] - a[..., 0]) * 4, 0, 1), 3) > .3
    out[blue & (y < 915) & (lit > .55)] = p["g"]                            # the sky
    out[blue & (y >= 860) & (lit < .6) & (lit > .13)] = p["s"]              # the sea
    b.im.paste(Image.fromarray(tl.clean(out, 9)), (0, 0))
    for l, t, r, z in ((936, 566, 1052, 600), (556, 584, 672, 618)):        # the names on two platforms
        b.box(l * k / S, t * k / S, (r - l) * k / S, (z - t) * k / S, "s")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        platform(b, 64)
        base, top, left, step, w = 59, 15.5, 4.1, 1.94, 1.4
    else:                                   # the photograph runs across the frame, cut above and below, with the years under it
        full = tl.Board("square", PAPER)
        platform(full, 64)
        b.im.paste(full.im.crop((0, round(6.3 * S), round(64 * S), round(28.6 * S))), (0, 0))
        base, top, left, step, w = 33.4, 10.2, 4.1, 1.94, 1.4
    b.box(3, base, 58, .9)
    for i, v in enumerate(RAISED):
        x = left + i * step
        if v:
            h = max(.35, v / max(RAISED) * top)
            b.box(x, base - h, w, h, "y")
        else:
            b.box(x + .4, base - 1.2, .6, .6, "m")                        # a year in which nothing was raised
    return b.image()
