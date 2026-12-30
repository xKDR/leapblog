"""MOCK-UP ONLY. Set A of the 'purely drawn, less minimal' thumbnails: three
full scenes, drawn with the classes of scripts/make-thumbnails.py (not changed).
Squares, 1600 x 1600, flat colour.

  python drawn_a.py [name ...]      # kerala, hansalpur, port
"""
import importlib.util
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path("/Users/cynicalcyanide/WORK/XKDR/GitHub/leapblog-identity-pass")
spec = importlib.util.spec_from_file_location("mt", REPO / "scripts" / "make-thumbnails.py")
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)
Pixel, Clean = mt.Pixel, mt.Clean
TAU = 2 * math.pi
OUT = pathlib.Path("/private/tmp/claude-501/s/246216150028/scratchpad/out/drawn")


def sprite(p, x, y, rows, flip=False):
    """rows of characters: m main, s middle, q pale, y yellow, g ground; others skip."""
    for j, row in enumerate(rows):
        row = row[::-1] if flip else row
        for i, ch in enumerate(row):
            if ch in "msqyg":
                p.box(x + i, y + j, 1, 1, ch)


class Fine(Pixel):
    """The same pixel board with 20-unit pixels: 80 x 80 in a square. A full
    scene needs the extra cells; the pixels still read as pixels on a card."""
    U = 20


TINY_PALM = (".k.k.k.",
             "kk.k.kk",
             "k.kkk.k",
             "...k...")


def tiny_palm(p, x, base, h, k="s"):
    sprite(p, x - 3, base - h - 3, [r.replace("k", k) for r in TINY_PALM])
    p.box(x, base - h, 1, h, k)


def palm(p, x, base, h, k="s", lean=0, t=1, size=1.0):
    """A coconut palm: a leaning trunk and seven drooping fronds."""
    pts = [(x + round(lean * (i / 4) ** 2), base - round(h * i / 4)) for i in range(5)]
    p.path(pts, k, t)
    cx, cy = pts[-1]
    f = lambda v: round(v * size)
    for s in (-1, 1):
        ox = cx + (t - 1 if s > 0 else 0)
        fronds = ([(ox, cy), (ox + s * f(3), cy - f(3)), (ox + s * f(6), cy - f(3)), (ox + s * f(9), cy - f(1)), (ox + s * f(10), cy + f(2))],
                  [(ox, cy), (ox + s * f(3), cy), (ox + s * f(6), cy + f(2)), (ox + s * f(7), cy + f(5))],
                  [(ox, cy), (ox + s * f(2), cy - f(5)), (ox + s * f(4), cy - f(7)), (ox + s * f(7), cy - f(7))])
        for n, fr in enumerate(fronds):
            p.path(fr, k)
            if t > 1 and n == 0:                          # a big palm: the long frond two pixels deep
                p.path([(x_, y_ + 1) for x_, y_ in fr[:-1]], k)
    p.path([(cx, cy), (cx, cy - f(6))], k, t)
    p.box(cx - 1, cy, t + 2, 2, k)


# ---------------------------------------------------------------------------
def kerala():
    """Is Kerala really credit-deficient? A Kerala waterfront. On the quay
    stand two stacks of coins. Left, every ten rupees deposited in the state's
    banks: seven by residents, solid, and three by non-residents, only dotted
    rims, which arrive along a dotted trail from an aeroplane over the sea
    (30.94% of deposits were non-resident in June 2026). Right, in yellow, what
    the banks lend in the state: seven, level with the residents' seven (72%
    of all deposits, 104.3% of residents'). Around them: the bank, a tall
    palm, a Chinese fishing net, a houseboat, a ship on the horizon, the far
    shore with its houses and palms."""
    p = Fine("square", "beige")
    H = 30                                               # the horizon
    # ---- sky: clouds
    for x, y, w in ((22, 5, 12), (26, 6, 15), (30, 7, 6), (1, 15, 7), (44, 13, 9), (47, 14, 5), (70, 16, 9), (67, 17, 7)):
        p.box(x, y, w, 1, "q")
    # ---- far shore, right: a low headland, houses, a line of palms
    p.box(50, H - 2, 30, 2, "s")
    p.box(56, H - 3, 24, 1, "s")
    for x, h in ((53, 6), (63, 8), (70, 6), (77, 9), (58, 5)):
        tiny_palm(p, x, H - 3, h, "s")
    for x, w, h in ((59, 4, 3), (65, 4, 2), (72, 4, 3)):
        p.box(x, H - 3 - h, w, h, "q")
        p.box(x - 1, H - 4 - h, w + 2, 1, "s")
        p.box(x + 1, H - 2 - h, 1, 1, "s")
    # ---- the sea
    p.box(0, H, 80, 26, "q")
    waves = ((12, 32, 4), (40, 32, 3), (62, 33, 5), (2, 36, 4), (50, 36, 3), (72, 37, 4), (14, 40, 3), (62, 41, 3),
             (1, 43, 3), (42, 44, 1), (75, 46, 4), (12, 53, 4), (2, 51, 3), (62, 50, 3), (40, 52, 3), (72, 53, 4))
    for x, y, w in waves:
        p.box(x, y, w, 1, "s")
        p.box(x + w + 1, y, 1, 1, "g")
    # a ship on the horizon, left
    sprite(p, 35, H - 6, ("........ss....",
                         ".......sss....",
                         ".......sss....",
                         ".q.qq.qsss.q..",
                         "ssssssssssssss",
                         ".ssssssssssss."))
    # a houseboat: curved thatch over a long hull
    sprite(p, 8, 35, ("...ssssss...",
                      ".ssqsqsqsss.",
                      "ssqsqsqsqsss",
                      "ss.gg.gg.sss",
                      "mmmmmmmmmmmm",
                      ".mmmmmmmmmm."))
    p.box(9, 41, 10, 1, "s")
    # a canoe, left
    sprite(p, 9, 48, ("m.......m",
                       ".mmmmmmm."))
    # ---- the Chinese fishing net, right: the tilted mast, the net hung from four arms
    tip = (69, 33)
    p.path([(79, 49), tip], "s")
    for ex in (62, 76):
        p.path([tip, (ex, 44)], "s")
    for j, y in enumerate((36, 38, 40, 42, 44)):
        half = 1 + j * 1.5
        p.path([(round(69 - half), y), (round(69 + half), y)], "s", 1, 2)
    p.path([(62, 45), (76, 45)], "s")
    # ---- the quay
    Q = 56
    p.box(0, Q, 80, 24, "s")
    p.box(0, Q, 80, 1, "m")
    for row, off in ((60, 2), (76, 8), (68, 70)):
        for x in range(off, 80, 13):
            p.box(x, row, 7, 1, "q")
    for x in (12,):                                      # a bollard
        p.box(x, Q - 2, 2, 2, "m"); p.box(x - 1, Q - 2, 4, 1, "m")
    # ---- the bank, on the quay at the right
    bx, top = 61, 52
    p.box(bx, top + 4, 17, 16, "g")
    for i in range(4):                                   # pediment
        p.box(bx + 2 * i, top + 3 - i, 17 - 4 * i, 1, "m")
    p.box(bx + 8, top + 1, 1, 1, "g")
    p.box(bx - 1, top + 4, 19, 1, "m")
    for x in (bx + 1, bx + 5, bx + 10, bx + 14):         # four columns
        p.box(x, top + 6, 2, 12, "m")
    p.box(bx + 8, top + 12, 1, 6, "m")                   # the door
    p.box(bx - 1, top + 18, 19, 1, "m"); p.box(bx - 2, top + 19, 21, 1, "m")
    # ---- the stacks
    base, w = 72, 16

    def coin(x, i, k):
        t = base - 3 - i * 4
        p.box(x + 1, t, w - 2, 1, k)
        p.box(x, t + 1, w, 2, k)
        p.box(x + 2, t + 1, w - 4, 1, "g" if k == "m" else ("y", "g", .5))

    def ghost(x, i):
        t = base - 3 - i * 4
        for c in range(x + 1, x + w - 1, 2):
            p.box(c, t, 1, 1)
            p.box(c + 1, t + 2, 1, 1)
        p.box(x, t + 1, 1, 1); p.box(x + w - 1, t + 1, 1, 1)
    dx, cx = 20, 40
    for x in (dx, cx):                                   # each stands on a plinth
        p.box(x - 1, base, w + 2, 1, "m"); p.box(x - 2, base + 1, w + 4, 1, "m")
    for i in range(7):
        coin(dx, i, "m")
        coin(cx, i, "y")
    for i in range(7, 10):
        ghost(dx, i)
    # the level of the residents' seven, carried across to the loans
    p.path([(dx + w, base - 28), (cx - 1, base - 28)], "m", 1, 2)
    # ---- the aeroplane and its trail down to the three dotted coins
    sprite(p, 56, 4, (".....m.....",
                      "....mm.....",
                      "...mmm....m",
                      "mmmmmmmmmmm",
                      "...mmm....m",
                      "....mm.....",
                      ".....m....."))
    trail = [(53, 8), (48, 9), (43, 10), (38, 12), (33, 16), (30, 21), (28, 26), (28, 30)]
    p.path(trail, "m", 1, 2)
    # ---- a tall palm at the left edge, in front of everything
    palm(p, 3, 80, 62, "m", 4, 2, 1.2)
    p.box(5, 20, 2, 2, "m"); p.box(10, 20, 2, 2, "m")      # coconuts
    return p.image()


# ---------------------------------------------------------------------------
def hansalpur():
    """The Maruti Suzuki plant at Hansalpur, seen from above at night. Dark
    farmland cut into plots, two highways, the railway with its siding into
    the plant, villages as clusters of small lights. The plant's four halls
    are yellow. Light spreads from it in rings of dots, one ring per kilometre:
    each dot's area follows the gain in radiance the article measures for that
    kilometre (23.3, 13.1, 5.5, 2.3, then about 0.5 beyond 7 km), yellow near
    the fence and cream further out, gone by 17 km. Distances are compressed."""
    a = Clean("square", "black")
    rng = np.random.default_rng(17)
    cx, cy = 800, 800
    px = lambda d: 118 + 640 * (d / 17) ** .62            # km from the fence -> pixels

    def rect(x, y, w, h, k):
        a.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], k)

    # ---- farmland: plots, slightly turned, a few left fallow
    c, s = math.cos(math.radians(11)), math.sin(math.radians(11))
    at = lambda u, v: (cx + u * c - v * s, cy + u * s + v * c)
    xs = np.cumsum(rng.uniform(70, 150, 30)) - 1500
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        ys = np.cumsum(rng.uniform(55, 130, 40)) - 1500
        for y0, y1 in zip(ys, ys[1:]):
            r = rng.random()
            if r < .16:
                continue
            k = ("g", "q", .6) if r < .55 else ("g", "q", 1) if r < .9 else ("g", "q", .35)
            a.poly([at(x0 + 5, y0 + 5), at(x1 - 5, y0 + 5), at(x1 - 5, y1 - 5), at(x0 + 5, y1 - 5)], k)
            if r > .9:                                    # furrows
                for t in np.arange(y0 + 16, y1 - 8, 14):
                    a.line([at(x0 + 12, t), at(x1 - 12, t)], 2, "g")
    canal = [tuple(q) for q in mt.smooth([(-40, 1250), (260, 1180), (520, 1260), (760, 1420), (900, 1640)], 20)]
    a.line(canal, 15, "g")
    a.line(canal, 7, ("g", "s", .3))
    # ---- the rings of light: one ring of dots per kilometre from the fence
    villages = [(2.7, 2.95, 16, 1), (2.6, -.42, 10, 0), (3.3, 4.1, 9, 0), (5.2, 1.35, 9, 0), (6.5, 3.5, 8, 0),
                (8.0, -1.55, 9, 0), (9.5, 5.2, 7, 0), (11.0, .45, 8, 0), (11.5, 2.2, 7, 0), (7.2, -2.7, 6, 0),
                (13.3, 4.0, 6, 0), (14.2, -.85, 13, 2), (15.5, 2.9, 5, 0), (16.0, -2.3, 5, 0), (4.6, -2.0, 7, 0)]
    spots = []
    for d, t, n, kind in villages:
        vx, vy = cx + (px(d) + 20) * math.cos(t), cy + (px(d) + 20) * math.sin(t)
        spots.append((round(vx / 25) * 25, round(vy / 25) * 25, (3 if n > 10 else 2) * 25 + 22))
    gain = [23.3, 13.1, 5.5, 2.3, 1.5, 1.0, .7] + [.5] * 10
    for k, g in enumerate(gain):
        d = k + .5
        far = px(d)
        r = 6.3 * math.sqrt(g) if k < 4 else 4.6 * math.sqrt(g) + 3.2
        n = max(8, round(TAU * far / max(2.9 * r, 33)))
        fade = min(1, max(0, (d - 7.5) / 10))             # gone by 17 km
        warm = min(1, max(0, (d - 1.2) / 3.2))            # yellow at the fence, cream by 4 km
        for i in range(n):
            t = TAU * (i + k * .618) / n                  # each ring turned a little, so no rays form
            x, y = cx + far * math.cos(t), cy + far * math.sin(t)
            if any(math.hypot(x - vx, y - vy) < room * .85 + r * .5 for vx, vy, room in spots):
                continue                                  # a village stands here
            if fade < .45:
                a.dot(x, y, r + 4, "g")
            col = ("y", "m", warm) if fade == 0 else ("m", "g", fade * .9)
            a.dot(x, y, r, col)
    # ---- two highways, drawn over the light like roads on a map
    road1 = mt.smooth([(-30, 520), (300, 640), (620, 760), (800, 925), (1100, 1000), (1640, 1090)], 20)
    road2 = mt.smooth([(1180, -30), (1090, 330), (975, 640), (955, 925), (1010, 1250), (980, 1640)], 20)
    for road in (road1, road2):
        a.line([tuple(q) for q in road], 15, "g")
        a.line([tuple(q) for q in road], 5, "s")
    # ---- the railway, with its siding curving into the plant
    rail = mt.smooth([(-30, 1020), (330, 1030), (640, 1085), (980, 1190), (1640, 1430)], 24)
    siding = mt.smooth([(470, 1050), (600, 1030), (690, 985), (735, 925)], 12)
    for line in (rail, siding):
        pts = [tuple(q) for q in line]
        a.line(pts, 21, "g")
        a.line(pts, 3, ("g", "m", .7))
        run = 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            d = math.hypot(x1 - x0, y1 - y0)
            n = (-(y1 - y0) / d, (x1 - x0) / d)
            while run < d:
                x, y = x0 + (x1 - x0) * run / d, y0 + (y1 - y0) * run / d
                a.line([(x - n[0] * 7, y - n[1] * 7), (x + n[0] * 7, y + n[1] * 7)], 3, ("g", "m", .7))
                run += 18
            run -= d
    # ---- villages: clusters of small square lights; brighter and yellower near the plant
    for (d, t, n, kind), (vx, vy, _) in zip(villages, spots):
        spread = 3 if n > 10 else 2
        cells = {(int(i), int(j)) for i, j in rng.integers(-spread, spread + 1, (n * 3, 2))}
        cells = sorted(cells, key=lambda q: q[0] ** 2 + q[1] ** 2)[:n]
        lit = []
        for i, j in cells:
            near = max(0, 1 - d / 6)
            bright = rng.random() < .4 + near * .5
            k = "y" if kind == 2 and (i, j) == (0, 0) else ("m", "y", near * .9) if bright else ("g", "m", .6 - .25 * min(1, d / 16))
            size = 15 if (i + j) % 2 else 19
            lit.append((vx + i * 25 - size / 2, vy + j * 25 - size / 2, size, k))
        for x, y, size, k in lit:
            rect(x - 5, y - 5, size + 10, size + 10, "g")
        for x, y, size, k in lit:
            rect(x, y, size, size, k)
    # ---- the plant: a dark compound inside a dotted fence, four yellow halls, the yard of cars
    rect(cx - 142, cy - 117, 284, 250, "g")
    for i in range(22):                                   # the fence, in dots
        for x, y in ((cx - 132 + i * 12.57, cy - 107), (cx - 132 + i * 12.57, cy + 121)):
            a.dot(x, y, 3.2, "y")
    for i in range(1, 18):
        for x, y in ((cx - 132, cy - 107 + i * 12.67), (cx + 132, cy - 107 + i * 12.67)):
            a.dot(x, y, 3.2, "y")
    halls = ((-112, -88, 100, 62), (0, -88, 100, 62), (-112, -12, 100, 62), (0, -12, 62, 62))
    for x, y, w, h in halls:
        rect(cx + x, cy + y, w, h, "y")
        for j in range(1, 3):                             # roof lights
            a.line([(cx + x + 8, cy + y + h * j / 3), (cx + x + w - 8, cy + y + h * j / 3)], 3, ("y", "g", .5))
    rect(cx + 75, cy - 12, 25, 25, "m"); rect(cx + 75, cy + 25, 25, 25, ("m", "y", .5))
    for j in range(2):                                    # finished cars waiting by the siding
        for i in range(15):
            rect(cx - 112 + i * 14.5, cy + 70 + j * 16, 9, 9, "y" if (i * 3 + j) % 7 == 2 else "m")
    return a.image()


# ---------------------------------------------------------------------------
def port():
    """Cross-border frictions. The gate of a container port, seen from the
    road, with the port behind it: a ship at berth, two gantry cranes, the
    stacked yard. The gate has five lanes, one for each kind of flow the
    article scores, in its order: trade, capital, technology, data, finance.
    The three rated 'High' for India (capital, data, finance) have their
    barrier down, in yellow, and a lorry waiting behind it; the other two
    stand open."""
    p = Fine("square", "blush")
    # ---- sky
    for x, y, w in ((14, 2, 10), (17, 3, 13), (70, 5, 8), (67, 6, 6), (72, 16, 7)):
        p.box(x, y, w, 1, "q")
    # ---- the sea and a far shore
    S = 28
    p.box(0, S, 80, 7, "q")
    p.box(70, S - 1, 10, 1, "s"); p.box(74, S - 2, 6, 1, "s")
    for x in (73, 77):
        p.box(x, S - 6, 1, 4, "q"); p.box(x - 1, S - 6, 3, 1, "q")
    for x, y, w in ((40, 30, 4), (56, 32, 3), (73, 30, 4), (76, 33, 3), (36, 33, 3)):
        p.box(x, y, w, 1, "s"); p.box(x + w + 1, y, 1, 1, "g")
    # ---- the ship at berth: bridge at the stern, boxes on deck, the bow to the right
    for j in range(10):
        cut = max(0, j - 6)
        p.box(2 + cut, 24 + j, 36 - j - cut, 1, "s")
    p.box(2, 24, 37, 1, "m")
    for x in range(5, 34, 3):
        p.box(x, 27, 1, 1, "g")
    p.box(3, 9, 7, 15, "s"); p.box(2, 8, 9, 1, "m")
    for y in (11, 14, 17):
        p.box(4, y, 5, 1, "g")
    p.box(5, 4, 3, 4, "s"); p.box(5, 4, 3, 1, "m")
    p.box(9, 2, 1, 1, "s"); p.box(11, 0, 2, 2, "q")
    tones = "sqsmq" "qsqsq" "sqmsq" "qssqs"
    k = 0
    for col, n in enumerate((4, 3, 2, 3)):                # boxes on deck
        for row in range(n):
            p.box(12 + col * 6, 21 - row * 3, 5, 2, tones[k % len(tones)])
            k += 1
    # ---- the quay and the yard
    Y, G = 34, 51
    p.box(0, Y, 80, G - Y, "g")
    p.box(0, Y, 80, 1, "m")
    stacks = ((2, "sqs"), (9, "qsqs"), (16, "sq"), (23, "qssq"), (30, "sm"), (37, "sqs"), (50, "sq"), (57, "qsq"), (74, "sqsq"))
    for x, ks in stacks:
        for i, kk in enumerate(ks):
            p.box(x, G - 4 - i * 3, 6, 2, kk)
    for x in (45, 69):                                    # lamp masts
        p.box(x, Y + 4, 1, G - Y - 5, "s"); p.box(x - 2, Y + 3, 5, 1, "s"); p.box(x - 2, Y + 4, 1, 1, "g"); p.box(x + 2, Y + 4, 1, 1, "g")

    # ---- two gantry cranes on the quay
    def crane(x, boom_down):
        p.path([(x, Y), (x, 11)], "m"); p.path([(x + 9, Y), (x + 9, 11)], "m")
        p.box(x - 1, Y - 1, 3, 1, "m"); p.box(x + 8, Y - 1, 3, 1, "m")
        p.path([(x, 24), (x + 9, 24)], "m"); p.path([(x, 24), (x + 9, 15)], "m", 1, 2)
        p.box(x - 1, 10, 13, 1, "m")                      # the girder, with its back reach
        p.box(x + 4, 3, 2, 7, "m")                        # the mast
        p.path([(x + 5, 3), (x + 11, 9)], "m", 1, 2)
        p.box(x + 6, 7, 3, 3, "s")                        # the machinery house
        if boom_down:
            p.box(x - 16, 10, 16, 1, "m")
            p.path([(x + 4, 3), (x - 15, 9)], "m", 1, 2)
            p.box(x - 12, 11, 3, 1, "m")                  # the trolley, its cable, a box
            p.path([(x - 11, 12), (x - 11, 15)], "m", 1, 2)
            p.box(x - 13, 16, 5, 2, "m")
        else:                                             # the boom raised, at rest
            p.path([(x - 1, 10), (x - 5, 0)], "m")
    crane(45, True)
    crane(63, False)
    # ---- the gate: a canopy on six piers, five lanes
    p.box(0, G, 80, 2, "m")
    p.box(0, G + 2, 80, 2, "s")
    piers = [1 + i * 15 for i in range(6)]
    closed = (False, True, False, True, True)             # trade, capital, technology, data, finance
    R = G + 23
    p.box(0, G + 4, 80, R - G - 4, "q")                   # the apron under the canopy
    for i, x in enumerate(piers[:-1]):
        lane = x + 2
        p.box(lane + 6, G + 2, 1, 1, "m" if closed[i] else "g")   # the lane lamp
        if closed[i]:
            # the lorry, head-on: its box behind, the cab, two lamps, the wheels
            p.box(lane + 1, G + 5, 11, 9, "m"); p.box(lane + 2, G + 6, 9, 8, "s")
            for c in (lane + 4, lane + 6, lane + 8):
                p.box(c, G + 6, 1, 5, "q")
            p.box(lane + 3, G + 11, 7, 8, "m")
            p.box(lane + 4, G + 12, 5, 2, "g")
            p.box(lane + 2, G + 13, 1, 2, "m"); p.box(lane + 10, G + 13, 1, 2, "m")   # mirrors
            p.box(lane + 4, G + 16, 1, 1, "g"); p.box(lane + 8, G + 16, 1, 1, "g")
            p.box(lane + 2, G + 18, 9, 1, "m")
            p.box(lane + 3, G + 19, 2, 2, "m"); p.box(lane + 8, G + 19, 2, 2, "m")
            # the barrier, down, ending in a pixel
            p.box(lane, G + 18, 11, 2, "y")
            p.box(lane + 12, G + 18, 1, 2, "m")
        else:
            # open: the arm raised, the lane empty, its centre line running on
            p.path([(lane, G + 18), (lane + 8, G + 6)], "m")
            p.box(lane + 9, G + 5, 1, 1, "s")
            for y in range(G + 9, R - 1, 3):
                p.box(lane + 6, y, 1, 2, "g")
    for x in piers:
        p.box(x, G + 4, 2, R - G - 4, "m")
        p.box(x - 1, G + 15, 4, 6, "m"); p.box(x, G + 16, 2, 2, "g")   # the booth and its window
    # ---- the road in front
    p.box(0, R, 80, 80 - R, "s")
    p.box(0, R, 80, 1, "m")
    for x in piers[:-1]:
        for y in (R + 2, R + 5):
            p.box(x + 8, y, 1, 2, "q")
    return p.image()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {"kerala": kerala, "hansalpur": hansalpur, "port": port}
    for name in (sys.argv[1:] or jobs):
        im = jobs[name]()
        im.save(OUT / f"{name}.png")
        im.resize((250, 250)).save(OUT / f"{name}-250.png")
        print(name, im.size)
