"""A score card for pre-legislative consultation (23 September 2025).

Shows   Parliament House, New Delhi, on an old lantern slide. In the water before it stand the ten
        criteria of the scorecard, in the article's order, each five points high and filled to the
        score that Kerala's draft information technology policy received.
Yellow  The 13 points of 50 that the draft lost.
Finding "The draft policy in question received an overall score of 37 out of a possible 50 on the scale".
Picture "Delhi, Parlamentet, Dehli.", lantern slide by John Törnquist, 20th century, first
        half, from the archive of the Mission Covenant Church of Sweden. CC0, Wikimedia Commons:
        File:Delhi, Parlamentet, Dehli., Council c, 0964.b.1002.tif
Checked The ten scores, against the article's section on each criterion: justification 5, essential
        elements 5, impact assessment 4, comprehension 4, duration 5, outreach 4, feedback collection 2,
        translations 3, transparency 1, responsiveness 4. They add up to 37.
Stands for  The building stands for lawmaking in general. The scores are for a policy of the Government
        of Kerala, which was not before Parliament. The building is the old Parliament House.
Changed in the picture  The sky is replaced with a flat tone, along an outline read off by hand, which
        also removes the pole beside the dome; the reflection fades into flat water.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import thumblib

FOLDER = "2025/09/a-score-card-for-pre-legislative"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Parliament House, New Delhi: lantern slide by John Törnquist, 20th century, CC0, via Wikimedia Commons."
ALT = "An old photograph of the round, colonnaded Parliament House in New Delhi, with ten black bars in the water before it, seven of them topped in yellow for the points a draft policy lost."
WORK = thumblib.CACHE / "a-score-card-for-pre-legislative"
SLIDE = "File:Delhi, Parlamentet, Dehli., Council c, 0964.b.1002.tif"

SCORES = (5, 5, 4, 4, 5, 4, 2, 3, 1, 4)                   # out of 5, in the article's order
# Places on the slide are in units of 1/1600 of its width.
SKY = [(0, 0), (0, 445), (145, 440), (150, 405), (207, 400), (211, 366), (250, 346), (254, 318), (300, 302), (500, 285),
       (700, 277), (795, 275), (797, 250), (812, 231), (829, 250), (830, 275), (1000, 276), (1200, 284), (1330, 300),
       (1370, 320), (1412, 344), (1414, 425), (1600, 425), (1600, 0)]
SHORE = 535
# x0, x1   the part of the slide shown        off   how far down it starts, in cells
# fade     where the reflection is gone       bars  left edge, pitch, top, width, height of a point
LAYOUT = {"square": (170, 1455, 3, 735, (5, 5.6, 43, 3.6, 2.8)),
          "wide": (60, 1560, -7.4, 650, (5, 5.6, 20.8, 3.6, 2.5))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    x0, x1, off, fade, (left, pitch, top_bar, wide, u) = LAYOUT[shape]
    im = thumblib.commons(SLIDE, WORK, width=3840).filter(ImageFilter.MedianFilter(9))
    q = im.width / 1600
    W, H = b.w * thumblib.SS, b.h * thumblib.SS
    c = W / (x1 - x0)                                     # finished pixels for one unit
    small = im.crop((round(x0 * q), 0, round(x1 * q), im.height))
    g = thumblib.lum(small.resize((W, round(small.height * W / small.width)), Image.LANCZOS))
    ink = thumblib.ramp(thumblib.soft(g, 3), [(.12, p["m"]), (.38, thumblib.mix(p["m"], p["s"], .7)), (.58, p["s"]),
                                              (.80, p["g"]), (1, p["g"])])
    top = round(off * thumblib.U * thumblib.SS)
    pic = np.zeros((H, W, 3), np.uint8)
    pic[:] = p["q"]
    a, z = max(top, 0), min(H, top + ink.shape[0])
    pic[a:z] = ink[a - top:z - top]
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    if top > 0:
        d.rectangle([0, 0, W, top], fill=255)
    d.polygon([((x - x0) * c, y * c + top) for x, y in SKY], fill=255)
    pic[np.asarray(m) > 127] = p["q"]
    if shape == "wide":                                   # the last of the sky, beside the building and between the trees
        ys, xs = np.mgrid[0:H, 0:W]
        ux, uy = xs / c + x0, (ys - top) / c
        tone = np.zeros((H, W), np.float32)
        tone[a:z] = g[a - top:z - top]
        sky = np.clip((tone - .3) / .12, 0, 1) * (((ux < 210) & (uy < 459)) | ((ux > 1415) & (uy < 444)))
        pic = (pic * (1 - sky[..., None]) + np.array(p["q"]) * sky[..., None]).astype(np.uint8)
    t = np.clip((np.arange(H) - (SHORE * c + top)) / ((fade - SHORE) * c), 0, 1)[:, None, None]
    b.ground((pic * (1 - t) + np.array(p["q"]) * t).astype(np.uint8))
    for i, won in enumerate(SCORES):
        x = left + i * pitch
        b.box(x, top_bar, wide, 5 * u, "m")
        if won < 5:
            b.box(x, top_bar, wide, (5 - won) * u, "y")
    return b.image().quantize(140, dither=Image.NONE).convert("RGB")
