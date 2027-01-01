"""Time to resolve insolvencies in India (11 March 2019).

Shows: one longcase clock, four times, for the four busiest benches of the tribunal: Chennai, Ahmedabad,
Mumbai and New Delhi. Each clock's door is filled to the share of cases that end within a year.
Yellow: that share: 60, 41, 36 and 21 per cent, drawn to measure.
Finding: "Within a year's time, the outcome probability is 60%, 41%, 36%, and 21% for Chennai, Ahmedabad,
Mumbai, and Delhi respectively." (Table 3 gives 0.7961 still open in New Delhi, which is 20 per cent.)
The real picture: longcase clock with calendar by Joseph Knibb, about 1680, photograph by The Metropolitan
Museum of Art, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Longcase_clock_with_calendar_MET_DP346432.jpg
Illustrative: the clock is English and stands for time. Its dial is redrawn plain and its door panel is
replaced by the measure. Nothing in the picture names the benches.
"""
import pathlib
import sys
import math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/03/time-to-resolve-insolvencies-in-india"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Longcase clock with calendar, Joseph Knibb, about 1680. Photograph by The Metropolitan Museum of Art, CC0, via Wikimedia Commons, changed."
ALT = "Four identical longcase clocks whose doors are filled with yellow to four falling heights."
WORK = tl.CACHE / "time-to-resolve-insolvencies-in-india"
S = tl.U * tl.SS


# the share of cases that had ended within 360 days of admission, as the article gives it, one clock for each bench
ENDED = (("Chennai", .60), ("Ahmedabad", .41), ("Mumbai", .36), ("New Delhi", .21))
CLOCK = "File:Longcase clock with calendar MET DP346432.jpg"


def clocks(p, height):
    """The longcase clock cut out in flat tones, `height` cells tall, and its mask, with a function giving the
    door panel filled from the bottom to a share."""
    im = tl.commons(CLOCK, WORK, 1280).crop((412, 230, 868, 2108))
    k = height * S / im.size[1]
    im = im.resize((round(im.size[0] * k), round(height * S)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    sat = a.max(-1) - a.min(-1)
    solid = (tl.soft(((sat > .10) | (g < .30)).astype(np.float32), 2) > .5)
    m = Image.fromarray((solid * 255).astype(np.uint8))
    hull = Image.new("L", im.size, 0)                     # the body of the clock, so that no hole is left in it
    at = lambda pts: [((x - 412) * k, (y - 230) * k) for x, y in pts]
    ImageDraw.Draw(hull).polygon(at([(452, 400), (812, 400), (812, 735), (748, 790), (748, 1735), (784, 1775), (784, 2030),
                                     (532, 2068), (474, 2010), (474, 1760), (500, 1725), (492, 790), (452, 735)]), fill=255)
    m = np.maximum(np.asarray(m), np.asarray(hull))
    out = tl.clean(tl.poster(tl.soft(g, 3), (.20, .31, .47), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)

    def filled(share):
        o = Image.fromarray(out)
        d = ImageDraw.Draw(o)
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = (563, 832), (716, 834), (722, 1716), (568, 1734)
        d.polygon(at([(x0, y0), (x1, y1), (x2, y2), (x3, y3)]), fill=p["g"])
        d.polygon(at([(545, 446), (756, 458), (756, 690), (545, 690)]), fill=p["q"])        # the dial, redrawn plain
        cx, cy, r = (650 - 412) * k, (570 - 230) * k, 100 * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=p["g"])
        for j in range(12):
            t = math.radians(30 * j)
            x, y, q = cx + r * .80 * math.sin(t), cy - r * .80 * math.cos(t), r * (.075 if j % 3 else .11)
            d.rectangle([x - q, y - q, x + q, y + q], fill=p["m"])
        for deg, ln, wd in ((300, .48, .13), (60, .62, .10)):
            t = math.radians(deg)
            d.line([(cx, cy), (cx + r * ln * math.sin(t), cy - r * ln * math.cos(t))], fill=p["m"], width=round(r * wd))
        d.ellipse([cx - r * .1, cy - r * .1, cx + r * .1, cy + r * .1], fill=p["m"])
        mid = lambda a, c: a + (c - a) * share
        d.polygon(at([(mid(x3, x0), mid(y3, y0)), (mid(x2, x1), mid(y2, y1)), (x2, y2), (x3, y3)]), fill=p["y"])
        return o
    return filled, Image.fromarray(m)


# the clock's height, its top, the sides' margin, and the line it stands on (left, top, width, height)
LAYOUT = {"square": (48, 7.6, 5, (4, 56, 56, 1)),
          "wide": (31, 2, 5, (4, 33.4, 56, 1))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    h, top, margin, line = LAYOUT[shape]
    filled, m = clocks(b.p, h)
    w = m.size[0] / S
    gap = (64 - 2 * margin - 4 * w) / 3
    for i, (_, share) in enumerate(ENDED):
        b.im.paste(filled(share), (round((margin + i * (w + gap)) * S), round(top * S)), m)
    b.d = ImageDraw.Draw(b.im)
    b.box(*line)
    return b.image()
