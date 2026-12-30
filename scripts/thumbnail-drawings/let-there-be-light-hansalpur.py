"""The local economic effects of the Maruti Suzuki plant at Hansalpur.

Shows: the plant and the land around it from a satellite, toned to night, with dotted rings running
out from the works to about 4 km.
Yellow: the roofs of the works and the rings nearest to them, fading to white with distance.
Finding: night lights rose sharply around the plant, but the gain was concentrated within about four
kilometres. "Between 2014 and 2023, mean radiance rose by 23.3 nW/cm2/sr in the first kilometre from
the plant, 13.1 in the second, 5.5 in the third, and 2.3 in the fourth" (section "Nighttime lights
show a spillover concentrated within four kilometres").
Picture from: Sentinel-2, 27 December 2026: scene S2A_42QZM_20261227_1_L2A for the square and
S2B_42QZM_20261227_0_L2A for the wide picture. Copernicus Sentinel data, free to use and change, with the credit below.
Checked: OpenStreetMap places the plant at 23.4942 N, 72.0071 E, among the yellow roofs.
Illustrative: this is a daytime picture made dark, so the yellow is roofs, not measured light, and
the fade follows distance, not the radiance figures. Of the six rings only the large white one, at
4 km, is to scale; the inner ones are about 1.3, 1.5, 2.2 and 3.1 km out. The rings are centred on
the middle of all the built-up works, about half a kilometre east of the centre the article measures
from (estimated from the inset of its figure 07-ring-1-supplier-park.png).
The yellow roofs include buildings beside the manufacturing complex, such as the supplier plots;
who owns the block to its east was not verified.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/11/let-there-be-light-hansalpur"
PAPER = "black"
KIND = "real picture"
CREDIT = "Maruti Suzuki plant, Hansalpur, Gujarat, India. Contains modified Copernicus Sentinel data 2026."
ALT = ("The Maruti Suzuki plant at Hansalpur, Gujarat, seen from a satellite and toned to night, its roofs yellow, "
       "with dotted rings that fade from yellow to white about four kilometres out.")
WORK = tl.CACHE / "let-there-be-light-hansalpur"
LON, LAT = 72.013, 23.4949                # the middle of the works, and of the rings


def few(im):
    """A fixed set of tones, all from the paper and yellow, so that the file stays small."""
    p = tl.pal(PAPER)
    cols = [tl.mix(p["g"], p["q"], i / 4) for i in range(4)] + [tl.mix(p["q"], p["s"], i / 6) for i in range(6)] \
        + [tl.mix(p["s"], p["m"], i / 5) for i in range(6)] + [tl.mix(p["g"], p["y"], i / 5) for i in range(1, 6)] \
        + [tl.mix(p["y"], p["m"], i / 4) for i in range(1, 4)]
    pal = Image.new("P", (1, 1))
    pal.putpalette([v for c in cols for v in c] + list(cols[0]) * (256 - len(cols)))
    return im.quantize(palette=pal, dither=Image.NONE).convert("RGB")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    w, h = b.w * tl.SS, b.h * tl.SS
    if shape == "square":                 # 10 km across, the works in the middle
        im = tl.satellite(LON, LAT, 5, WORK, "2025-12-30", "2026-12-30").resize((w, h), Image.LANCZOS)
        cx, cy, km = 32, 32, 6.4          # the works, and a kilometre, in cells
        rings = [(km + 1.6, 40), (km + 2.9, 40), (2 * km + 1.2, 62), (3 * km + 0.6, 84), (4 * km, 104), (4 * km + 1.3, 104)]
    else:                                 # 17.8 km across, centred further east to take in more of the country
        lon = 72.0248
        im = tl.satellite(lon, LAT, 8.9, WORK, "2025-12-30", "2026-12-30")
        (e0, n0), (e1, n1) = tl._utm(lon, LAT, 42), tl._utm(LON, LAT, 42)
        px, py = im.width / 2 + (e1 - e0) / 10, im.height / 2 - (n1 - n0) / 10
        half = im.width * 9 / 16 / 2
        im = im.resize((w, h), Image.LANCZOS, box=(0, py - half, im.width, py + half))
        km = 64 / 17.8
        cx, cy = px / 100 * km, 18
        rings = [(1.25 * km, 24), (1.25 * km + 0.95, 24), (2.19 * km, 38), (3.09 * km, 52), (4 * km, 64), (4 * km + 1, 64)]
    g = tl.soft(tl.lum(im), 1.2)
    base = tl.ramp(np.clip((g - 0.12) / 0.6, 0, 1) ** 1.05,
                   [(0, p["g"]), (0.45, p["q"]), (0.8, tl.mix(p["q"], p["s"], 0.55)), (1, p["s"])])
    a = np.asarray(im, np.float32) / 255
    roof = tl.soft(((g > 0.62) & (a.max(-1) - a.min(-1) < 0.16)).astype(np.float32), 2)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    cell = tl.U * tl.SS
    d = np.hypot(xx - cx * cell, yy - cy * cell) / (km * cell)
    near = np.clip(1 - (d - 1.3) / 2.5, 0, 1)[..., None]
    lit = np.array(p["y"], np.float32) * near + np.array(p["m"], np.float32) * (1 - near)
    b.ground((base * (1 - roof) + lit * roof).astype(np.uint8))
    marks = [(0.3, "y", 0), (0.2, "y", 0.5), (0.2, tl.mix(p["y"], p["m"], 0.35), 0),
             (0.2, tl.mix(p["y"], p["m"], 0.65), 0.5), (0.3, "m", 0), (0.2, "m", 0.5)]
    for (r, n), (dr, k, phase) in zip(rings, marks):
        b.ring(cx, cy, r, n, dr, k, phase)
    return few(b.image())
