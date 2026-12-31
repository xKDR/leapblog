"""Pumped storage plants in India: Assessing policies and progress (20 March 2025).

Shows   The Srisailam dam on the Krishna river, from a photograph, with two drawn arrows, for water pumped up and let
        down again, and a drawn battery of eight cells.
Yellow  One cell of the eight: the 3.3 GW built, against the 26.69 GW needed by 2031-32 (12.4 per cent; one in eight
        is 12.5).
Finding "Of the 91 projects in the dataset, 17 are under implementation, and six have been completed. The completed
        projects account for 3.3 GW of storage capacity." The need is "26.69 GW of pumped storage capacity".
Picture "Srisailam Dam -May 2024 02", photograph by Icy-max241, 25 May 2024, CC0, Wikimedia Commons:
        https://commons.wikimedia.org/wiki/File:Srisailam_Dam_-May_2024_02.jpg
Changed It is recoloured in flat tones, with the sky cleared and the water below the dam made one flat tone.
Checked Srisailam does have a pumped storage plant: the underground power house on its left bank, six reversible units
        of 150 MW, 900 MW in all. The right bank power house, seven units of 110 MW, is an ordinary one.
        Sources, read 31 December 2026: https://en.wikipedia.org/wiki/Srisailam_Dam and, for the left bank only,
        https://www.gem.wiki/Srisailam_Left_Bank_hydroelectric_plant (seen as a search extract).
Illustrative  The arrows stand for pumped storage in general. They do not mark where water moves at this dam: the
        pumping power house is underground and cannot be seen. The article does not name Srisailam.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/03/pumped-storage-plants-in-india"
PAPER = "blush"
KIND = "real picture"
CREDIT = "The Srisailam dam on the Krishna river. Photograph by Icy-max241, 2024, CC0, via Wikimedia Commons, changed."
ALT = ("The Srisailam dam on the Krishna river, with two drawn arrows, one up and one down, and a battery of eight "
       "cells with only the first one filled, in yellow.")
WORK = tl.CACHE / "pumped-storage-plants-in-india"
# the window of the photograph (1920 wide), the arrows (left edges, top, width, height) and the battery
LAYOUT = {"square": ((420, 40, 1800, 1420), ((22, 34), 17, 9, 22), (9, 46, 44, 13)),
          "wide": ((0, 70, 1920, 1150), ((28, 38), 5.5, 7, 16), (5, 25.4, 34, 8.6))}

# read off a copy 900 pixels wide: the still water below the dam, and the sky
WATER = ((0, 445), (100, 446), (290, 402), (430, 418), (600, 450), (614, 480), (480, 600), (350, 680), (0, 680))
SKY = ((0, 0), (900, 0), (900, 98), (852, 98), (850, 84), (835, 84), (820, 94), (640, 118), (510, 135), (420, 128),
       (340, 108), (300, 112), (262, 126), (150, 118), (0, 84))


def arrow(b, x, y, w, h, up, k, g=0):
    """A stepped pixel arrow from its top left corner; g cells larger all round for a margin."""
    n = 5
    for i in range(n):
        half = (i + 1) * w / 2 / n
        yy = y + i if up else y + h - 1 - i
        b.box(x + w / 2 - half - g, yy - g, 2 * half + 2 * g, 1 + 2 * g, k)
    b.box(x + w / 2 - w * .2 - g, y + (n if up else 0) - g, w * .4 + 2 * g, h - n + 2 * g, k)


def battery(b, x, y, w, h, n=8, lit=1):
    """A battery lying down: n cells, `lit` of them yellow."""
    t, gap = (1.5, .9) if h > 10 else (1.2, .7)
    b.box(x - 1, y - 1, w + 2, h + 2, "g"); b.box(x + w, y + h * .28 - 1, 3, h * .44 + 2, "g")
    b.box(x, y, w, h); b.box(x + w, y + h * .28, 2, h * .44)
    b.box(x + t, y + t, w - 2 * t, h - 2 * t, "g")
    cw = (w - 2 * t - gap * (n + 1)) / n
    for i in range(n):
        b.box(x + t + gap + i * (cw + gap), y + t + gap, cw, h - 2 * t - 2 * gap, "y" if i < lit else "q")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    window, (xs, top, w, h), cells = LAYOUT[shape]
    im = tl.commons("File:Srisailam Dam -May 2024 02.jpg", WORK, 1920).crop(window)
    g = tl.lum(im)
    g = np.clip(.52 + (g - tl.soft(g, 130)) * 2.3 + (tl.soft(g, 130) - .55) * .5, 0, 1)    # more contrast, area by area
    dark = tl.mix(p["m"], p["s"], .25)
    out = tl.poster(tl.soft(g, 2.4), (.22, .37, .5, .66), (dark, tl.mix(p["m"], p["s"], .65), p["s"], p["q"], p["g"]))
    out = tl.clean(out, 11)
    water = WATER if shape == "square" else (*WATER[:6], (577, 548), *WATER[6:])    # the wide shows more of the shore
    for pts, c in ((water, dark), (SKY, p["g"])):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).polygon([(x * 1920 / 900 - window[0], y * 1920 / 900 - window[1]) for x, y in pts], fill=1)
        out[np.asarray(m) == 1] = c
    b.ground(out)
    for x, up in zip(xs, (True, False)):
        for grow, c in ((1, "g"), (0, "m")):
            arrow(b, x, top, w, h, up, c, grow)
    battery(b, *cells)
    return b.image()
