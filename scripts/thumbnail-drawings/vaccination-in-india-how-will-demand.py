"""Thumbnail for "Vaccination in India: How will demand change when persons above age 18 are eligible?" (2021-04-27).

Shows: four vials, one for each age group, youngest to oldest: 0 to 17, 18 to 44, 45 to 59, 60 and over.
The body of each vial is as tall as the group is large. The first is only a dotted outline, because those
under 18 are not eligible.

Yellow: the group aged 18 to 44, which is newly eligible and the largest. The article: "Opening up the
vaccination to those above age 18 has meant that the magnitude of the eligible population has gone up
from 446 million to 1.06 billion."

The heights are the article's own numbers, from its table of the age structure in late 2020: 344, 622,
321 and 125 million. Only the bodies are to scale. The caps and necks are the same size on every vial.
The marks on the glass are decoration and count nothing. (The three adult groups add to 1.068 billion,
which the article writes as 1.06.)
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/vaccination-in-india-how-will-demand"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "Four vaccine vials of different heights in a row, the first only a dotted outline and the second, by far the tallest, in yellow."

AGES = (344, 622, 321, 125)                          # millions: 0-17, 18-44, 45-59, 60 and over


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        floor, w, k, left, pitch = 57, 10, 42 / 622, 5.5, 14.33
        cap, neck, mark, gap, base = 3.4, 2, 1, 3.9, (4, 56, 1.2)
    else:                                            # the same four, set wider apart and wider themselves
        floor, w, k, left, pitch = 32, 11.8, 22 / 622, 5, 14.07
        cap, neck, mark, gap, base = 2.8, 1.6, .9, 3.2, (3, 58, 1.2)
    lid = neck + .6 + cap                            # from the shoulder to the top of the cap
    for i, n in enumerate(AGES):
        x, h = left + i * pitch, n * k
        y = floor - h
        if i == 0:                                   # not eligible: only its outline, in dots
            across = round((w - 1) / 1.8)
            step = (w - 1) / across
            for t in range(across + 1):
                b.box(x + t * step, floor - 1, 1, 1)
            for s in (x, x + w - 1):
                m = round((h - 1) / 1.8)
                for t in range(1, m + 1):
                    b.box(s, floor - 1 - t * (h - 1) / m, 1, 1)
            for t in range(1, across):
                b.box(x + t * step, y, 1, 1)
            for t in range(across - 1):
                b.box(x + step + t * step, y - lid + 1, 1, 1)
            mid = y - (lid - 1) / 2
            b.box(x + step, mid, 1, 1); b.box(x + w - 1 - step, mid, 1, 1)
            continue
        c = "y" if i == 1 else "m"
        b.box(x, y, w, h, c)
        b.box(x + 2, y - neck, w - 4, neck, c)
        b.box(x + 1, y - lid, w - 2, cap, "m")
        t = y + (3 if shape == "square" else 2.2)
        while t < floor - (2.5 if shape == "square" else 1.8):                   # marks on the glass
            b.box(x + w - 5, t, 3.4, mark, "m" if i == 1 else "g")
            t += gap
    b.box(base[0], floor, base[1], base[2])
    return b.image()
