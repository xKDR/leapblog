"""The geography of firms and firm formation in India (1 March 2019).

Shows   The real hills and coasts of the region, with no national border. The states that led in new firms each
        carry a works. A black tile at Kolkata, with a pale works on it, marks West Bengal.
Yellow  Haryana, Maharashtra, Karnataka, Andhra Pradesh and Tamil Nadu.
Finding "Five states dominate: Haryana, Maharashtra, Karnataka, Andhra Pradesh and Tamil Nadu." West Bengal, high in
        the stock of firms ("where there are many ancient firms"), "has a very low density of new firms".
Picture Terrain: Mapzen terrain tiles, from NASA SRTM and other open data (open data). State outlines: Natural Earth
        (public domain). No outline of India is drawn.
Limits  Telangana is drawn as part of Andhra Pradesh, as in the article's map. The article also names Delhi, which is
        too small to show. West Bengal is a tile at Kolkata and not its real shape, because its edge is partly the
        national border. The places and sizes of the works are illustrative.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/03/the-geography-of-firms-and-firm"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data. State outlines: Natural Earth."
ALT = "A map with five Indian states in yellow, each carrying a factory, and a black factory tile at Kolkata."

WORK = tl.CACHE / "the-geography-of-firms-and-firm"
NEW = ["Haryana", "Maharashtra", "Karnataka", "Andhra Pradesh", "Telangana", "Tamil Nadu"]
# centre longitude and latitude, degrees wide, relief filter, size of the works and tile against the square
LAYOUT = {"square": (80.6, 20.0, 27.4, 9, 1.0), "wide": (81.0, 19.9, 46.5, 5, .66)}


def works(b, x, base, w, k="m", hole="g"):
    """A works: chimney, saw-tooth roof, windows. w wide, standing on base."""
    u = w / 20
    b.box(x, base - 15 * u, 3.4 * u, 15 * u, k)
    b.box(x - .5 * u, base - 16 * u, 4.4 * u, 1.6 * u, k)
    b.box(x, base - 7 * u, w, 7 * u, k)
    for i in range(3):
        l = x + (4.4 + i * 5.2) * u
        b.poly([(l, base - 6.9 * u), (l + 5.2 * u, base - 11.5 * u), (l + 5.2 * u, base - 6.9 * u)], k)
    for i in range(5):
        b.box(x + (2.2 + i * 3.4) * u, base - 4.6 * u, 2 * u, 2 * u, hole)


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    lon0, lat0, wide, rf, f = LAYOUT[shape]
    t = tl.terrain(lon0, lat0, wide, shape, WORK)
    el = b.fit(t.el)
    land = el > 0
    rel = b.fit(t.relief(rf))
    out = np.zeros(el.shape + (3,), np.uint8)
    out[:] = p["g"]
    out[land] = p["q"]
    out[land & (tl.soft(np.clip(rel / 900, 0, 1), 5) > .5)] = p["s"]
    b.ground(tl.clean(out, 9))
    for name in NEW:
        for ring in tl.outline(name, WORK):
            pts = [t.to(*q) for q in ring]
            if len(pts) > 30:
                b.line(pts + pts[:1], .55 * max(f, .8), "g")
    for name in NEW:
        for ring in tl.outline(name, WORK):
            pts = [t.to(*q) for q in ring]
            if len(pts) > 12:
                b.poly(pts, "y")
    for name in ("Haryana", "Maharashtra", "Karnataka", "Tamil Nadu"):          # lines between the states
        for ring in tl.outline(name, WORK):
            if len(ring) > 30:
                pts = [t.to(*q) for q in ring]
                b.line(pts + pts[:1], .3 * max(f, .8), "g")
    for lon, lat, w in ((75.9, 19.0, 5.6), (75.75, 15.75, 4.0), (79.35, 16.9, 5.4), (78.4, 10.75, 3.8), (76.35, 28.9, 3.2)):
        x, y = t.to(lon, lat)
        w *= f
        works(b, x - w / 2, y + w * .3, w, "m", "y")
    x, y = t.to(88.36, 22.57)                             # West Bengal: a tile at Kolkata, never the state's outline
    b.box(x - 4.1 * f, y - 4.1 * f, 8.2 * f, 8.2 * f, "g"); b.box(x - 3.7 * f, y - 3.7 * f, 7.4 * f, 7.4 * f, "m")
    works(b, x - 2.6 * f, y + 2.05 * f, 5.4 * f, "g", "m")
    return b.image()
