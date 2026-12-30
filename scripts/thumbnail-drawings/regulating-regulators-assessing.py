"""Regulating the regulators: Assessing regulation-making frameworks in India's financial sector (2026-09-04)

Shows: the government's Currency Office on Dalhousie Square, Calcutta, in an old photograph. Six
of its windows, three on each upper floor, are blanked out. The wide picture shows the
whole breadth of the photograph, with a strip of plain paper at each side.
Yellow: the six blank windows, one for each of the six financial regulators, and the same thing
missing from the paper each one wrote.
Finding: one 2025 paper from each of the six regulators was read, and none weighed costs against
benefits or alternatives. "No regulator, including those whose frameworks expressly require it, included a
cost-benefit analysis in its consultation paper, and no regulator assessed available alternatives to
direct regulation."

Picture from: Wikimedia Commons, "Currency Office in Dalhousie Square, Calcutta in 1878.jpg", unknown
photographer, public domain,
https://commons.wikimedia.org/wiki/File:Currency_Office_in_Dalhousie_Square,_Calcutta_in_1878.jpg
The date 1878 is the one Commons gives.

What the building is, checked on 2026-12-30. Confirmed: the caption on the print itself reads "Dalhousie
Square, East, and Money Currency Office". The building is now called the Currency Building; it was
built for the Agra Bank (1833 in most accounts) and later became the government's Currency Office. The
Reserve Bank's own history says that in 1935 it took over the work of the Controller of the Currency, and
that the Currency Offices, Calcutta's among them, became branches of its Issue Department
(https://rbi.org.in/Scripts/pm_britishindia.aspx). That is the link to the article.
Not confirmed: that this was the Reserve Bank's first central office, from 1935 to 1937. Wikipedia and
India's tourism site say so, but the Reserve Bank's Kolkata page says it began in another
building, on Council House Street, now the RBI Museum
(https://m.rbi.org.in/regionalbranch/kolkata/Profile.aspx). Do not repeat the claim.
Illustrative: which windows are blank. The building stands for regulators in general, not for all six.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/09/regulating-regulators-assessing"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The Currency Office, Dalhousie Square, Calcutta, 1878. Unknown photographer, public domain, "
          "via Wikimedia Commons, recoloured and changed.")
ALT = "An old photograph of the Currency Office in Calcutta with six of its arched windows blanked out in yellow."
WORK = thumblib.CACHE / "regulating-regulators-assessing"

# left, right, top, foot at the left, foot at the right: read off the photograph, in cells of the square
WINDOWS = [(31.5, 33.4, 16.6, 25.0, 24.2), (35.4, 37.6, 13.7, 23.4, 22.5), (40.0, 42.6, 10.5, 20.9, 19.9),
           (31.5, 33.5, 30.7, 39.0, 38.6), (35.4, 37.7, 28.9, 38.0, 37.5), (40.0, 42.7, 26.9, 36.6, 36.0)]
LEFT, TOP, SIDE = 239, 5, 470             # the part of the photograph in the square, in its own pixels


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    im = thumblib.commons("File:Currency Office in Dalhousie Square, Calcutta in 1878.jpg", WORK)
    if shape == "square":
        x0, y0, wide, blur = LEFT, TOP, SIDE, 5
        part = im.crop((x0, y0, x0 + wide, y0 + wide))
    else:                                 # the whole breadth of the photograph, from roof to foot, with paper at each side
        x0, y0, wide, blur = -24, 1, 760, 3.3
        part = Image.new("RGB", (wide, 428), "white")
        part.paste(im.crop((2, y0, 710, y0 + 428)), (2 - x0, 0))
    g = thumblib.soft(b.fit(thumblib.lum(part)), blur)
    p = b.p
    b.ground(thumblib.ramp(g, [(.16, p["m"]), (.42, thumblib.mix(p["m"], p["s"], .45)), (.62, p["s"]), (.78, p["q"]),
                               (.90, p["g"]), (1, p["g"])]))
    k = SIDE / wide                       # from cells of the square to cells of this picture

    def to(x, y):
        return (LEFT - x0) / wide * 64 + x * k, (TOP - y0) / wide * 64 + y * k

    for m, colour in ((.45, "g"), (.1, "y")):
        for l, r, t, fl, fr in WINDOWS:
            l, r, t = l - m, r + m, t - m
            h = (r - l) / 2
            arch = [(l + h - h * math.cos(a), t + 1.25 * h - 1.25 * h * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
            b.poly([to(*q) for q in arch + [(r, fr + m), (l, fl + m)]], colour)
    return b.image().quantize(140, dither=Image.NONE).convert("RGB")
