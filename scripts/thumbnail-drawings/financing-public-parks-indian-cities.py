"""Thumbnail for "Financing better public parks in Indian cities" (2026-11-18).

Shows: the 1870 map of Central Park, New York, recoloured, with one drawn bench on one of its
lawns and ten squares under the bench.

Yellow: the bench, the kind of gift that donors pay for. The article: "donors can support
memberships, commemorative benches and trees, restoration projects or endowments."

The ten squares are the ten years of the agreement under which a charity manages the park: "The
Central Park Conservancy and the Royal Parks charity both manage publicly owned parks under
ten-year agreements. Central Park's agreement runs from 2023 to 2033." Public money joined to
private money over a known period is the article's finding; the bench is one detail of it.

The real picture: "Map of the Central Park, January 1st 1870", from the Geographicus collection on
Wikimedia Commons, public domain. Its printed margin names the lithographer, Major & Knapp. Vaux and
Olmsted are the names in the title of the Commons file; they are not printed on the sheet itself.
https://commons.wikimedia.org/wiki/File:1870_Vaux_and_Olmstead_Map_of_Central_Park,_New_York_City_-_Geographicus_-_CentralPark-knapp-1870.jpg

Illustrative: the bench, its size and its place. It marks no real bench.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/11/financing-public-parks-indian-cities"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Vaux and Olmsted, map of Central Park, 1870, public domain, via Wikimedia Commons, recoloured."
ALT = "An 1870 map of Central Park in New York, with a large yellow bench drawn on its lawn and a row of ten black squares below the bench."

WORK = tl.CACHE / "financing-public-parks-indian-cities"
MAP = "File:1870 Vaux and Olmstead Map of Central Park, New York City - Geographicus - CentralPark-knapp-1870.jpg"

# the part of the map shown (left, top, width, in pixels of the 3840-wide file), and the bench's corner in cells
LAYOUT = {"square": (250, 268, 712, 35.5, 10.5),
          "wide": (172, 292, 1100, 25, 5.2)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    left, top, width, x, y = LAYOUT[shape]
    im = tl.commons(MAP, WORK, width=3840).convert("L")
    im = im.crop((left, top, left + width, top + round(width * b.h / b.w))).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    ink = np.clip((0.80 - np.asarray(im, np.float32) / 255) / 0.55, 0, 1)
    ink = np.round(ink * 5) / 5
    b.ground(tl.ramp(ink, [(0, p["g"]), (0.3, p["q"]), (0.55, p["s"]), (1, p["m"])]))
    # the bench on a clear patch, and the ten years under it
    b.box(x - 1.8, y - 1.4, 23.6, 19, "g")
    for z in (x + 2, x + 16):
        b.box(z, y - .6, 2, 12, "m")
    b.box(x, y, 20, 2, "y")
    b.box(x, y + 2.8, 20, 2, "y")
    b.box(x - 1, y + 6.4, 22, 2.6, "y")
    for i in range(10):
        b.box(x + i * 2.07, y + 14.6, 1.37, 1.37, "m")
    # few tones, to keep the file small
    tones = [p["g"], tl.mix(p["g"], p["q"], .5), p["q"], tl.mix(p["q"], p["s"], .5), p["s"]]
    tones += [tl.mix(p["s"], p["m"], t) for t in (.3, .6, 1)] + [p["y"], tl.mix(p["y"], p["m"], .5)]
    q = Image.new("P", (1, 1))
    q.putpalette([z for c in tones for z in c] + list(tones[0]) * (256 - len(tones)))
    return b.image().quantize(palette=q, dither=Image.NONE)
