"""Thumbnail for "The economics of releasing the V-band and E-band spectrum in India" (2018-05-29).

Shows   A real official chart of the radio spectrum, from 50 to 92 GHz, the article's bands lifted out of it, and a
        radio mast. The wide picture shows a longer stretch of the same chart.
Yellow  The V-band (57 to 64 GHz) and the two parts of the E-band (71 to 76 and 81 to 86 GHz), in their places.
Finding "it would make sense to liberalise the spectrum without any cumbersome procedures or high fees"
Picture United States Frequency Allocations: The Radio Spectrum, NTIA, January 2016. Public domain, Wikimedia
        Commons.
Changed Flat tones; the three bands are lifted out and coloured. The mast is ours.
Illustrative / not verified  The chart is the American one, not an Indian one. The band edges in pixels were read off
        the chart by eye.
"""
import pathlib
import sys
import math

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/05/the-economics-of-releasing-v-band-and-e"
PAPER = "sage"
KIND = "real picture"
CREDIT = "United States Frequency Allocations: The Radio Spectrum, National Telecommunications and Information Administration, January 2016, public domain, via Wikimedia Commons, changed."
ALT = "A radio mast beside an official chart of the radio spectrum, with three bands lifted out of it in yellow."
WORK = tl.CACHE / "the-economics-of-releasing-v-band-and-e"


CHART = "File:January 2016 Spectrum Wall Chart.jpg"
Y0, Y1 = 6522, 7297                                  # the chart's row, on the full-size chart 12600 pixels wide
BANDS = ((5876, 6283), (6593, 6867), (7147, 7439))   # 57 to 64, 71 to 76 and 81 to 86 GHz
# the stretch of the row shown (5405 to 7669 is 50.4 to 92 GHz); the gap, the strip cut from the lifted bands, and the
# head of the mast below their top, in drawing pixels and cells; the mast's size
LAYOUT = {"square": ((5405, 7669), 150, 70, 5, 1), "wide": ((5000, 8314), 110, 48, 3.6, .78)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, S = b.p, tl.U * tl.SS
    (X0, X1), gap, cut, drop, m = LAYOUT[shape]
    W, H = b.im.size
    im = tl.commons(CHART, WORK, None).crop((X0, Y0, X1, Y1))
    k = W / im.width
    g = tl.lum(im.resize((W, round(im.height * k)), Image.LANCZOS))
    h = g.shape[0]
    quiet = tl.poster(g, (.17, .5, .72), (p["m"], p["s"], p["q"], p["g"]))
    lit = tl.poster(g, (.22,), (p["m"], p["y"]))
    top = (H - 2 * h - gap - (0 if shape == "square" else cut)) // 2
    low = top + h + gap
    b.im.paste(Image.fromarray(quiet), (0, low))
    if shape == "wide":                              # stubs of the next row below the chart's foot line are painted out
        foot_row = np.nonzero((quiet == p["m"]).all(-1).mean(1) > .9)[0].max()
        b.d.rectangle([0, low + foot_row + 1, W, H], fill=p["g"])
    for x0, x1 in BANDS:
        a, z = round((x0 - X0) * k), round((x1 - X0) * k)
        b.d.rectangle([a, low, z, low + h - cut], fill=p["g"])
        b.im.paste(Image.fromarray(lit[:h - cut, a:z]), (a, top + cut))
        ca, cz, ct, cb = a / S, z / S, low / S, (low + h - cut) / S
        n = round((cb - ct) / 2)
        for j in range(n):
            y = ct + .6 + j * (cb - ct - 2) / (n - 1)
            b.box(ca + .6, y, .8, .8, "m"); b.box(cz - 1.4, y, .8, .8, "m")
    # a radio mast standing on the chart
    cx, foot, head = (BANDS[0][0] - X0) * k / S / 2, low / S, top / S + drop
    for s in (-1, 1):
        b.line([(cx + s * 2.7 * m, foot), (cx + s * .5 * m, head)], .8 * m, "m")
    for f0, f1 in ((.02, .3), (.3, .54), (.54, .76)):
        half = lambda f: (2.7 - 2.2 * f) * m
        for s in (-1, 1):
            b.line([(cx - s * half(f0), foot - f0 * (foot - head)), (cx + s * half(f1), foot - f1 * (foot - head))], .5 * m, "m")
    b.dot(cx, head - .6 * m, 1.3 * m, "m")
    for s in (-1, 1):
        for a in np.linspace(-.75, .75, 40):
            b.dot(cx + s * 3.1 * m * math.cos(a), head - .6 * m + 3.1 * m * math.sin(a), .45 * m, "m")
    return b.image()
