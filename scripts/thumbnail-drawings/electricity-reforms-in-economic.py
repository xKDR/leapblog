"""Electricity reforms in the economic strategy of Tamil Nadu: the state's lights at night, and a turbine that stalled.

Shows     Lights at night over the south of the peninsula. Tamil Nadu's own lights are picked out. In the empty sea one
          wind turbine stands and the next is only dots.
Yellow    The lights of Tamil Nadu: the economy that depends on the electricity.
Finding   "Electricity investments in Tamil Nadu have faltered, and the lack of electricity availability could hamper
          growth. Tamil Nadu used to be the leader in renewables investments, but these have stalled in recent years."
Picture   NASA Black Marble 2016 (public domain), outline of the state from Natural Earth (public domain), coast from
          Terrain Tiles on AWS (open data). No national boundary is drawn; Sri Lanka is part of the ground.
Illustrative: the turbines stand for investment in renewables. They are not real sites and do not mean offshore wind.
          The lights are of 2016, so they show the economy, not the change since.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/03/electricity-reforms-in-economic"
PAPER = "black"
KIND = "real picture"
CREDIT = ("Tamil Nadu and its neighbours at night. Night lights: NASA Black Marble, 2016. Outline: Natural Earth. "
          "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data.")
ALT = ("Night view from space with the lights of Tamil Nadu in yellow; in the dark sea beside it one wind turbine stands "
       "and a second is only a dotted outline.")
WORK = tl.CACHE / "electricity-reforms-in-economic"


def turbine(a, x, base, H, gone=False):
    """A wind turbine, in units; gone draws it only as dots."""
    R, hub = H * .43, (x, base - H)
    blades = [math.radians(120 * i) for i in range(3)]
    if gone:
        r, gap = H * .02, H * .07
        n = int((H - gap * .9) / gap)
        for i in range(1, n + 1):
            a.dot(x, base - H + H * i / n * .985, r)
        for t in blades:
            for i in range(1, int(R / gap) + 1):
                a.dot(hub[0] + i * gap * math.sin(t), hub[1] - i * gap * math.cos(t), r)
        a.dot(*hub, r * 1.7)
        return
    a.poly([(x - H * .026, base), (x - H * .013, base - H), (x + H * .013, base - H), (x + H * .026, base)])
    for t in blades:
        u, v = (math.sin(t), -math.cos(t)), (math.cos(t), math.sin(t))
        at = lambda d, e: (hub[0] + u[0] * d + v[0] * e, hub[1] + u[1] * d + v[1] * e)
        a.poly([at(0, -H * .012), at(R * .22, -H * .034), at(R, -H * .004), at(R, H * .006), at(0, H * .014)])
    a.dot(*hub, H * .032)


def draw(shape):
    sq = shape == "square"
    b = tl.Board(shape, PAPER)
    p = b.p
    lon, lat, km = (79.95, 10.75, 760) if sq else (80.95, 10.8, 1210)
    v = tl.nightlights(lon, lat, km, shape, WORK)
    a = np.asarray(b.cover(v.im), np.float32) / 255
    g = np.clip((a[..., 0] - .13) / .5, 0, 1) ** .75
    h, w = g.shape
    west, south, east, north = v.box
    m = Image.new("L", (w, h), 0)
    for ring in tl.outline("Tamil Nadu", WORK):
        ImageDraw.Draw(m).polygon([((x - west) / (east - west) * w, (north - y) / (north - south) * h) for x, y in ring], fill=255)
    m = np.asarray(m) > 127
    t = tl.terrain(lon, lat, east - west, shape, WORK)              # the coast, moved onto the lights' projection
    ry = np.array([tl._merc(79, la, t.z)[1] - t.y0 for la in np.linspace(north, south, h)])
    ry = np.clip(ry.round().astype(int), 0, t.el.shape[0] - 1)
    rx = np.clip((np.arange(w) / w * t.el.shape[1]).astype(int), 0, t.el.shape[1] - 1)
    land = tl.soft((t.el[ry][:, rx] > 0).astype(np.float32), 4) > .5
    base = np.zeros((h, w, 3), np.float32)
    base[:] = p["g"]
    base[land] = tl.mix(p["g"], p["q"], .8)
    base[m] = tl.mix(p["q"], p["s"], .35)
    lamp = np.where(m[..., None], np.array(p["y"], np.float32), np.array(p["s"], np.float32))
    g = np.where(m, np.clip(g * 1.5, 0, 1), g * .8)[..., None]
    b.ground((base * (1 - g) + lamp * g).astype(np.uint8))
    s = tl.drawing_tools().Scene(shape, PAPER)
    s.im, s.d = b.im, b.d
    xs, foot, H, ground = ((1060, 1395), 770, 410, (960, 1500)) if sq else ((1040, 1410), 740, 430, (940, 1510))
    for i, x in enumerate(xs):
        turbine(s, x, foot, H, i > 0)
    s.d.rectangle([ground[0] * 2, foot * 2, ground[1] * 2, (foot + 18) * 2], fill=p["m"])
    return s.image()
