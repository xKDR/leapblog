"""Powering AI with Reliable Grids and Networks: India's real electricity grid, with a broken link between data centres.

Shows     The real transmission lines of 400 kV and above, lines of 765 kV and above heavier, over the real
          coast. Three racks of servers stand for data centres at Navi Mumbai, Hyderabad and Chennai.
Yellow    The link between the three, in pieces: the supply and the connection that data centres cannot
          count on.
Finding   "Our AI strategy should focus on building on two pillars: dependable power and dependable
          networks." Also: "power supply is not guaranteed", and "In 2024 India accounted for 28% of all
          government ordered shutdowns globally". The 28 per cent is not drawn.
Places    The article names Maharashtra and Tamil Nadu as "the two states at the forefront of the data center
          business", and links to a report on Hyderabad's internet outages. The points inside the states
          (Airoli in Navi Mumbai, Ambattur in Chennai) are our choice; OpenStreetMap gives their positions.
Picture   Power lines from OpenStreetMap (ODbL), through the Overpass API. The coast is the zero line of the
          Terrain Tiles on AWS (NASA SRTM and other open data). No boundary is drawn.
Not data  The yellow route follows real lines where it can, but is the shortest way our code finds between the
          places. It is not a named line, and no real failure happened along it. The gaps are illustrative.
          OpenStreetMap's grid is mapped by volunteers and may miss lines; a few loose scraps that join
          nothing are left out. The frame also holds lines in
          neighbouring countries.
"""
import heapq
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

SLUG = "powering-ai-with-reliable-grids-and"
FOLDER = "2025/09/" + SLUG
PAPER = "black"                                                            # the article is about blackouts
KIND = "real picture"
CREDIT = "Power lines: OpenStreetMap contributors. Coast: Mapzen terrain tiles, from NASA SRTM and other open data."
ALT = ("Map of India's high-voltage electricity grid, with server racks at Navi Mumbai, Hyderabad and Chennai "
       "joined by a broken yellow line.")
WORK = tl.CACHE / SLUG
# The grid is fetched in pieces, because one box for the whole country is too much for the server.
PIECES = (tl._window(77.5, 21.5, 1700, "square"), (68.0, 7.5, 90.0, 14.5), (85.71, 14.5, 91, 29.19),
          (67, 19, 69.29, 29.19))
RACKS = ((72.9994, 19.1585), (78.4611, 17.3888), (80.1640, 13.1056))       # Navi Mumbai, Hyderabad, Chennai


def grid():
    """Every line once, as (kilovolts, points): a line that crosses two pieces comes back in both."""
    lines = {}
    for box in PIECES:
        for kv, pts in tl.powerlines(*box, work=WORK).lines:
            lines[(pts[0], pts[-1], len(pts))] = (kv, pts)
    return list(lines.values())


def joined(lines, cell=.25, least=1.5):
    """The lines without the few loose scraps, under `least` cells long in all, that touch no other line."""
    up = {}

    def top(a):
        while up.setdefault(a, a) != a:
            up[a] = a = up[up[a]]
        return a
    key = lambda q: (round(q[0] / cell), round(q[1] / cell))
    for _, pts in lines:
        for q in pts[1:]:
            up[top(key(q))] = top(key(pts[0]))
    size = {}
    for _, pts in lines:
        lo = size.setdefault(top(key(pts[0])), [1e9, 1e9, -1e9, -1e9])
        for x, y in pts:
            lo[:] = min(lo[0], x), min(lo[1], y), max(lo[2], x), max(lo[3], y)
    big = {k for k, (x0, y0, x1, y1) in size.items() if max(x1 - x0, y1 - y0) >= least}
    return [ln for ln in lines if top(key(ln[1][0])) in big]


def route(b, lines, start, end, n=8):
    """The shortest way from start to end (in cells), keeping to the drawn lines wherever it can."""
    w, h = b.cols * n, b.rows * n
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for _, pts in lines:
        d.line([(x * n, y * n) for x, y in pts], fill=1)
    on = np.asarray(m)
    s, e = (tuple(int(v * n) for v in q) for q in (start, end))
    best, prev, heap = {s: 0}, {}, [(0, s)]
    while heap:
        c, u = heapq.heappop(heap)
        if u == e:
            break
        if c > best[u]:
            continue
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                v = (u[0] + dx, u[1] + dy)
                if v != u and 0 <= v[0] < w and 0 <= v[1] < h:
                    k = c + math.hypot(dx, dy) * (1 if on[v[1], v[0]] else 5)
                    if k < best.get(v, 1e9):
                        best[v], prev[v] = k, u
                        heapq.heappush(heap, (k, v))
    out = [e]
    while out[-1] != s:
        out.append(prev[out[-1]])
    p = np.array(out[::-1], float) / n
    pad = np.vstack([p[:1]] * 6 + [p] + [p[-1:]] * 6)                       # take out the raster's small steps
    return np.stack([np.convolve(pad[:, i], np.ones(13) / 13, "valid") for i in (0, 1)], 1)


def draw(shape, paper=PAPER):
    b = tl.Board(shape, paper)
    p = b.p
    if shape == "square":
        t = tl.terrain(78.75, 17.75, 20.2, shape, WORK)
        rw, unit, gap = 5, 1.75, .5
    else:
        t = tl.terrain(79.0, 17.2, 21.5, shape, WORK)
        rw, unit, gap = 4.5, 1.5, .45
    sea = tl.soft((b.fit(t.el) <= 0).astype(np.float32), 4) > .5
    land = np.empty(sea.shape + (3,), np.uint8)
    land[:], land[sea] = p["g"], p["q"]
    b.ground(land)
    lines = joined([(kv, [t.to(*q) for q in pts]) for kv, pts in grid()])
    for _, pts in lines:
        b.line(pts, .1, "s")
    for _, pts in joined([ln for ln in lines if ln[0] >= 765]):
        b.line(pts, .2, "m")
    at = [t.to(*q) for q in RACKS]
    rh = 3 * unit + 2 * gap
    near = lambda q, more: any(abs(q[0] - x) < rw / 2 + more and abs(q[1] - y) < rh / 2 + more for x, y in at)
    side, cut, off = 1.2, 2.8, 1.95                    # the yellow band; the break in it; from band to loose pixel
    marks = []
    for u, v in zip(at, at[1:]):
        way = [q for q in route(b, lines, u, v) if not near(q, .4 + side / 2)]
        far = np.concatenate([[0], np.cumsum([math.dist(q, r) for q, r in zip(way, way[1:])])])
        where = lambda d: tuple(np.interp(d, far, [q[k] for q in way]) for k in (0, 1))
        end, mid = far[-1], far[-1] / 2
        for x, y in map(where, np.arange(0, end, .1)):                      # clear the ground under the whole link
            b.box(x - side / 2 - .45, y - side / 2 - .45, side + .9, side + .9, "g")
        marks += map(where, (*np.arange(0, mid - cut / 2 - off, .04), mid - cut / 2, mid + cut / 2,
                             *np.arange(mid + cut / 2 + off, end, .04)))
    for x, y in marks:
        b.box(x - side / 2, y - side / 2, side, side, "y")
    for x, y in at:                                                        # a rack: three servers, two lights each
        x, y = x - rw / 2, y - rh / 2
        b.box(x - .4, y - .4, rw + .8, rh + .8, "g")
        for i in range(3):
            top = y + i * (unit + gap)
            b.box(x, top, rw, unit)
            for j in (1, 2):
                b.box(x + rw - j * unit * .75 - .1 * unit, top + unit * .3, unit * .4, unit * .4, "g")
    return b.image()
