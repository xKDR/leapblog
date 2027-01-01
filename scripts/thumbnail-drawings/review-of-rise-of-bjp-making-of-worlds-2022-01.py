"""Review of "The Rise of the BJP" by Bhupender Yadav and Ila Patnaik, by Ajay Shah (20 January 2022).

Shows   An old horn loudspeaker, the sign of a political rally, and the crowd in front of it: one hundred dots.
Yellow  The 37 dots nearest the horn, for the party's 37 per cent of the vote.
Finding "The massive scale of mobilisation activity all around the country helps pull in enough voters who would
        otherwise be non-ideological, to get to the 37% vote share."
Picture "Magnavox M1 loudspeaker", an early radio loudspeaker, from an advertisement in Popular Science Monthly,
        volume 101, number 6, December 1922, page 95, unknown artist, public domain, Wikimedia Commons, File:Magnavox
        horn loudspeaker.png. The maker's name and marks are painted out.
Illustrative  The loudspeaker is an American radio horn, not one used at an Indian rally. The review says that
        rallies with loudspeakers belong to an older age, so the horn stands for mobilisation in general. The order
        of the dots has no meaning beyond the count.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/01/review-of-rise-of-bjp-making-of-worlds"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("A Magnavox horn loudspeaker, from Popular Science Monthly, December 1922, unknown artist, public domain in the "
          "United States, via Wikimedia Commons, changed.")
ALT = "An old horn loudspeaker facing a crowd of one hundred dots, of which the nearest thirty-seven are yellow."

WORK = tl.CACHE / "review-of-rise-of-bjp-making-of-worlds-2022-01"
S = tl.U * tl.SS


def horn(b, tall, left, top):
    """The loudspeaker in flat tones, `tall` cells tall. Returns the middle of its mouth, in cells."""
    p, f = b.p, tall / 51
    tl.commons("File:Magnavox horn loudspeaker.png", WORK)
    im = Image.open(WORK / "sources" / "commons-magnavox-horn-loudspeaker.png").convert("RGBA")      # its ground is clear: lay it on white
    im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("RGB").convert("L")
    d = ImageDraw.Draw(im)
    d.polygon([(200, 515), (290, 480), (352, 482), (356, 545), (310, 582), (206, 572)], fill=40)      # the maker's name and mark
    d.polygon([(200, 980), (240, 980), (285, 1000), (280, 1010), (225, 1008)], fill=40)
    k = tall / 1080
    top -= 32 * k
    w, h = round(im.width * k * S), round(im.height * k * S)
    big = im.resize((w, h), Image.LANCZOS)
    sharp = np.asarray(big.filter(ImageFilter.GaussianBlur(3 * f)), np.float32) / 255
    solid = Image.fromarray(((sharp < .93) * 255).astype(np.uint8))
    pad = Image.new("L", (w + 2, h + 2), 0); pad.paste(solid, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 90)
    m = Image.fromarray(((np.asarray(pad)[1:-1, 1:-1] != 90) * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(9)).filter(ImageFilter.MinFilter(9))
    inside = np.asarray(m, np.float32) / 255                    # blurred inside the machine only, so that its edge stays dark
    spread = np.asarray(Image.fromarray((np.asarray(big, np.float32) * inside).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24 * f)), np.float32)
    g = spread / np.maximum(np.asarray(m.filter(ImageFilter.GaussianBlur(24 * f)), np.float32), 1)
    out = tl.clean(tl.poster(g, (.27, .45), (p["m"], tl.mix(p["m"], p["s"], .4), p["s"])), 13)
    b.im.paste(Image.fromarray(out), (round(left * S), round(top * S)), m)
    b.d = ImageDraw.Draw(b.im)
    return left + 268 * k, top + 330 * k


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":                   # six rows; each row: its distance from the horn, and its dots
        cx, cy = horn(b, 51, 30, 6.5)
        rows, r = [(d, n, 154, 242) for d, n in ((15.2, 10), (18.6, 12), (22, 15), (25.4, 18), (28.8, 21), (32.2, 24))], .8
        near = 3
    else:                                   # the same hundred in more, shorter rows, out to the far side of the frame
        cx, cy = horn(b, 32.4, 44.3, 1.8)
        rows, r, near = wide_rows(cy), .95, NEAR
    for i, (d, n, lo, hi) in enumerate(rows):
        for j in range(n):
            t = math.radians(lo + (hi - lo) * j / (n - 1))
            b.dot(cx + d * math.cos(t), cy - d * math.sin(t), r, "y" if i < near else "m")
    return b.image()


# rows of the wide picture: dots in each, nearest first. 7 + 9 + 10 + 11 = 37, and 100 in all
COUNT = (7, 9, 10, 11, 11, 11, 10, 11, 10, 10)
NEAR = 4


def wide_rows(cy):
    """Each row reaches from near the top of the frame to near the bottom, within the spread of the horn."""
    out = []
    for i, n in enumerate(COUNT):
        d = 10.8 + 3.9 * i
        up = math.degrees(math.asin(min(1, (cy - 2.6) / d)))
        down = math.degrees(math.asin(min(1, (33.4 - cy) / d))) if d > 33.4 - cy else 90
        out.append((d, n, max(180 - up, 154), min(180 + down, 242)))
    return out
