"""MOCK-UP ONLY. Three fuller, purely drawn scene thumbnails (set B), 1600 x 1600.
Uses the classes of scripts/make-thumbnails.py, which is not changed.

  python drawn_b.py OUT_DIR [name ...]
"""
import importlib.util
import math
import pathlib
import sys

import numpy as np
from PIL import Image

REPO = pathlib.Path("/Users/cynicalcyanide/WORK/XKDR/GitHub/leapblog-identity-pass")
spec = importlib.util.spec_from_file_location("mt", REPO / "scripts" / "make-thumbnails.py")
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)
SS, TAU = mt.SS, mt.TAU
U = 25


class Scene(mt.Clean):
    """One canvas for both ways of drawing: clean shapes in units (1600 wide)
    and chunky pixels in cells of 25 units (64 x 64), in any order."""

    def box(self, x, y, w=1, h=1, k="m"):
        self.d.rectangle([x * U * SS, y * U * SS, (x + w) * U * SS - 1, (y + h) * U * SS - 1], fill=self.col(k))

    def path(self, pts, k="m", t=1, step=1):
        done = 0
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = max(abs(c - a), abs(d - b), 1)
            for i in range(n + 1):
                if (done + i) % step == 0:
                    self.box(round(a + (c - a) * i / n + 1e-6), round(b + (d - b) * i / n + 1e-6), t, t, k)
            done += n

    def sprite(self, x, y, rows):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in "msqyg":
                    self.box(x + i, y + j, 1, 1, ch)

    def drect(self, x, y, w, h, k="m", step=2):
        self.path([(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1), (x, y)], k, 1, step)

    def oval(self, cx, cy, rx, ry, k="m"):
        self.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=self.col(k))


# ---------------------------------------------------------------------------
def grids():
    """Powering AI with reliable grids and networks. Three data halls in open
    country. Power comes over the hills from a far station, pylon to pylon,
    to the substation beside the halls; the fibre comes under the road. Each
    feed is whole at both ends and fails in the middle: the span between two
    pylons, and a length of the buried duct, are only loose yellow pixels.
    Beside the halls stand the diesel sets that outages make them keep.
    Where each feed fails is illustrative."""
    a = Scene("square", "beige")
    far = ("g", "q", .55)
    ridge = [22, 22, 21, 21, 20, 20, 19, 19, 19, 20, 20, 21, 22, 22, 23, 23, 23, 22, 22, 21, 21, 20, 19, 19, 18, 18,
             17, 17, 17, 18, 18, 19, 20, 20, 21, 21, 22, 22, 22, 21, 21, 20, 20, 20, 21, 21, 22, 22, 23, 23, 23, 23,
             22, 22, 21, 21, 21, 22, 22, 23, 23, 23, 23, 23]
    for x, top in enumerate(ridge):
        a.box(x, top, 1, 29 - top, far)
    a.box(0, 28, 64, 22, "q")
    for y, x0, w in ((29, 0, 22), (29, 34, 30), (31, 20, 9), (46, 0, 64)):
        a.box(x0, y, w, 1, far)

    # the far power station: two cooling towers, a boiler house, a stack, steam
    def tower(x, base):
        for j, (off, w) in enumerate(((1, 7), (2, 5), (2, 5), (2, 5), (2, 5), (1, 7), (1, 7), (0, 9), (0, 9), (0, 9))):
            a.box(x + off, base - 10 + j, w, 1, "s")
    tower(44, 25)
    tower(54, 26)
    a.box(37, 19, 6, 6, "s")
    a.box(38, 20, 4, 1, "q")
    a.box(40, 9, 1, 10, "s")
    for x, y in ((47, 13), (49, 12), (48, 10), (51, 9), (50, 7), (53, 6), (57, 14), (59, 13), (58, 11), (61, 10),
                 (60, 8), (62, 6), (41, 7), (43, 6), (42, 4), (44, 2), (55, 4), (58, 3), (46, 4)):
        a.box(x, y, 1, 1, "q" if y > 7 else far)

    def pylon(cx, base, top, spread, arms, k="m", waist=None, ties=True):
        """A lattice tower: two legs closing to a mast, ties between them,
        cross-arms each ending in an insulator. Returns the arm ends."""
        waist = waist or top + arms[-1][0] + 4
        for y in range(waist, base + 1):
            off = round(1 + (spread - 1) * (y - waist) / max(1, base - waist))
            a.box(cx - off, y, 1, 1, k)
            a.box(cx + off, y, 1, 1, k)
            if ties and (y - waist) % 6 == 4 and off > 1 and y < base - 1:
                a.box(cx - off, y, 2 * off + 1, 1, k)
        a.box(cx - 1, top + 2, 1, waist - top - 2, k)
        a.box(cx + 1, top + 2, 1, waist - top - 2, k)
        a.box(cx, top, 1, 2, k)
        for y in range(top + 3, waist, 2):
            a.box(cx, y, 1, 1, k)
        ends = []
        for dy, half in arms:
            y = top + 2 + dy
            a.box(cx - half, y, 2 * half + 1, 1, k)
            a.box(cx - half, y + 1, 1, 1, k)
            a.box(cx + half, y + 1, 1, 1, k)
            ends.append((((cx - half) * U + 12, (y + 2) * U), ((cx + half) * U + 12, (y + 2) * U)))
        return ends

    def wire(p, q, sag, k="m", w=7, frm=0.0, upto=1.0):
        pts = []
        for i in range(61):
            t = i / 60
            if frm <= t <= upto:
                pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t + sag * 4 * t * (1 - t)))
        a.line(pts, w, k)
        return pts

    p1 = pylon(31, 30, 11, 3, ((0, 3), (3, 4), (6, 3)), waist=25, ties=False)
    p2 = pylon(15, 34, 2, 5, ((0, 4), (5, 6), (10, 4)), waist=18)
    # far span: whole, from the station to the first pylon
    for i in range(3):
        wire((37 * U, (19 + i) * U + 12), p1[i][1], 10, "s", 6)
    # the span that fails: whole a little way out from each pylon, then nothing
    for i in range(3):
        wire(p1[i][0], p2[i][1], 70, "m", 7, upto=.16)
        wire(p1[i][0], p2[i][1], 70, "m", 7, frm=.86)
    for cx, cy, s in ((25, 10, 2), (23, 13, 1), (27, 13, 1), (22, 9, 1), (24, 16, 2), (21, 14, 1), (27, 17, 1),
                      (22, 19, 2), (25, 21, 1), (20, 18, 1)):
        a.box(cx, cy, s, s, "y")
    # down from the near pylon to the substation gantry
    for i, gx in ((0, 5), (1, 2), (2, 8)):
        wire(p2[i][0], (gx * U + 12, 37 * U), 14, "m", 8)

    # the substation: a gantry, three strings of insulators, two transformers
    a.box(0, 36, 1, 10)
    a.box(10, 36, 1, 10)
    a.box(0, 36, 11, 1)
    for gx in (2, 5, 8):
        a.box(gx, 37, 1, 1)
        a.box(gx, 38, 1, 2, "s")
    for x in (2, 6):
        a.box(x, 42, 3, 4)
        a.box(x + 1, 43, 1, 2, "s")
        a.box(x + 1, 40, 1, 2)
    a.box(5, 44, 1, 1)
    # the feeder into the first hall
    a.box(9, 44, 9, 1)

    # three data halls: each floor a band ending in its light
    for x in (18, 32, 46):
        top = 32
        a.box(x, top, 13, 14)
        a.box(x + 1, top + 1, 11, 12, "g")
        for j in range(4):
            y = top + 2 + j * 3
            a.box(x + 2, y, 6, 2)
            a.box(x + 9, y, 2, 2)
        for cx in (x + 1, x + 5, x + 9):                 # chillers on the roof
            a.box(cx, top - 2, 3, 2, "s")
            a.box(cx + 1, top - 3, 1, 1, "s")
    # the diesel set an unreliable grid makes the halls keep, its exhaust in dots
    a.box(60, 41, 4, 5)
    a.box(61, 42, 3, 1, "g"); a.box(61, 44, 3, 1, "g")
    a.box(61, 37, 1, 4)
    for x, y in ((61, 35), (62, 33), (61, 31), (63, 30), (62, 28)):
        a.box(x, y, 1, 1, "s" if y > 31 else "q")

    # the road
    a.box(0, 47, 64, 3, "s")
    for x in range(1, 64, 6):
        a.box(x, 48, 3, 1, "q")
    a.box(0, 50, 64, 1)

    # under it: the ground in section, and the fibre duct
    soil = ("q", "s", .45)
    a.box(0, 51, 64, 13, soil)
    rng = np.random.default_rng(4)
    for _ in range(40):
        x, y = int(rng.integers(0, 64)), int(rng.integers(52, 64))
        if 54 <= y <= 59:
            continue
        a.box(x, y, 1, 1, "s" if rng.random() < .6 else "q")
    a.box(0, 60, 23, 1, "s")
    a.box(30, 61, 34, 1, "s")
    for x in (5, 55):                                    # manholes
        a.box(x, 50, 3, 1, "g")
        a.box(x, 51, 3, 3)
        a.box(x + 1, 54, 1, 2)
    a.box(0, 56, 18, 2)
    a.box(36, 56, 28, 2)
    a.box(38, 46, 2, 12)                                 # the riser into the middle hall
    a.box(38, 50, 2, 1, "g")
    for x, y, s in ((20, 56, 2), (23, 58, 1), (25, 55, 2), (28, 57, 2), (31, 56, 1), (33, 58, 1), (22, 54, 1),
                    (30, 54, 1)):
        a.box(x, y, s, s, "y")
    return a.image()


# ---------------------------------------------------------------------------
def parks():
    """Financing better public parks. A city park behind its railing: lawns,
    a pond, lamps and benches, old trees, the city beyond. Three things in it
    bring money for upkeep: the licensed kiosk, the bench a donor has paid
    for, and the board at the gate naming whoever has adopted the park."""
    a = Scene("square", "sage")
    rng = np.random.default_rng(11)
    back = [(0, 9, 7), (7, 6, 5), (12, 11, 8), (20, 4, 6), (26, 9, 9), (35, 7, 6), (41, 12, 7), (48, 5, 7),
            (55, 10, 9)]
    for x, top, w in back:
        a.box(x, top, w, 27 - top, "q")
        if w >= 6:
            for wy in range(top + 2, 20, 4):
                for wx in range(x + 1, x + w - 1, 3):
                    a.box(wx, wy, 1, 2, "g")
    for x, top in ((8, 4), (22, 2), (50, 3), (37, 5)):
        a.box(x, top, 2, 2, "q")
        a.box(x, top + 2, 1, 1, "q")
    for x, top, w in [(3, 15, 6), (16, 13, 5), (31, 16, 6), (44, 14, 5), (58, 16, 6)]:
        a.box(x, top, w, 27 - top, "s")
        for wy in range(top + 2, 22, 3):
            a.box(x + 1, wy, w - 2, 1, "q")
    a.box(0, 26, 64, 38, "q")
    for i in range(34):                                  # the back line of trees
        a.dot(-20 + i * 50 + rng.uniform(-10, 10), 668 + rng.uniform(-22, 22), rng.uniform(34, 56), "s")
    # paths, pale, from the gate
    main = mt.smooth([(800, 1500), (800, 1340), (720, 1200), (560, 1110), (470, 990), (600, 850), (860, 800),
                      (1140, 800), (1400, 745), (1660, 720)], 16)
    left = mt.smooth([(560, 1110), (330, 1120), (130, 1060), (-60, 1070)], 14)
    right = mt.smooth([(800, 1340), (1000, 1250), (1260, 1235), (1460, 1160), (1660, 1150)], 14)
    for p, w in ((main, 66), (left, 46), (right, 46)):
        a.line([tuple(q) for q in p], w, "g")
    a.oval(545, 1010, 255, 120, "g")
    # the pond
    px, py = 1160, 1010
    a.oval(px, py, 255, 100, "s")
    for rx, ry, n in ((190, 64, 26), (110, 32, 14)):
        for i in range(n):
            t = TAU * i / n
            if math.sin(t) < .6:
                a.dot(px + rx * math.cos(t), py + 4 + ry * math.sin(t), 6, "q")
    a.oval(px, py, 40, 13, "q")

    def tree(x, base, r, k, trunk=2, tall=5):
        """A canopy packed from separate rounds, on a square trunk."""
        cx = round(x / U)
        a.box(cx, round(base / U) - tall, trunk, tall + 0, k)
        mx, my = cx * U + trunk * U / 2, base - tall * U - r * .62
        placed = []
        for r0 in (r * .24, r * .19, r * .15, r * .11, r * .075):
            for _ in range(900):
                u, v = rng.uniform(-r * 1.15, r * 1.15), rng.uniform(-r, r)
                rr = r0 * rng.uniform(.9, 1.08)
                if (u / (r * 1.15 - rr)) ** 2 + (v / (r - rr)) ** 2 > 1:
                    continue
                if all(math.hypot(u - p, v - q) > rr + t + r * .028 for p, q, t in placed):
                    placed.append((u, v, rr))
        for u, v, rr in placed:
            a.dot(mx + u, my + v, rr, k)

    def seat(cx, base, k="m"):
        a.box(cx + 1, base - 3, 5, 1, k)
        a.box(cx + 1, base - 2, 1, 1, k)
        a.box(cx + 5, base - 2, 1, 1, k)
        a.box(cx, base - 1, 7, 1, k)
        a.box(cx + 1, base, 1, 1, k)
        a.box(cx + 5, base, 1, 1, k)

    def lamp(cx, base, tall=8):
        a.box(cx, base - tall, 1, tall)
        a.box(cx - 1, base - tall - 2, 3, 2)
        a.box(cx, base - tall - 1, 1, 1, "g")

    def bench(cx, base, k="m"):
        a.box(cx, base - 6, 9, 1, k)
        a.box(cx, base - 4, 9, 1, k)
        for px_ in (cx, cx + 4, cx + 8):
            a.box(px_, base - 6, 1, 4, k)
        a.box(cx - 1, base - 2, 11, 1, k)
        a.box(cx, base - 1, 1, 2, "m")
        a.box(cx + 8, base - 1, 1, 2, "m")

    mid = ("m", "s", .4)
    tree(1010, 810, 70, mid, 1, 4)
    tree(1430, 840, 80, "s", 1, 4)
    tree(230, 900, 84, "s", 1, 4)
    lamp(32, 34, 7)
    lamp(61, 37, 6)
    seat(44, 34, mid)
    # the kiosk: licensed, and its fee goes to the park
    kx, ky = 16, 30
    a.box(kx + 1, ky + 3, 12, 9, "y")
    a.box(kx, ky, 14, 2)
    for i in range(14):
        a.box(kx + i, ky + 2, 1, 2, "m" if i % 2 == 0 else "y")
    a.box(kx + 2, ky + 6, 6, 3, "g")
    a.box(kx + 1, ky + 9, 8, 1)
    a.box(kx + 10, ky + 6, 2, 6)
    a.box(kx + 10, ky + 9, 1, 1, "y")
    a.box(kx + 4, ky - 3, 6, 2)
    a.box(kx + 5, ky - 2, 4, 1, "y")
    a.box(kx + 6, ky - 1, 2, 1)
    for tx in (32, 37):                                  # its tables and stools
        a.box(tx - 1, 40, 4, 1)
        a.box(tx, 41, 2, 2)
        a.box(tx - 2, 42, 1, 1, mid)
        a.box(tx + 3, 42, 1, 1, mid)
    bench(13, 53, "y")                                   # the bench a donor paid for
    a.box(17, 49, 1, 1)
    # the big trees at the front, either side
    tree(110, 1375, 165, "m", 2, 9)
    tree(1500, 1375, 150, "m", 2, 9)
    for bx, by in ((1010, 1345), (625, 1345)):           # flower beds by the gate
        for i in range(9):
            a.dot(bx + (i % 3 - 1) * 30 + (i // 3 % 2) * 12, by + (i // 3 - 1) * 24, 9, "s")
    # the board at the gate: this park is looked after by
    a.box(40, 45, 9, 6, "y")
    a.box(40, 45, 9, 1)
    a.box(42, 47, 5, 1)
    a.box(42, 49, 3, 1)
    a.box(41, 51, 1, 5)
    a.box(47, 51, 1, 5)
    # the railing, the gate and the street
    a.box(0, 60, 64, 1, "s")
    a.box(0, 55, 27, 1)
    a.box(37, 55, 27, 1)
    for x in list(range(1, 26, 3)) + list(range(39, 64, 3)):
        a.box(x, 56, 1, 4)
    for x in (27, 35):
        a.box(x, 52, 2, 8)
        a.box(x - 1, 51, 4, 1)
        a.box(x, 50, 2, 1)
    a.box(29, 56, 6, 5, "g")
    a.box(0, 61, 64, 3, "s")
    for x in range(2, 64, 7):
        a.box(x, 62, 4, 1, "q")
    a.box(29, 61, 6, 1, "g")
    return a.image()


# ---------------------------------------------------------------------------
def court():
    """The Kollam baseline. A court registry. On the wall, a planner of two
    years, month by month: twenty months are filled in, the 609 days the
    median cheque case took, and a pin on the eighth marks the first hearing
    that moved it, after 240 days. Below it the record room, and on the desk
    the cheque itself, its return memo, the tied file and the court's stamp."""
    a = Scene("square", "blush")
    rng = np.random.default_rng(21)
    a.box(0, 2, 64, 1, "q")
    for n in range(24):
        x, y = 2 + (n % 12) * 5, 4 + (n // 12) * 7
        if n < 20:
            a.box(x, y, 4, 1)
            a.box(x, y + 1, 4, 4, "y")
        else:
            for i in range(8):                           # the months it did not need: dotted
                for px_, py_ in ((x * U + 12 + i * 75 / 7, y * U + 12), (x * U + 12 + i * 75 / 7, y * U + 112)):
                    a.dot(px_, py_, 6.5)
            for j in range(1, 8):
                for px_ in (x * U + 12, x * U + 87):
                    a.dot(px_, y * U + 12 + j * 100 / 8, 6.5)
    a.box(2 + 7 * 5 + 1, 4 + 2, 2, 2)                       # the pin on the eighth month
    # the record room: three shelves of bundles, each tied with tape
    for sx in (0, 21, 42, 63):
        a.box(sx, 18, 1, 24, "q")
    for sy in (18, 26, 34, 42):
        a.box(0, sy, 64, 1, "s")
    dark = {(0, 0, 5), (1, 2, 2), (2, 1, 6), (0, 2, 7), (1, 0, 3)}
    for r, sy in enumerate((26, 34, 42)):
        for b, bay in enumerate(((1, 21), (22, 42), (43, 63))):
            x, n = bay[0], 0
            while x < bay[1] - 1:
                room = bay[1] - x
                if rng.random() < .2 and room >= 7:       # a pile lying flat
                    for i in range(int(rng.integers(2, 5))):
                        a.box(x, sy - 1 - i, 5, 1, "s" if i % 2 == 0 else "q")
                    x += 6
                else:                                     # a bundle standing
                    h = int(rng.integers(3, 7))
                    w = 2 if (rng.random() < .55 and room >= 3) else 1
                    k = "s" if rng.random() < .55 else "q"
                    if (r, b, n) in dark:
                        k, w, h = "m", 2 if room >= 3 else 1, 5
                    a.box(x, sy - h, w, h, k)
                    if k == "m":
                        a.box(x, sy - h + 1, w, 1, "s")
                    x += w + 1
                n += 1
    # the desk, seen from above
    a.box(0, 44, 64, 20, "q")
    a.box(0, 44, 64, 2)
    # the file, tied with tape
    a.box(2, 49, 13, 12, "g")
    a.box(3, 50, 13, 12, ("q", "s", .5))
    a.box(4, 51, 13, 12, "s")
    a.box(10, 51, 1, 12)
    a.box(4, 57, 13, 1)
    a.box(5, 52, 4, 3, "g")
    a.box(6, 53, 2, 1)
    # the cheque
    x, y, w, h = 20, 49, 30, 13
    a.box(x, y, w, h); a.box(x + 1, y + 1, w - 2, h - 2, "g")
    a.path([(x + 1, y + 4), (x + 4, y + 1)]); a.path([(x + 1, y + 7), (x + 7, y + 1)])
    a.box(x + 10, y + 2, 5, 2)
    for i in range(3):
        a.box(x + w - 4 - i * 3, y + 2, 2, 2)
    a.box(x + 10, y + 6, w - 22, 1, "s"); a.box(x + 3, y + 8, w - 17, 1, "s")
    a.box(x + w - 10, y + 5, 8, 4); a.box(x + w - 9, y + 6, 6, 2, "g")
    sx, sy = x + w - 12, y + h - 3
    a.path([(sx, sy), (sx + 1, sy - 1), (sx + 2, sy), (sx + 3, sy - 1), (sx + 4, sy)]); a.box(sx + 5, sy, 4, 1)
    for i in range(7):
        if i % 4 != 3:
            a.box(x + 3 + i * 2, y + h - 3, 1, 1)
    # the bank's return memo, pinned to it
    a.box(x + 15, y - 2, 8, 5, "s")
    a.box(x + 16, y - 1, 6, 1, "g"); a.box(x + 16, y + 1, 4, 1, "g")
    a.box(x + 18, y - 3, 2, 2)
    # the stamp and its pad
    a.box(52, 55, 10, 7); a.box(53, 56, 8, 5, "s")
    a.box(55, 47, 4, 2); a.box(56, 49, 2, 2); a.box(54, 51, 6, 2); a.box(53, 53, 8, 1)
    return a.image()


DRAW = {"grids": grids, "parks": parks, "court": court}

if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in sys.argv[2:] or DRAW:
        im = DRAW[name]()
        assert im.size == (1600, 1600)
        im.save(out / f"{name}.png", optimize=True)
        im.resize((250, 250), Image.LANCZOS).save(out / f"{name}-250.png")
        print(name)
