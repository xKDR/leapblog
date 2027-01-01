"""Disclosures in privacy policies: Does 'notice and consent' work? (19 February 2019).

Shows   A phone on a privacy policy so long that it runs off both ends of the picture. On its screen, one box is
        ticked.
Yellow  The ticked box: consent given in one tap.
Finding "The average score of the sample (155 students) is about 5.3 on 10", and "Respondents fared the worst on
        policies that had the most unspecified terms, and on policies that were long."
Limits  A drawn idea. It shows long policies and one-tap consent, not the quiz. The phone, the text and its length are
        illustrative and copy no real service.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/02/disclosures-in-privacy-policies-does"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A phone with a ticked yellow box, lying on a page of fine print that runs off both ends of the picture."
S = tl.U * tl.SS


def draw(shape):
    b = tl.Board(shape, PAPER)
    sq = shape == "square"
    rng = np.random.default_rng(4)
    x, w = (7, 50) if sq else (5, 54)
    b.box(x, 0, w, b.rows, "q")
    y, n = -.4, 0
    while y < b.rows:                                 # fine print, in paragraphs
        last = n % 6 == 5
        end = w - 7 if not last else rng.integers(14, 34)
        at = 0
        while at < end:
            word = min(rng.choice([2, 3, 3, 4, 5]), end - at)
            if word >= 1.4:
                b.box(x + 3.5 + at, y, word, .8, "s")
            at += word + .7
        n += 1
        y += 1.75 if not last else 3
    # the phone, in the square's own measures, k cells to one of them
    k, ox, oy = (1, 16, 7) if sq else (.66, 32 - 16 * .66, 1.5)
    pw, ph = 32, 50
    box = lambda u, v, a, c, col: b.box(ox + u * k, oy + v * k, a * k, c * k, col)

    def rrect(u, v, a, c, r, col):
        b.d.rounded_rectangle([(ox + u * k) * S, (oy + v * k) * S, (ox + (u + a) * k) * S - 1, (oy + (v + c) * k) * S - 1],
                              r * k * S, fill=b.col(col))
    rrect(-1, -1, pw + 2, ph + 2, 4.4, "q") if not sq else None       # a margin of pale paper round the phone
    rrect(0, 0, pw, ph, 3.6, "m")
    rrect(2, 4.4, pw - 4, ph - 8.8, .8, "g")
    box(12, 1.9, 8, .8, "s")
    box(11, ph - 2.6, 10, .8, "s")
    y, n, rng = 6.4, 0, np.random.default_rng(9)
    while y < 24.5:
        last = n in (4, 9)
        end = 22 if not last else 12
        at = 0
        while at < end:
            word = min(rng.choice([2, 3, 3, 4, 5]), end - at)
            if word >= 1.4:
                box(5 + at, y, word, .9, "m")
            at += word + .7
        n += 1
        y += 1.8 if not last else 3
    box(5, 30, 11, 11, "y")
    at = lambda u, v: (ox + (5 + 11 * u) * k, oy + (30 + 11 * v) * k)
    b.line([at(.2, .53), at(.42, .75), at(.82, .27)], 11 * .15 * k, "m")
    box(18.4, 33, 8.6, 1.6, "m")
    box(18.4, 36.6, 5.6, 1.6, "m")
    return b.image()
