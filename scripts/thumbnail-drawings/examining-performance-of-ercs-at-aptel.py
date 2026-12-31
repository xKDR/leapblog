"""Examining the performance of ERCs at APTEL: two states on the real grid, each with a route to the tribunal.

Shows     The real high-voltage grid (400 kV and above) over the peninsula. Maharashtra and Karnataka are picked out,
          and a dotted route runs from each to a courthouse, which stands for the Appellate Tribunal for Electricity.
Yellow    Maharashtra and Karnataka.
Finding   "Between the ERCs under study, Maharashtra followed by Karnataka, contribute to the most litigation at
          APTEL". Table 4 gives them 246 and 171 of the 919 appeals, 417 in all, or 45 per cent.
Picture   Power lines from OpenStreetMap (ODbL), coast from Terrain Tiles on AWS (open data), outlines of the two
          states from Natural Earth (public domain). No national boundary is drawn.
Illustrative: the courthouse is a sign standing in the sea, not a place (the tribunal sits in
          New Delhi, which is general knowledge and not in the article), and the two
          routes are ideas.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/07/examining-performance-of-ercs-at-aptel"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The high-voltage grid of peninsular India. Power lines: OpenStreetMap contributors. Terrain: Mapzen terrain "
          "tiles, from NASA SRTM and other open data. Outlines of Maharashtra and Karnataka: Natural Earth.")
ALT = ("Map of the power lines of peninsular India with Maharashtra and Karnataka in yellow, each joined by a dotted "
       "route to a small black courthouse.")
WORK = tl.CACHE / "examining-performance-of-ercs-at-aptel"
STATES = ("Maharashtra", "Karnataka")
BOXES = ((67, 19, 69.29, 29.19), (68, 7.5, 90, 14.5), (69.29, 13.81, 85.71, 29.19), (85.71, 14.5, 91, 29.19))


def court(b, cx, y, w, h, colw):
    """A courthouse front with four columns and two steps."""
    half, rh = w / 2, h * .28
    rows = max(4, round(rh))
    step = rh / rows
    for j in range(rows):
        r = round((1 + (half - 2) * j / (rows - 1)) / step) * step
        b.box(cx - r, y + j * step, 2 * r, step)
    b.box(cx - half + .5, y + rh + h * .02, w - 1, h * .07)
    top, sh = y + h * .41, h * .06
    foot = y + h - 2 * sh - .4
    x0, x1 = cx - half + 2, cx + half - 2
    for i in range(4):
        b.box(x0 + (x1 - x0 - colw) * i / 3, top, colw, foot - top - h * .02)
    for i in range(2):
        b.box(cx - half + (1 - i) * .8, foot + i * (sh + .4), w - (1 - i) * 1.6, sh)


def draw(shape):
    sq = shape == "square"
    b = tl.Board(shape, PAPER)
    p = b.p
    t = tl.terrain(77, 17, 14, work=WORK) if sq else tl.terrain(76, 16.9, 23.5, shape, WORK)
    k = 1 if sq else .8                                             # the wide map is at a smaller scale
    el = b.fit(t.el)
    rings = {s: tl.outline(s, WORK) for s in STATES}
    m = np.zeros(el.shape, bool)
    for s in STATES:
        m |= b.fit(t.mask(rings[s]).astype(np.float32)) > .5
    base = np.zeros(el.shape + (3,), np.uint8)
    base[:] = p["g"]
    base[el > 0] = p["q"]
    base[m] = p["y"]
    b.ground(base)
    ink = tl.Board(shape, PAPER)
    ink.im.paste(b.im)
    for box in BOXES:
        for _, pts in tl.powerlines(*box, work=WORK).lines:
            q = [t.to(*c) for c in pts]
            b.line(q, .2 * k, "s")
            ink.line(q, .28 * k, "m")
    b.ground(np.where(m[..., None], np.asarray(ink.im), np.asarray(b.im)))
    for s in STATES:
        for ring in rings[s]:
            b.line([t.to(*q) for q in ring], .3 * k, "g")
    if sq:
        court(b, 10.5, 42, 15, 13.5, 1.5)
        b.curve((14.2, 29.5), (8.5, 31), (8.8, 40), "m", 1, 2)
        b.curve((20, 44), (18, 41), (13.5, 41.2), "m", 1, 2)
    else:
        court(b, 10.5, 16, 17, 15, 1.7)
        b.curve((22.9, 11), (12.5, 7.5), (10.5, 14), "m", 1, 2)
        b.curve((26.6, 26), (23.5, 22), (19.6, 20), "m", 1, 2)
    return b.image()
