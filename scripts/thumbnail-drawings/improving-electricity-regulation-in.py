"""Improving electricity regulation in Tamil Nadu: a price tag on the state's real grid, changed four times in 22 years.

Shows     Tamil Nadu and its real power lines of 220 kV and above, with a price tag joined to them. Below is a row of 22
          squares, one for each year from 2003 to 2024.
Yellow    The tariff, and the four years in which it was revised.
Finding   "the state of Tamil Nadu has also revised tariffs only four times since the Electricity Act was enacted in
          2003."
Picture   Power lines from OpenStreetMap (ODbL), coast from Terrain Tiles on AWS (open data), outline of the state from
          Natural Earth (public domain). No national boundary is drawn; Sri Lanka is part of the ground.
Illustrative: the places of the four yellow years in the row. The article gives the count and names only one of the
          revisions, that of 2017. The point where the tag joins the grid means nothing.
"""
import json
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/02/improving-electricity-regulation-in"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The high-voltage grid of Tamil Nadu. Power lines: OpenStreetMap contributors. Terrain: Mapzen terrain tiles, "
          "from NASA SRTM and other open data. Outline: Natural Earth.")
ALT = ("Map of Tamil Nadu's power lines with a yellow price tag marked with a lightning bolt, over a row of 22 squares of "
       "which four are yellow.")
WORK = tl.CACHE / "improving-electricity-regulation-in"
REVISED = {7, 10, 14, 19}                       # 14 is 2017, which the article names; the other three are illustrative


def grid_lines(kv):
    """Lines of `kv` kilovolts and above. The shared file, fetched for 400 kV, holds every voltage."""
    box = (68, 7.5, 90, 14.5)
    tl.powerlines(*box)
    f = tl.SHARED / "osm" / "power-{:.2f}-{:.2f}-{:.2f}-{:.2f}-400.json".format(*box)
    tl.note(WORK, {"key": "powerlines", "kind": "powerlines", "what": f"power lines of {kv} kV and above in Tamil Nadu",
                   "from": "OpenStreetMap, through the Overpass API", "url": "https://www.openstreetmap.org/copyright",
                   "licence": "ODbL", "credit": "Power lines: OpenStreetMap contributors."})
    out = []
    for e in json.loads(f.read_text())["elements"]:
        tags = e.get("tags", {})
        nums = [int(n) for n in re.findall(r"[0-9]+", tags.get("voltage", ""))]
        if e["type"] == "way" and tags.get("power") == "line" and nums and max(nums) >= kv * 1000 and "geometry" in e:
            out.append((max(nums) / 1000, [(q["lon"], q["lat"]) for q in e["geometry"]]))
    return out


def tag(b, x, y, z=1.0):
    """The price tag, 12 x 19 cells before scaling, with a lightning mark."""
    at = lambda pts: [(x + p * z, y + q * z) for p, q in pts]
    b.poly(at([(3, 0), (9, 0), (12, 4), (12, 19), (0, 19), (0, 4)]), "m")
    b.poly(at([(3.5, 1), (8.5, 1), (11, 4.3), (11, 18), (1, 18), (1, 4.3)]), "y")
    b.dot(x + 6 * z, y + 3.4 * z, .9 * z, "m")
    bolt = [(3.4, 0), (0, 5.6), (2.6, 5.6), (1.8, 10), (6, 3.9), (3.3, 3.9), (5, 0)]
    b.poly(at([(2.7 + p * 1.1, 5.8 + q * 1.1) for p, q in bolt]), "m")


def draw(shape):
    sq = shape == "square"
    b = tl.Board(shape, PAPER)
    p = b.p
    t = tl.terrain(78.55, 10.45, 7.0, shape, WORK) if sq else tl.terrain(79.6, 10.42, 13.2, shape, WORK)
    el = b.fit(t.el)
    inside = b.fit(t.mask(tl.outline("Tamil Nadu", WORK)).astype(np.float32)) > .5
    base = np.zeros(el.shape + (3,), np.uint8)
    base[:] = p["g"]; base[el > 1] = p["q"]; base[inside] = p["s"]
    over = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(over)
    thick, thin = (22, 12) if sq else (15, 8)
    for kv, pts in grid_lines(220):
        q = [t.to(*c) for c in pts]
        d.line([(x * 50, y * 50) for x, y in q], fill=255, width=thick if kv >= 400 else thin, joint="curve")
    ink = np.asarray(over) > 127
    base[ink & inside] = p["m"]
    base[ink & ~inside & (el > 1)] = p["s"]
    b.ground(base)
    x0, y0, step, w = (5.5, 57, 2.45, 1.6) if sq else (3.8, 31.6, 2.6, 1.75)
    for i in range(22):
        b.box(x0 + i * step - .3, y0 - .3, w + .6, 3.6, "g")
        b.box(x0 + i * step, y0, w, 3, "y" if i in REVISED else "m")
    if sq:
        b.line([(36, 21), (49.5, 21)], .7, "m")
        tag(b, 48.5, 13)
    else:
        x, y = t.to(78.99, 11.65)
        b.line([(x, y), (47, y)], .7, "m")
        tag(b, 46, 3.2, 1.25)
    return b.image()
