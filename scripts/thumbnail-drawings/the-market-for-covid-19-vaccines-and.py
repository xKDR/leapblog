"""Thumbnail for "The market for Covid-19 vaccines and the tipping point to herd immunity" (2020-09-27).

Shows: the health agency picture of the coronavirus that everyone saw in 2020, beside bars of the
demand for a vaccine over time, which start high and then collapse.

Yellow: the short hot market at the start. The article: "In such a world, vaccine makers face the
prospect of a short hot market." And: "Vaccine demand would then decline."

The real picture: the coronavirus SARS-CoV-2, an illustration by Alissa Eckert and Dan Higgins made at
the Centers for Disease Control and Prevention, United States, 2020, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:SARS-CoV-2_without_background.png

Illustrative: the ten bars and their heights are invented; the article gives no such series. The virus
is a scientific illustration and not a photograph.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/09/the-market-for-covid-19-vaccines-and"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The coronavirus SARS-CoV-2. Illustration by Alissa Eckert and Dan Higgins, Centers for Disease Control and Prevention, "
          "2020, public domain, via Wikimedia Commons, changed.")
ALT = "The coronavirus above a row of bars that start tall and yellow and then fall to low black ones."

WORK = tl.CACHE / "the-market-for-covid-19-vaccines-and"
DEMAND = (33, 46, 46, 37, 14, 8, 5, 3.4, 2.4, 2.4)           # invented, see above
HOT = 4                                                      # the bars of the hot market


def virus(b, x, y, w):
    """The virus, w cells across, in flat tones, cut out by its own transparent ground."""
    tl.commons("File:SARS-CoV-2 without background.png", WORK, 1280)
    im = Image.open(next((WORK / "sources").glob("commons-sars-cov-2-without-background.*"))).convert("RGBA")
    n, k = round(w * 50), w / 29
    im = im.resize((n, round(n * im.height / im.width)), Image.LANCZOS)
    a = np.asarray(im.convert("RGB").filter(ImageFilter.GaussianBlur(7 * k)), np.float32) / 255
    g = tl.soft(tl.lum(im), 16 * k)
    art = tl.poster(g, (.50,), (b.p["s"], b.p["q"]))             # the round body, in two tones
    spike = tl.soft(((a[..., 0] - a[..., 1]) * 3).clip(0, 1), 9 * k) > .6
    art[spike] = b.p["m"]                                        # the spikes are red in the original
    art = tl.clean(art, 27 if k == 1 else 21)
    b.im.paste(Image.fromarray(art), (round(x * 50), round(y * 50)), im.getchannel("A").point(lambda v: 255 if v > 127 else 0))


# the first bar, the step, the width of a bar, the foot of the bars, the scale of their heights; the line; the virus: x, y, width
LAYOUT = {"square": (6, 5.3, 4.3, 56, 1, (6, 57, 52, 1.2), (29, 7, 29)),
          "wide": (4.5, 5.6, 4.6, 31.4, .6, (4.5, 32.2, 55, 1.1), (35.6, 2.6, 22.4))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    x, step, w, foot, k, line, where = LAYOUT[shape]
    for i, h in enumerate(DEMAND):
        b.box(x + i * step, foot - h * k, w, h * k, "y" if i < HOT else "m")
    b.box(*line)
    virus(b, *where)
    return b.image()
