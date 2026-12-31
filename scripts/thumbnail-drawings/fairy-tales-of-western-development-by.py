"""Fairy Tales of Western Development, by Yuen Yuen Ang: a review.

Shows: the disguised queen offering the apple to Snow White at her window, on an old German
postcard. The editor asked for an old fairy-tale illustration of this scene and chose this one.
Yellow: none added. The picture keeps the colours it was printed in, a little lighter and warmer.
Finding: the essay's title calls the usual history of Western development a fairy tale. "Ang
argues that this account gives an incomplete, sanitised history of Western development."
(index.qmd, "Introduction")
Picture from: "Schneewittchen", postcard after a watercolour by Otto Kubel (1868 to 1951),
Farbenphotographische Gesellschaft, Stuttgart, Serie 147, Nr. 3860, 1922 or earlier. The Jack Zipes
Historic Fairy Tale Postcard Collection, MCAD Library, CC BY 2.0, via Wikimedia Commons:
https://commons.wikimedia.org/wiki/File:Snow_White_and_the_Seven_Dwarfs_-_53078643357_-_Jack_Zipes_Historic_Fairy_Tale_Postcard_Collection_-_Kubel,_Otto_(German,_1868-1951).jpg
Changed: cropped, enlarged, its grain faintly smoothed, and made a little lighter and warmer.
The copy on Commons is only 674 x 1024, so the picture is a little soft at full size.
Illustrative: the review does not mention Snow White; the tale stands for fairy tales.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/10/fairy-tales-of-western-development-by"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Snow White, postcard by Otto Kubel, 1922 or earlier. The Jack Zipes Historic Fairy Tale Postcard Collection, "
          "MCAD Library, CC BY 2.0, via Wikimedia Commons, changed.")
ALT = ("An old colour postcard of the disguised queen, in a yellow headscarf, offering an apple to Snow White, who leans "
       "at her window behind a box of red flowers.")

WORK = tl.CACHE / "fairy-tales-of-western-development-by"
FILE = ("File:Snow White and the Seven Dwarfs - 53078643357 - Jack Zipes Historic Fairy Tale Postcard Collection - "
        "Kubel, Otto (German, 1868-1951).jpg")
# The part of the postcard each shape shows (left, top, right, bottom), in its own pixels (674 x 1024)
PART = {"square": (104, 226, 470, 592), "wide": (40, 222, 584, 528)}
LIFT = 0.72                                                     # below 1 lightens the dark and middle tones
WARM = (1.02, 1.0, 0.98)                                        # red, green, blue
MUTE = 0.88                                                     # the lift makes the reds hot; this calms them


def draw(shape):
    b = tl.Board(shape, PAPER)
    im = tl.commons(FILE, WORK)
    x0, y0, x1, y1 = PART[shape]
    im = im.resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS, box=PART[shape])    # enlarged in two steps
    im = im.filter(ImageFilter.GaussianBlur(1.1))                                     # the grain, faintly smoothed
    im = im.resize((b.w, b.h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(4, 50, 3))
    a = np.asarray(im, np.float32) / 255
    g = a @ np.array([.299, .587, .114], np.float32)
    a = a * (np.maximum(g, .004) ** (LIFT - 1))[..., None].clip(1, 2.6) * np.array(WARM, np.float32)
    g = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    a = g + (a - g) * MUTE
    b.ground(Image.fromarray((a.clip(0, 1) * 255).round().astype(np.uint8)).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS))
    return b.image()
