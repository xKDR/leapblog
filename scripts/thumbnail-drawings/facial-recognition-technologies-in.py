"""Thumbnail for "Facial recognition technologies in India: Why we should be concerned" (2020-01-03).

Shows: a real statue of Justice, blindfolded, holding up her scales. Her head is in the frame of a
face scan, with measuring points joined by thin lines on her face.

Yellow: the scan, which is the frame and the points. The article says that the draft data protection
bill "can be regarded as effectively strengthening rather than checking the use of FRTs by the state",
so the law itself is drawn under the scan.

The real picture: "Justice-2060093 1920", photograph by Sang Hyun Cho, 2017, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Justice-2060093_1920.jpg

Illustrative: the statue stands for the law and is not in the article. The file does not say where it
stands or who made it, and it is not said to be in India. The measuring points are placed by eye and are
not the output of any real system; their number means nothing. The chains of the scales are too thin for
flat tones, so they are drawn again over the real ones.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/01/facial-recognition-technologies-in"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Statue of Justice. Photograph by Sang Hyun Cho, 2017, CC0, via Wikimedia Commons, changed."
ALT = "A blindfolded statue of Justice holding up her scales, with the yellow frame and measuring points of a face scan on her head."

WORK = tl.CACHE / "facial-recognition-technologies-in"

# All positions are in pixels of the photograph, 1920 x 1280, less (680, 60).
CHAINS = (((409, 207), ((338, 299), (406, 286), (498, 322))), ((721, 236), ((653, 327), (720, 309), (815, 341))))
FACE = {"jaw": [(219, 585), (222, 622), (240, 652), (268, 668), (303, 662), (330, 632), (343, 594)],
        "fold": [(222, 548), (247, 536), (274, 531), (310, 538), (340, 556)],
        "nose": [(275, 578)], "mouth": [(256, 604), (305, 605)]}
JOINS = [((219, 585), (222, 548)), ((343, 594), (340, 556)), ((274, 531), (275, 578)), ((275, 578), (256, 604)), ((275, 578), (305, 605)),
         ((256, 604), (222, 622)), ((305, 605), (330, 632)), ((256, 604), (268, 668)), ((305, 605), (303, 662))]
HEAD = (148, 462, 418, 726)          # the frame of the scan

# the window of the photograph (left, top, width, height); softening of the sky's edge and of the tones, and the size
# of speck that is cleaned away; width of the chains and of the joins; size of a point and its dark edge; the frame's
# arm, thickness and dark edge
LAYOUT = {"square": ((80, 55, 785, 785), (5, 6, 11), .32, .3, (1, .25), (6.2, 1.7, .4)),
          "wide": ((-146, 70, 1232, 693), (4, 4.5, 11), .24, .22, (.7, .17), (4.3, 1.2, .28))}


def brackets(b, x, y, w, h, arm, t, e):
    """The four corners of a recognition frame, yellow with a dark edge."""
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        cx, cy = x + sx * (w - t), y + sy * (h - t)
        hx, vy = (x if not sx else x + w - arm), (y if not sy else y + h - arm)
        b.box(hx - e, cy - e, arm + 2 * e, t + 2 * e, "m"); b.box(cx - e, vy - e, t + 2 * e, arm + 2 * e, "m")
        b.box(hx, cy, arm, t, "y"); b.box(cx, vy, t, arm, "y")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    (x0, y0, w, h), (edge, tone, speck), chain, join, (pt, rim), (arm, t, e) = LAYOUT[shape]
    dark = tl.mix(p["m"], p["s"], .5)

    # the statue in flat tones on plain paper
    im = tl.commons("File:Justice-2060093 1920.jpg", WORK, None)
    im = im.crop((680 + x0, 60 + y0, 680 + x0 + w, 60 + y0 + h)).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    c = np.asarray(im, np.float32) / 255
    sky = tl.soft(((c[..., 2] - c[..., 0]) > .1).astype(np.float32), edge) > .5
    out = tl.poster(tl.soft(tl.lum(im), tone), (.17, .31, .47, .86), (p["m"], dark, p["s"], p["q"], p["g"]))
    out[sky] = p["g"]
    b.ground(tl.clean(out, speck))

    P = lambda q: ((q[0] - x0) * b.cols / w, (q[1] - y0) * b.cols / w)       # from the photograph to cells
    for hook, ends in CHAINS:
        for q in ends:
            b.line([P(hook), P(q)], chain, dark)

    # the scan: points along the jaw, the blindfold, the nose and the mouth, and the frame round the head
    for v in FACE.values():
        if len(v) > 2:
            b.line([P(q) for q in v], join, "y")
    for u, v in JOINS:
        b.line([P(u), P(v)], join, "y")
    for v in FACE.values():
        for x, y in map(P, v):
            r = pt / 2 + rim
            b.box(x - r, y - r, 2 * r, 2 * r, "m"); b.box(x - pt / 2, y - pt / 2, pt, pt, "y")
    (ax, ay), (bx, by) = P(HEAD[:2]), P(HEAD[2:])
    brackets(b, ax, ay, bx - ax, by - ay, arm, t, e)
    return b.image()
