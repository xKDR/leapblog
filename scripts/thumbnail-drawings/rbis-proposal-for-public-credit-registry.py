"""Thumbnail for "RBI's proposal for a Public Credit Registry" (2017-08-02).

Shows: A real card index cabinet, full of drawers, with one drawer pulled out.

Yellow: the cards in the open drawer, the one more registry of who owes what that the Reserve Bank proposes.
The article: "Given that India has a surfeit of credit information entities, the creation of a new PCR in
the RBI is unlikely to help."

The real picture: Can You Believe They Are Giving These Away?, cogdogblog, 2009. CC BY 2.0, Wikimedia
Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:2009-365-155_Can_You_Believe_They_Are_Giving_These_Away%3F_(3597095794).jpg

Illustrative or chosen: The cabinet held a library catalogue in Indianapolis and stands for any register.
The number of drawers is the photograph's. A paper sign on top, a handwritten tab and the floor are left
out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/08/rbis-proposal-for-public-credit-registry"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A library card catalogue with a drawer open. Photograph by cogdogblog, 2009, CC BY 2.0, via Wikimedia Commons, "
          "changed.")
ALT = "A wooden card index cabinet with one long drawer pulled out, its cards yellow."
WORK = tl.CACHE / "rbis-proposal-for-public-credit-registry"
# Outlines on a copy of the photograph 1280 wide.
CABINET = [(0, 560), (1280, 560), (1280, 1645), (1112, 1582), (1085, 1707), (1022, 1707), (1060, 1565), (585, 1312), (352, 1503), (325, 1522),
           (104, 1375), (70, 1200), (100, 1175), (140, 1195), (312, 1092), (0, 962)]
CARDS = [(140, 1196), (615, 893), (808, 968), (800, 1034), (344, 1390), (326, 1330)]
SIDE = [(344, 1392), (799, 1038), (797, 1130), (354, 1500)]

TOP = [(360, 560), (1100, 560), (1100, 660), (700, 660)]
LABEL = [(425, 1070), (480, 1010), (600, 1065), (600, 1085), (505, 1140), (425, 1105)]


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons("File:2009-365-155 Can You Believe They Are Giving These Away? (3597095794).jpg", WORK, 1280)
    x0, y0, w = (45, 590, 1117) if shape == "square" else (0, 828, 1280)
    h = w * b.h / b.w
    W, H = b.w * tl.SS, b.h * tl.SS
    im = im.crop((x0, y0, round(x0 + w), round(y0 + h))).resize((W, H), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 3)
    k = W / w

    def area(pts):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon([((x - x0) * k, (y - y0) * k) for x, y in pts], fill=255)
        return np.asarray(m) > 127

    art = tl.poster(g, (.14, .24, .5), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["g"]))
    art[~area(CABINET)] = p["g"]
    art[area(TOP) & (art == p["g"]).all(-1)] = p["s"]                # a paper sign stood on top
    cards, side = area(CARDS), area(SIDE)
    art[cards] = p["y"]
    art[cards & (g - tl.soft(g, 16) < -.035) & ~area(LABEL)] = p["m"]
    art[side] = p["q"]
    b.ground(tl.clean(art, 9))
    return b.image()
