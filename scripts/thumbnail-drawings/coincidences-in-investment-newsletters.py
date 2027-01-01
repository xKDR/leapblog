"""Coincidences in investment newsletters, fund managers and bellwether constituences (11 May 2019).

Shows: a roulette wheel from an encyclopaedia of 1911 and a share-price chart that goes up four times in a
row. In the square the chart sits in the middle of the wheel. In the wide picture it stands beside the
wheel, which then shows its own centre as the plate draws it.
Yellow: the chart's disc: four good years, which may be nothing but luck.
Finding: "At the end of year 4, you are solid gold: you are holding one newsletter which correctly timed the
market for 4 years in a row." and "It could just be survivorship bias at work."
The real picture: "EB1911 Roulette", Encyclopaedia Britannica, 11th edition, 1911, public domain, Wikimedia
Commons. https://commons.wikimedia.org/wiki/File:EB1911_Roulette.jpg
Illustrative: the article speaks of coin tosses, not roulette. The four candles are made up. The picture
does not show the elections.
"""
import pathlib
import sys
import math
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/05/coincidences-in-investment-newsletters"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Roulette wheel, from the Encyclopaedia Britannica, 11th edition, 1911, public domain, via Wikimedia Commons, changed."
ALT = "A roulette wheel with a yellow disc showing a share price that rises four times in a row."
WORK = tl.CACHE / "coincidences-in-investment-newsletters"


# the wheel's width and centre; the yellow disc's centre and radius (101 px of the plate is the wheel's middle)
LAYOUT = {"square": (55, (32, 32), (32, 32), 101 * 55 / 480),
          "wide": (33, (18.2, 18), (49.4, 18), 12.6)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S, p = tl.U * tl.SS, b.p
    across, (wx, wy), (cx, cy), R = LAYOUT[shape]
    W, H = b.im.size
    im = tl.commons("File:EB1911 Roulette.jpg", WORK, 1280).convert("L")
    k = across * S / 480                                   # the wheel is 480 px across in the plate, its middle at 249, 249.5
    raw = np.asarray(im, np.float32) / 255
    big = im.resize((round(500 * k), round(500 * k)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5 * across / 55))
    page = Image.new("L", (W, H), 255)
    page.paste(big, (round(wx * S - 249 * k), round(wy * S - 249.5 * k)))
    ink = np.clip((.56 - np.asarray(page, np.float32) / 255) / .12, 0, 1)[..., None]
    arr = np.array(p["g"]) * (1 - ink) + np.array(p["m"]) * ink
    # the band of red and black: the plate shows red by fine lines, here it is one flat tone
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot(xx - wx * S, yy - wy * S) / k
    turn = np.degrees(np.arctan2(yy - wy * S, xx - wx * S)) % 360
    light = np.array([np.mean([raw[round(249.5 + q * math.sin(t)), round(249 + q * math.cos(t))] for q in range(126, 190)])
                      for t in np.radians(np.arange(0, 360, .5))])
    light = np.convolve(np.r_[light[-3:], light, light[:3]], np.ones(7) / 7, "valid") > .09
    band = (r > 119) & (r < 194)
    red = band & light[(turn * 2).round().astype(int) % 720]
    arr[band] = p["m"]
    arr[red] = p["s"]
    b.ground(arr.astype(np.uint8))
    # four good years in a row
    b.dot(cx, cy, R + .45, "m"); b.dot(cx, cy, R - .45, "y")
    e = R / (101 * 55 / 480)
    for i in range(4):
        x, y = cx + (i - 1.5) * 4.2 * e, cy - (i - 1.5) * 2.3 * e
        b.box(x - .35 * e, y - 3.2 * e, .7 * e, 6.4 * e, "m")
        b.box(x - 1.4 * e, y - 1.9 * e, 2.8 * e, 3.8 * e, "m")
    return b.image()
