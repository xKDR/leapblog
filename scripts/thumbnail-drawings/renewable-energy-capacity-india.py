"""How much renewable energy capacity does India have? A solar park with the disputed share picked out.

Shows     The Pavagada solar park in Karnataka from a satellite: every field of panels is a solid shape
          on the land around it.
Yellow    24.6 per cent of the area of panels in the picture, measured: the share of India's official
          solar capacity that is missing from project records.
Finding   The sources disagree. From the article: "For September 2026, total installed capacity is
          171.1 GW from CEA, 163.3 GW from GRW, and 129.0 GW from CMIE Capex, with rooftop solar"
          added to the last two. (171.1 - 129.0) / 171.1 = 24.6 per cent.
Picture   Sentinel-2 scene S2B_43PGR_20261228_0_L2A, 28 December 2026, Copernicus Sentinel data, free
          to use and change. https://registry.opendata.aws/sentinel-2-l2a-cogs/
Illustrative  The yellow quarter stands for the national gap. Nothing says that those panels, or any at
          Pavagada, are missing from the records. Panels are found from their colour and darkness, so
          the edges are approximate.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2026/12/renewable-energy-capacity-india"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Pavagada solar park, Karnataka, India. Contains modified Copernicus Sentinel data 2026."
ALT = ("A solar park in Karnataka seen from a satellite, its panels in black, "
       "with a quarter of them in yellow.")

WORK = tl.CACHE / "renewable-energy-capacity-india"
CEA, CMIE = 171.1, 129.0                                    # GW of solar, September 2026
# the part of the satellite picture shown (left, top, right, bottom; 10 m a pixel), how far the picture
# reaches from its centre in km, and the position across the drawing left of which panels may be yellow
VIEW = {"square": (8, (0, 140, 1320, 1460), .52), "wide": (12, (0, 654, 2187, 1884), None)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    W, H = b.w * tl.SS, b.h * tl.SS
    km, box, left = VIEW[shape]
    im = tl.satellite(77.45, 14.27, km, WORK, "2025-12-30", "2026-12-30", 5)
    im = im.crop(box).resize((W, H), Image.LANCZOS)
    k = (1320 / (box[2] - box[0])) * W / 3200               # blurs cover the same ground in both shapes
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    warm = (a[..., 0] - a[..., 2]) / np.maximum(a[..., 0], 1 / 255)
    panel = tl.soft(((warm < .30) & (g > .22) & (g < .5)).astype(np.float32), 3 * k) > .5
    small = (round(W / 8 / k), round(H / 8 / k))
    m = Image.fromarray((panel * 255).astype(np.uint8))
    panel &= np.asarray(m.resize(small, Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)) > 80
    base = tl.clean(tl.poster(tl.soft(g, 4 * k), [0.33, 0.47], [p["s"], p["q"], p["g"]]), 13 if k == 1 else 9)
    yy, xx = np.mgrid[0:H, 0:W]
    if left is None:                                        # the same places on the ground as in the square:
        px = W / (box[2] - box[0])                          # its left edge is 400 pixels into this picture
        left = (400 + .52 * 1320) * px / W
        panel &= (xx > 400 * px) & (xx < 1720 * px) & (yy > 36 * px)    # and only the park itself is counted
    base[panel] = p["m"]
    west = panel & (xx < W * left)
    want = 1 - CMIE / CEA
    lo, hi = 0, 2 * H
    while hi - lo > 1:                                      # the line south of which the share is right
        cut = (lo + hi) // 2
        if (west & (yy > cut)).sum() / panel.sum() > want:
            lo = cut
        else:
            hi = cut
    base[west & (yy > hi)] = p["y"]
    b.ground(base)
    return b.image()
