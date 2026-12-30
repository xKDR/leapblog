"""A narrow path for India and China: one way through the mountain wall.

Shows     The real Himalaya, from the Ganga plain to the Tibetan plateau. The steep ground of the
          mountain front is black, found from how far the land rises and falls. Three dotted routes
          stop at it, and one narrow path goes through to the other side.
Yellow    The path that goes through: the narrow channel for Chinese capital that the article proposes.
Finding   India can take Chinese capital for its infrastructure through one tightly controlled channel.
          From the article: "We argue in favour of a highly constrained, de-risked channel for Chinese
          capital into Indian infrastructure."
Picture   Heights from Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM; open data.
          https://registry.opendata.aws/terrain-tiles/
          No border of any country is drawn.
Illustrative  The yellow path and the three dotted routes are ideas. They follow no real road or pass,
          their number means nothing beyond "many stop, one goes through", and the path marks no
          place for a crossing. The article's three locks are not shown.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2025/09/a-narrow-path-for-india-and-china-de-8"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The Himalaya between the Ganga plain and Tibet. "
          "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data.")
ALT = ("A terrain map of the Himalaya as a black wall: three dotted routes stop at it "
       "and one narrow yellow path goes through.")

WORK = tl.CACHE / "a-narrow-path-for-india-and-china-de-8"
# (lon, lat): where each dotted route starts and where it is stopped. In the wide picture two of them
# stop a cell lower, so that their black bars stand clear of the black mountains.
STOPPED = {"square": (((81.0, 26.75), (81.0, 28.75)), ((84.9, 26.4), (84.9, 27.75)), ((91.7, 25.9), (91.7, 27.05))),
           "wide": (((81.0, 26.75), (81.0, 28.65)), ((84.9, 26.2), (84.9, 27.3)), ((91.7, 25.6), (91.7, 26.6)))}
PATH = [(88.4, 26.2), (88.4, 27.75), (88.85, 27.75), (88.85, 28.75), (89.3, 28.75), (89.3, 30.05), (90.4, 30.05), (90.4, 31.0)]


def land(shape):
    """The heights, at about 91 values to a degree in both shapes, so that "steep" means the same in both."""
    if shape == "wide":                                      # more of the range to the west and the east
        return tl.terrain(86.3, 29.1, 18, "wide", WORK)
    t = tl.terrain(86.2, 29.85, 14, "square", WORK)
    h, w = (n // 2 * 2 for n in t.el.shape)
    el = t.el[:h, :w].reshape(h // 2, 2, w // 2, 2).mean((1, 3))
    return tl.Terrain(el, t.z - 1, t.x0 / 2, t.y0 / 2, "square")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    t = land(shape)
    E, R = b.fit(t.el), b.fit(t.relief(11))
    base = np.zeros(E.shape + (3,), np.uint8)
    base[:] = p["g"]
    base[E > 500] = p["q"]
    base[E > 3600] = p["s"]
    base[(R > 1100) & (E > 500)] = tl.mix(p["s"], p["m"], 0.45)
    base[(R > 1900) & (E > 900)] = p["m"]
    b.ground(tl.clean(base, 9))
    for a, c in STOPPED[shape]:
        (_, ay), (cx, cy) = (tuple(map(round, t.to(*q))) for q in (a, c))
        for y in range(cy + 2, ay + 1, 2):
            b.box(cx, y)
        b.box(cx - 1, cy - 1, 3, 1)
    pts = [tuple(map(round, t.to(*q))) for q in PATH]
    for pad, k in ((0.35, "g"), (0, "y")):
        for a, c in zip(pts, pts[1:]):
            xa, xb = sorted((a[0], c[0]))
            ya, yb = sorted((a[1], c[1]))
            b.box(xa - pad, ya - pad, xb - xa + 1 + 2 * pad, yb - ya + 1 + 2 * pad, k)
    for x, y in (pts[0], pts[-1]):
        b.box(x - 1.4, y - 1.4, 3.8, 3.8, "g")
        b.box(x - 1, y - 1, 3, 3)
        b.box(x, y, 1, 1, "y")
    return b.image()
