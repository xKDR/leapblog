"""Regulating the regulators: Assessing regulation-making frameworks in India's financial sector (2026-09-04)

Shows: the real hills and coast of western, northern and central India, seen from above, with no
borders. Six consultation papers stand at the six financial regulators' home cities: two at Delhi
(IBBI, PFRDA), one at GIFT City (IFSCA), two at Mumbai (SEBI, RBI) and one at Hyderabad (IRDAI).
Yellow: the empty panel in every paper, where the weighing of costs, benefits and alternatives
should be.
Finding: one 2025 paper from each of the six regulators was read, and none did this. "No regulator
assesses alternatives to direct regulation or conducts a cost benefit analysis."

Picture from: Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM, open data,
https://registry.opendata.aws/terrain-tiles/

Checked: the article does not name the cities. Each regulator's published head office address was
looked up on 2026-12-30: SEBI, Bandra Kurla Complex, Mumbai; RBI, Shahid Bhagat Singh Marg, Mumbai;
IBBI, Mayur Bhawan, Connaught Circus, New Delhi; PFRDA, World Trade Centre, Nauroji Nagar, New
Delhi; IFSCA, GIFT City, Gandhinagar; IRDAI, Financial District, Hyderabad. The positions of the
places were checked against OpenStreetMap. One square marks each city, not each office.
Illustrative: the papers and their lines. The RBI's document was a circular and the IRDAI's an
exposure draft; the article counts both among the six consultation papers.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/09/regulating-regulators-assessing"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data. No borders are drawn."
ALT = ("A map of the hills and coast of western, northern and central India with six consultation papers at Delhi, "
       "GIFT City, Mumbai and Hyderabad, each with the same panel left empty in yellow.")
WORK = thumblib.CACHE / "regulating-regulators-assessing"

DELHI, GIFT, MUMBAI, HYDERABAD = (77.21, 28.61), (72.68, 23.16), (72.85, 19.0), (78.35, 17.42)
UNIT, GAP = 1.25, 1.6                     # a paper is 7 x 9 units; the gap between two, in cells
PW, PH = 7 * UNIT, 9 * UNIT


def land(b, t):
    """Heights in six flat tones, sea and low coast palest."""
    p, mix = b.p, thumblib.mix
    el = b.fit(thumblib.soft(np.clip(t.el / 6000, 0, 1), 1.2) * 6000)
    cols = [p["g"], p["q"], mix(p["q"], p["s"], .5), p["s"], mix(p["s"], p["m"], .3), mix(p["s"], p["m"], .55)]
    b.ground(thumblib.clean(thumblib.poster(el, [25, 330, 650, 1100, 2600], cols), 9))


def city(b, x, y):
    b.box(x - 1.1, y - 1.1, 2.2, 2.2, "g"); b.box(x - .7, y - .7, 1.4, 1.4, "m")


def sheet(b, x, y):
    """A consultation paper with an empty yellow panel where the assessment should be."""
    u = UNIT
    b.box(x - .5, y - .5, PW + 1, PH + 1, "g")
    b.box(x, y, PW, PH, "m")
    for j, w in ((1, 3), (3, 5)):
        b.box(x + u, y + j * u, w * u, u, "g")
    b.box(x + u, y + 5 * u, 5 * u, 3 * u, "y")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":                 # papers above or below their city
        t = thumblib.terrain(76.5, 23.3, 17, shape, WORK)
        land(b, t)
        for place, n in ((DELHI, 2), (GIFT, 1), (MUMBAI, 2), (HYDERABAD, 1)):
            x, y = t.to(*place)
            city(b, x, y)
            left = x - (n * PW + (n - 1) * GAP) / 2
            for i in range(n):
                sheet(b, left + i * (PW + GAP), y + 2 if place is DELHI else y - 2 - PH)
    else:                                 # papers beside their city: west coast to the left, the others to the right
        t = thumblib.terrain(75.5, 23.25, 27, shape, WORK)
        land(b, t)
        for place, n, side, up in ((DELHI, 2, 1, .7), (GIFT, 1, -1, PH - .7), (MUMBAI, 2, -1, PH / 2), (HYDERABAD, 1, 1, PH - .7)):
            x, y = t.to(*place)
            city(b, x, y)
            for i in range(n):
                off = 2 + i * (PW + GAP)
                sheet(b, x + off if side > 0 else x - off - PW, y - up)
    return b.image()
