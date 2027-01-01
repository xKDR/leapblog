"""Information about COVID-19 in India (13 June 2020).

Shows   The well known picture of the coronavirus with 16 of its 37 squares blank. In the wide picture the
        missing part is pulled out to the right of the virus.
Yellow  What we are not told: the 16 blank squares, 43 in a hundred.
Finding "None of the information shared is available in a machine-readable or standardised format." In the
        article's Table 1, which asks 12 facts of 6 states, 31 of the 72 answers are N, for not reported:
        also 43 in a hundred. "Only ICU patients", for Karnataka, counts as an answer.
Picture The coronavirus SARS-CoV-2, illustration by Alissa Eckert and Dan Higgins, United States Centers for
        Disease Control and Prevention, 2020. Public domain, Wikimedia Commons:
        File:SARS-CoV-2 without background.png
Illustrative  Which squares are blank is our choice and matches no particular fact.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/06/information-about-covid-19-in-india-13"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The coronavirus SARS-CoV-2. Illustration by Alissa Eckert and Dan Higgins, United States Centers for Disease Control "
          "and Prevention, 2020, public domain, via Wikimedia Commons, changed.")
ALT = "The coronavirus, with part of the ball missing and marked by sixteen yellow squares."
WORK = tl.CACHE / "information-about-covid-19-in-india-13"

# x is a blank square, o is a corner wiped clean, - is a corner that the ball does not fill
BLANK = ("--...o-", "-....xo", "....x.x", "....xxx", "...xxxx", "-..xxxo", "--xxxo-")
assert sum(r.count("x") for r in BLANK) == 16 and sum(r.count("x") + r.count(".") for r in BLANK) == 37


def virus():
    """The virus in flat tones on a square board, before any square is blanked."""
    b = tl.Board("square", PAPER)
    S, p = tl.U * tl.SS, b.p
    tl.commons("File:SARS-CoV-2 without background.png", WORK)      # fetches it; opened again to keep its transparency
    im = Image.open(WORK / "sources" / "commons-sars-cov-2-without-background.png").convert("RGBA")
    side = 56 * S
    im = im.crop(im.getchannel("A").getbbox()).resize((side, side), Image.LANCZOS)
    art = Image.new("RGBA", b.im.size, (255, 255, 255, 0))
    art.paste(im, (4 * S, 4 * S))
    a = np.asarray(art, np.float32) / 255
    red = tl.soft((a[..., 0] - a[..., 1] > .2).astype(np.float32) * (a[..., 1] < .42), 5) > .5
    g = tl.soft(tl.lum(Image.fromarray((a[..., :3] * 255).astype(np.uint8))), 9)
    alpha = tl.soft(a[..., 3], 4)
    out = tl.poster(g, (.33, .56), (tl.mix(p["s"], p["m"], .18), p["s"], tl.mix(p["s"], p["q"], .6)))
    bright = tl.soft(a[..., 0], 5)
    out[red] = p["m"]
    out[red & (bright > .66)] = tl.mix(p["m"], p["s"], .5)
    out[alpha < .6] = p["g"]
    return Image.fromarray(tl.clean(out, 11))


def draw(shape):
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    ball = virus()
    # the side of a square, the ball's top left corner, and how far the missing part is pulled to the right
    if shape == "square":
        c, x0, y0, away = 8, 4, 4, 0
        b.ground(ball)
    else:
        c = 4.8
        away = 2.8 * c
        x0, y0 = (64 - 7 * c - away) / 2, (36 - 7 * c) / 2
        n = round(7 * c * S)
        b.im.paste(ball.crop((4 * S, 4 * S, 60 * S, 60 * S)).resize((n, n), Image.LANCZOS), (round(x0 * S), round(y0 * S)))
        b.d = ImageDraw.Draw(b.im)
    u = c / 8
    cells = [(x0 + i * c, y0 + j * c, ch) for j, row in enumerate(BLANK) for i, ch in enumerate(row) if ch in "xo"]
    for x, y, _ in cells:
        b.box(x, y, c + (.04 if away else 0), c + (.04 if away else 0), "g")
    for x, y, ch in cells:
        if ch == "x":
            b.box(x + away + .5 * u, y + .5 * u, 7 * u, 7 * u, "y")
    return b.image()
