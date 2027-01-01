"""Thumbnail for "Chennai 2015: A novel approach to measuring the impact of a natural disaster" (2019-12-24).

Shows: Madras Central station in a photograph of 1880, standing in drawn flood water. Above it runs the article's line
of monthly spending per person in Chennai, January 2015 to December 2016. The wide picture shows more of the same
photograph on both sides.

Yellow: the jump in spending during and after the flood, October 2015 to June 2016. The article: "Households in
Chennai, however, saw a 32% increase in consumption expenditure relative to the non-affected districts." And:
"During the flood, there was a large surge in expenditure which runs for many months."

The figures: read by eye off the article's chart (01-tn-prepost-pce-1y.png). The line is Chennai alone, without the
control group, so it is not the 32 per cent itself.

The real picture: Madras Central station, photograph by Nicholas and Company, 1880, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Central_Railway_Station,_Madras_1880.jpg

Illustrative: the flood water is drawn, and the photograph is 135 years older than the flood.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/12/chennai-2015-novel-approach-to"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Madras Central station. Photograph by Nicholas and Company, 1880, public domain, via Wikimedia Commons, changed."
ALT = "An old railway station standing in flood water under a line of spending that jumps, the jump filled in yellow."

WORK = tl.CACHE / "chennai-2015-novel-approach-to"

# consumption per person in Chennai, rupees a month, January 2015 to December 2016, read off the article's chart
MONTHS = [3050, 3000, 3380, 3580, 3480, 3370, 4030, 4120, 4000, 3940, 5950, 5950,
          5950, 5950, 4200, 4500, 4380, 4870, 2870, 3190, 3010, 3940, 3060, 3170]

def waves(b, x0, x1, y, rows, k="s", t=1.2, gap=3.4):
    """Rows of stepped waves, each crest four steps wide, all rows in step."""
    for r in range(rows):
        n = round((x1 - x0) / 2)
        w = (x1 - x0) / n
        for i in range(n):
            v = (0, 1, 2, 1)[i % 4]
            b.box(x0 + i * w, y + r * gap + v * t * .75, w + .02, t, k)

# the window of the photograph (left, right); the water's surface; ripples: first row, rows, gap; the line: left, width,
# height of the lowest month, cells to the whole rise
LAYOUT = {"square": ((138, 610), 46.4, (50.2, 4, 3.5), (6, 52, 18.6, 13)),
          "wide": ((58, 712), 28.8, (30.8, 2, 2.6), (6, 52, 11.4, 8.4))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, s = b.p, 50
    (x0, x1), line, (first, rows, gap), (lx, lw, low, rise) = LAYOUT[shape]
    wide, tall = b.cols * s, b.rows * s
    im = tl.commons("File:Central Railway Station, Madras 1880.jpg", WORK, 1920)
    top, base = 70, 249                                   # the window of the photograph, and the foot of the station
    k = wide / (x1 - x0)
    im = im.crop((x0, top, x1, base)).resize((wide, round((base - top) * k)), Image.LANCZOS)
    f = k / (3200 / 472)                                  # filter sizes follow the scale
    g0 = tl.lum(im)
    g = np.clip(tl.soft(g0, 4 * f) + .9 * (tl.soft(g0, 4 * f) - tl.soft(g0, 40 * f)), 0, 1)   # the detail, made stronger
    near = Image.fromarray(((tl.soft(g0, 6 * f) < .775) * 255).astype(np.uint8)).copy()
    ImageDraw.floodfill(near, (5, 5), 128)                # only what joins the open sky is sky
    sky = np.asarray(near) == 128
    odd = lambda n: int(n) // 2 * 2 + 1
    body = Image.fromarray((~sky * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(odd(31 * f))).copy()
    ImageDraw.floodfill(body, (wide // 2, body.height - 30), 128)
    sky |= np.asarray(body) != 128                         # and no loose scraps of leaf in it
    tones = (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])
    art = tl.poster(g, (.3, .46, .68), tones)
    art[sky] = p["g"]
    art = tl.clean(art, 9 if shape == "square" else 7)
    y = round(line * s) - art.shape[0]
    a = np.asarray(b.im).copy()
    a[y:y + art.shape[0]] = art
    # the water, with the station's reflection in two quiet tones, broken by ripples
    water = np.zeros((tall - round(line * s), wide, 3), np.uint8)
    water[:] = p["q"]
    dark = ~sky[::-1]
    dark = np.asarray(Image.fromarray((dark * 255).astype(np.uint8)).resize((wide, round(dark.shape[0] * .8)), Image.BILINEAR)) > 127
    h = min(len(dark), len(water))
    water[:h][dark[:h]] = p["s"]
    a[round(line * s):] = water
    b.ground(tl.clean(a, 9))
    b.box(0, line, 64, .9, "m")
    waves(b, 0, 64, first, rows, "g", .9, gap)
    # the line of spending: the months of the flood and the jump are yellow
    P = [(lx + i * lw / 23, low - (v - 2870) * rise / 3080) for i, v in enumerate(MONTHS)]
    b.poly(P[9:18] + [(P[17][0] + (P[18][0] - P[17][0]) * (P[9][1] - P[17][1]) / (P[18][1] - P[17][1]), P[9][1])], "y")
    b.line(P, 1.1, "m")
    for x, y in P:
        b.dot(x, y, .55, "m")
    return b.image()
