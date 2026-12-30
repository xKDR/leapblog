"""The economies of Russia and Ukraine in the war (2025-08-18): a real picture.

Shows   Lights at night over western Russia, with Moscow the largest. The Russian regions in view
        are lifted out of the dark; lights outside Russia, Ukraine's among them, are grey.
Yellow  The lamps of the regions where the growth rate of lights fell by 50 points or more after the
        war began. Their ground is a little lighter too.
Finding "A growth reversal is visible in locations within Russia that are hundreds of kilometres
        inside the Ukraine border." (the article, under its second figure)

Where the regional values come from
        The article prints no table of regional values. They are read here from the colours of its
        second figure, "Difference in pre-war and post-war growth rates", by laying each region's
        outline on the figure and matching its commonest colour to the figure's own colour bar. The
        map in that figure is printed at 80 per cent opacity and the bar is not, so the bar is
        lightened by the same amount first; the colours then match closely. The readings are
        estimates. The nearest to the line in view are Tambov (about -53, yellow) and Ivanovo (about
        -46, not yellow). The cut-off of 50 is ours, not the article's.
        The article's text gives one range, for a different measure: radiance "at the regions of
        Russia near Ukraine contracted by 10-58.8%". That is a fall in the lights themselves, not in
        their growth rate, so it neither confirms nor contradicts the values read off the figure. Yellow
        must not be described as the regions that contracted by that much.

Not in the picture
        The lamps are from 2016, before the war: only the colour carries the finding. Krasnoyarsk, in
        Siberia, and Kabardino-Balkaria, North Ossetia and Chechnya, in the Caucasus, also pass the
        cut-off and are out of view. Crimea and Sevastopol are left out of
        the Russian regions, as they are in the article's figure.

Sources Lights: NASA Black Marble 2016, through NASA GIBS, public domain.
        Outlines of the regions: Natural Earth, public domain.
"""
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2025/08/the-economies-of-russia-and-ukraine-in"
PAPER = "black"
KIND = "real picture"
CREDIT = ("Night lights: NASA Black Marble, 2016. Outlines of Russian regions: Natural Earth. "
          "Western Russia; regions coloured from the article's second figure.")
ALT = ("Lights at night over western Russia, with the lamps of Moscow and other regions where growth in "
       "lights fell most after the war began picked out in yellow.")

WORK = tl.CACHE / "the-economies-of-russia-and-ukraine-in"
FIGURE = tl.ROOT / "posts" / FOLDER / "02-difference-in-pre-war-and-post-war-growth-rates.png"
CUT = -50                                  # points of growth; ours
VIEW = {"square": (45.5, 54.6, 2150), "wide": (49.0, 55.3, 2950)}      # centre and width in km


def regions():
    """(name, outline rings, change in growth rate read off the figure) for each region of Russia."""
    tl.outline("Moskva")                                      # fetches the Natural Earth file if it is not there
    world = json.loads((tl.SHARED / "natural-earth" / "admin-1.geojson").read_text())["features"]
    fig = np.asarray(Image.open(FIGURE).convert("RGB"), np.float32)
    bar = fig[66:682, 1425] * 0.8 + 255 * 0.2                 # +100 at the top, -100 at the bottom; the map's opacity
    # the figure's projection: Albers equal area, parallels 50 and 70 N, centred on 100 E
    r = math.radians
    n = (math.sin(r(50)) + math.sin(r(70))) / 2
    c0 = math.cos(r(50)) ** 2 + 2 * n * math.sin(r(50))
    out = []
    for x in world:
        q = x["properties"]
        if q["iso_a2"] != "RU" and q.get("adm0_a3") != "RUS":
            continue
        if "UA" in (q.get("iso_3166_2") or ""):               # Crimea and Sevastopol
            continue
        g = x["geometry"]
        rings = [c[0] for c in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]])]
        big = max(rings, key=lambda c: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:]))))
        pts = []
        for lon, lat in big:
            rho = 6371 * math.sqrt(c0 - 2 * n * math.sin(r(lat))) / n
            th = n * r((lon if lon > 0 else lon + 360) - 100)
            east, north = rho * math.sin(th), 5912 - rho * math.cos(th)
            pts.append((835 + east * 0.142, 96 + (5000 - north) * 0.1408))
        m = Image.new("L", fig.shape[1::-1], 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        px = fig[np.asarray(m) > 0]
        value = None
        if len(px) >= 5:
            steps = (px // 6).astype(int)
            v, count = np.unique(steps, axis=0, return_counts=True)
            d = np.linalg.norm(bar - px[(steps == v[count.argmax()]).all(1)].mean(0), axis=1)
            if d.min() < 8:                                   # otherwise it is not a colour of the bar: no data
                value = 100 - 200 * d.argmin() / len(bar)
        out.append((q["name"], rings, value))
    return out


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    v = tl.nightlights(*VIEW[shape], shape, WORK)
    lamps = b.cover(v.im).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1.5))
    g = np.clip((np.asarray(lamps, np.float32)[..., 0] / 255 - 0.17) / 0.42, 0, 1) ** 0.6
    size = (b.w * tl.SS, b.h * tl.SS)
    ground, tint = Image.new("RGB", size, p["g"]), Image.new("RGB", size, p["s"])
    dg, dt = ImageDraw.Draw(ground), ImageDraw.Draw(tint)
    cell = tl.U * tl.SS
    near = [([tuple(c * cell for c in v.to(*q)) for q in ring], value is not None and value <= CUT)
            for _, rings, value in regions() for ring in rings if min(q[0] for q in ring) > 0]
    for pts, fell in near:
        dg.polygon(pts, fill=tl.mix(p["q"], p["s"], 0.35) if fell else p["q"])
        dt.polygon(pts, fill=p["y"] if fell else p["m"])
    for pts, _ in near:
        dg.line(pts + pts[:1], fill=p["g"], width=6)
    base, ink = np.asarray(ground, np.float32), np.asarray(tint, np.float32)
    b.ground((base * (1 - g[..., None]) + ink * g[..., None]).astype(np.uint8))
    return b.image()
