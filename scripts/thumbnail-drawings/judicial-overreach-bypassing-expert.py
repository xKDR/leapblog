"""Judicial overreach: Telangana's grid, a court in the middle of it, and seven files in eight gone to that court.

Shows     Telangana with its real power lines of 220 kV and above, and a court where the High Court is, at Hyderabad.
          Beside them are eight electricity case files.
Yellow    The High Court, and the seven files in every eight that went to it. The black file went to the tribunal.
Finding   "In 2021-22, only 12 appeals from the Telangana State Electricity Regulatory Commission (TSERC) were filed before
          the Appellate Tribunal for Electricity (APTEL), while 85 appeals were filed before the Telangana High Court".
Rounded   Seven in eight: 85 of 97 is 88 per cent.
Picture   Power lines from OpenStreetMap (ODbL), outline of the state from Natural Earth (public domain). No other
          boundary is drawn.
Illustrative: the court is a sign, not the real building, and is far larger than its place on the map.
Checked   OpenStreetMap places the High Court of Telangana at 17.369 N, 78.472 E; the sign is centred there to within
          about a kilometre.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2024/12/judicial-overreach-bypassing-expert"
PAPER = "sage"
KIND = "real picture"
CREDIT = "The high-voltage grid of Telangana. Power lines: OpenStreetMap contributors. Outline: Natural Earth."
ALT = ("Map of Telangana's power lines with a yellow courthouse at Hyderabad and eight electricity case files, seven yellow "
       "and one black.")
WORK = tl.CACHE / "judicial-overreach-bypassing-expert"
HIGH_COURT = (78.47, 17.38)


def court(b, x, y, w, h):
    """A court front seen flat: stepped pediment, lintel, four columns, two steps."""
    u = h / 20
    for i in range(6):
        half = w / 2 * (i + 1) / 6 * 0.94
        b.box(x + w / 2 - half, y + i * u, 2 * half, u * 1.02)
    b.box(x + w * 0.03, y + 6.6 * u, w * 0.94, 1.6 * u)
    cw = w * 0.86 / 6.4
    for i in range(4):
        b.box(x + w * 0.07 + i * cw * 1.8, y + 8.8 * u, cw, 7.4 * u)
    b.box(x + w * 0.03, y + 16.8 * u, w * 0.94, 1.3 * u)
    b.box(x, y + 18.6 * u, w, 1.4 * u)


def folder(b, x, y, w, h, k, mark):
    """A case file with a lightning mark."""
    b.box(x, y, w * 0.45, 1.4, k)
    b.box(x, y + 1, w, h - 1, k)
    bx, by, s = x + w / 2 - h * 0.3, y + 1 + (h - 1) * 0.16, h * 0.6
    b.poly([(bx + .62 * s, by), (bx + .1 * s, by + .58 * s), (bx + .45 * s, by + .58 * s), (bx + .32 * s, by + s),
            (bx + .9 * s, by + .4 * s), (bx + .55 * s, by + .4 * s)], mark)


def draw(shape):
    sq = shape == "square"
    b = tl.Board(shape, PAPER)
    p = b.p
    if sq:
        v, k = tl.View(*tl._window(79.52, 17.42, 585, shape), shape), 1
        grid = tl.powerlines(*tl._window(79.3, 17.85, 560, "square"), shape, WORK, 220)
    else:                                       # the wide window reaches further, so it needs the larger shared file
        v, k = tl.View(*tl._window(81.0, 17.87, 933, shape), shape), .72
        grid = tl.powerlines(69.29, 13.81, 85.71, 29.19, shape, WORK)
        grid.lines = all_lines()
    m = Image.new("L", b.im.size, 0)
    for ring in tl.outline("Telangana", WORK):
        ImageDraw.Draw(m).polygon([(x * 50, y * 50) for x, y in (v.to(*q) for q in ring)], fill=255)
    m = np.asarray(m) > 127
    west, south, east, north = v.box
    out = []
    for inside in (False, True):
        c = tl.Board(shape, PAPER)
        c.ground(np.full(m.shape + (3,), p["s"] if inside else p["g"], np.uint8))
        for kv, pts in sorted(grid.lines):
            if any(west < q[0] < east and south < q[1] < north for q in pts):
                c.line([v.to(*q) for q in pts], (.5 if kv >= 400 else .32) * k, "m" if inside else "q")
        out.append(np.asarray(c.im))
    b.ground(np.where(m[..., None], out[1], out[0]))
    x, y = v.to(*HIGH_COURT)
    z = 1 if sq else .8
    b.box(x - 7.4 * z, y - 7.6 * z, 14.8 * z, 14.8 * z, "g")
    b.box(x - 6.7 * z, y - 6.9 * z, 13.4 * z, 13.4 * z, "y")
    court(b, x - 5.2 * z, y - 5.2 * z, 10.4 * z, 10 * z)
    if sq:
        b.box(0, 51.5, 64, 12.5, "g")
        places, w, h = [(5.2 + i * 6.85, 54) for i in range(8)], 5.6, 5.4
    else:
        b.box(39.8, 0, 24.2, 36, "g")
        places, w, h = [(42 + i % 2 * 10.4, 2.4 + i // 2 * 8.2) for i in range(8)], 8.6, 6.6
    for i, (fx, fy) in enumerate(places):
        folder(b, fx, fy, w, h, "y" if i < 7 else "m", "m" if i < 7 else "g")
    return b.image()


def all_lines():
    """Every line of 220 kV and above in the shared file for the middle of India (fetched for 400 kV, it holds them all)."""
    import json
    import re
    out = []
    f = tl.SHARED / "osm" / "power-69.29-13.81-85.71-29.19-400.json"
    for e in json.loads(f.read_text())["elements"]:
        tags = e.get("tags", {})
        nums = [int(n) for n in re.findall(r"\d+", tags.get("voltage", ""))]
        if e["type"] == "way" and tags.get("power") == "line" and nums and max(nums) >= 220000 and "geometry" in e:
            out.append((max(nums) / 1000, [(q["lon"], q["lat"]) for q in e["geometry"]]))
    return out
