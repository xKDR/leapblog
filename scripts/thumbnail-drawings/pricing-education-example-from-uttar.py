"""Thumbnail for "Pricing education: An example from Uttar Pradesh" (2020-07-21).

Shows: La Martiniere in Lucknow, a private school in Uttar Pradesh, from a photograph of 1858. Below it hang
five price tags. Four of them are only dotted outlines.

Yellow: the one price tag that counts, teacher salaries. The article: "Section 4(1) reduces all those
grounds to only one: teacher salaries."

The real picture: "Lucknow - La Martiniere", photograph by Felice Beato, 1858, public domain, Wikimedia
Commons. https://commons.wikimedia.org/wiki/File:Lucknow_-_La_Martiniere_(1858).jpg

Changed: the photograph is cut off above the heads of the people who stand in front of the building, and the sky is
made plain. Small figures on the terraces and some of the gate remain as flat shapes. The wide picture shows the same part of
the photograph, smaller; it ends at the building's own right end.

Not checked: that the school is private is general knowledge, not from the article.

Illustrative: the article does not name this school, which is far grander than the low-cost schools the article wants
more of. Five tags stand for the costs in Section 3 of the law, which are not a fixed number.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/07/pricing-education-example-from-uttar"
PAPER = "beige"
KIND = "real picture"
CREDIT = "La Martiniere, Lucknow. Photograph by Felice Beato, 1858, public domain, via Wikimedia Commons, changed."
ALT = "An old school building in Lucknow above a row of five price tags, four of them only dotted outlines and one solid yellow."

WORK = tl.CACHE / "pricing-education-example-from-uttar"
S = tl.U * tl.SS


def school(p):
    """The building in flat tones on plain paper, 3200 pixels wide."""
    im = tl.commons("File:Lucknow - La Martiniere (1858).jpg", WORK, 1920)
    top, foot = -60, 1003                                    # the cut, above the people's heads
    g = tl.lum(im)[:foot]
    g = np.concatenate([np.ones((-top, g.shape[1]), np.float32), g])
    w = 3200
    h = round(w * g.shape[0] / g.shape[1])
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
    g = tl.soft(g, 3)
    dark = Image.fromarray(((g < .6) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))
    small = dark.resize((w // 8, h // 8), Image.BOX).point(lambda v: 255 if v > 110 else 0)
    small = small.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    frame = Image.new("L", (small.width, small.height + 2), 0)
    frame.paste(small, (0, 1))
    ImageDraw.floodfill(frame, (0, 0), 90)                   # the sky; what it cannot reach is the building
    small = frame.crop((0, 1, small.width, small.height + 1)).point(lambda v: 0 if v == 90 else 255)
    body = np.asarray(small.resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))) > 127
    body[round(17 * S):round(19.4 * S), round(24.3 * S):round(25.9 * S)] = True            # a pale wall the sky leaks into
    g = np.where(body, np.minimum(g, .65), np.where(g < .6, g, 1))
    return tl.clean(tl.poster(g, (.24, .42, .56, .66), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), 9)


def dotted(b, pts, t, gap, k="m"):
    """An outline in small squares."""
    for p, q in zip(pts, pts[1:]):
        n = max(1, round(math.dist(p, q) / gap))
        for i in range(n):
            x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
            b.box(x - t / 2, y - t / 2, t, t, k)


def draw(shape):
    b = tl.Board(shape, PAPER)
    art = school(b.p)
    if shape == "square":
        y = len(art) / S
        arr = np.asarray(b.im).copy()
        arr[:len(art)] = art
        b.ground(arr)
        line, side, tw, th, drop, f = 1.2, 5, 8.4, 14.5, 5.5, 1
    else:
        across, y = 51, 24                                   # cells: how wide the photograph is, and where it ends
        im = Image.fromarray(art).crop((0, 0, round(1869 / 1920 * 3200), len(art)))
        k = across * S / 3200
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        b.im.paste(im, (0, round(y * S) - im.height))
        line, side, tw, th, drop, f = 1, 5, 6, 8, 2.4, .72
    b.box(0, y, 64, line, "m")
    n = 5
    gap = (64 - 2 * side - n * tw) / (n - 1)
    for i in range(n):
        x, t = side + i * (tw + gap), y + drop
        c = x + tw / 2
        yes = i == 2
        b.box(c - .25, y + 1, .5, drop - 1 + (1.6 * f if yes else .2), "m")
        s = 3 * f
        q = 2.4 * f
        pts = [(x, t + s), (x + q, t), (x + tw - q, t), (x + tw, t + s), (x + tw, t + th), (x, t + th), (x, t + s)]
        if not yes:
            dotted(b, pts, .7 if f == 1 else .55, 1.55 if f == 1 else 1.2)
            continue
        b.poly(pts, "y")
        b.dot(c, t + 2.4 * f, .9 * f, "m")
        for j, ww in enumerate((5, 5, 3)):
            b.box(x + 1.7 * f, t + (5.6 if f == 1 else 3.7) + j * (2.6 if f == 1 else 1.4), ww * f, 1 if f == 1 else .65, "m")
    return b.image()
