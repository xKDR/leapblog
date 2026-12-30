"""Thumbnail for "Why and when governments should lease land" (2026-12-24).

Shows: the solar park at Pavagada, Karnataka, from above, with its panels in black, and a block of
28 squares in the corner.

Yellow: the 28 squares, one for each year of the lease. The article: "the Karnataka Solar Power
Development Corporation Limited (KSPDCL) leased 12,709 acres of land from landowners for a period of
28 years", and "The land can revert to its owners when the project ends." The finding: a government
that needs land for a time can lease it, and ownership stays with the landowner.

The real picture: Sentinel-2, 28 December 2026, 10 m a pixel, scene S2B_43PGR_20261228_0_L2A, Copernicus
Sentinel data, free to use and change, through https://registry.opendata.aws/sentinel-2-l2a-cogs/
The place was checked: OpenStreetMap puts Pavagada Solar Park at 14.2365 N, 77.4207 E.

Not verified: the black areas are found by the colour of the ground, so they are only roughly
the panels, and some panels are missed. They are not the boundary of the leased land, and a neighbouring plant
outside the lease could be among them.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/12/why-and-when-governments-should-lease-land"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Pavagada solar park, Karnataka. Contains modified Copernicus Sentinel data 2026."
ALT = "The Pavagada solar park in Karnataka seen from above, its panels in black, with 28 yellow squares in the corner for the 28 years of the lease."

WORK = tl.CACHE / "why-and-when-governments-should-lease-land"
DATES = {"start": "2025-12-30", "end": "2026-12-30"}     # fixed, so that a redraw finds the same scene

# half the width fetched in km, the window shown (left, top, width, in 10 m pixels), and the squares' corner in cells
LAYOUT = {"square": (8, 200, 10, 1360, 3, 47.5),
          "wide": (14, 0, 540, 2400, 3, 21.7)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    half, left, top, width, gx, gy = LAYOUT[shape]
    size = (b.w * tl.SS, b.h * tl.SS)
    k = 1360 / width                                     # blurs and cleaning keep the same size on the ground
    im = tl.satellite(77.42, 14.25, half, WORK, **DATES)
    im = im.crop((left, top, left + width, top + round(width * b.h / b.w))).resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    blue = tl.soft(np.clip(a[..., 2] - a[..., 0] + .5, 0, 1), 5 * k)
    green = tl.soft(np.clip(a[..., 1] - a[..., 0] + .5, 0, 1), 5 * k)
    base = tl.poster(tl.soft(tl.lum(im), 14 * k), [0.36], [p["q"], p["g"]])
    panel = (blue > 0.40) & (green < .53)
    small = Image.fromarray(panel).convert("L").resize((size[0] // 8, size[1] // 8), Image.BOX)
    dense = np.asarray(small.filter(ImageFilter.GaussianBlur(9 * k)).resize(size, Image.BICUBIC), np.float32) / 255 > .22
    base[panel & dense] = p["m"]
    b.ground(tl.clean(base, 9 if shape == "square" else 5))
    for i in range(28):
        x, y = gx + i % 7 * 3, gy + i // 7 * 3
        b.box(x - .4, y - .4, 3.2, 3.2, "g")
        b.box(x, y, 2.3, 2.3, "y")
    return b.image()
