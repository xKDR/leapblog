"""CCI's order against Google: Infant steps or a coming-of-age moment? (22 February 2018).

Shows   A page of search results. A picture of Google's own headquarters fills the top box. One rival is
        left on the page, and two are only dotted, pushed off it.
Yellow  The box that takes the best place, Google's own.
Finding The regulator found that Google gives its own flight unit a prominent place in the results, and "that
        this practice results in either pushing down or pushing out other competing vertical search services".
Picture "Googleplex", an entrance of Google's headquarters in Mountain View, California (the glass by the door
        is marked Building 40), photographed by Håkan Dahlström on 14 November 2009, CC BY 2.0, Wikimedia Commons, File:Googleplex (4104387867).jpg.
        The building was traced by hand from the photograph, at the coordinates below, and drawn again in the
        lines of an old engraving, so a redraw does not need the file. Its walls, windows, canopy and masts stand where they do in the photograph.
Changed The editor picked an option with an old drawing of an aeroplane in the box, and asked for Google's
        headquarters instead. Everything outside the box is as it was.
Left out The name on the sign and the glass, the notices on the doors, the street furniture and a bird.
Illustrative  The number of rivals. The tree and the bushes stand about where they do in the photograph, but
        their leaves are invented; there are fewer bars in the windows than in the real ones; the part of the
        tree outside the photograph, the left end of the ground and a sliver of wall at the right are added.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2018/02/ccis-order-against-google-infant-steps"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("The Googleplex, Google's headquarters in Mountain View, California. Photograph by Håkan Dahlström, 2009, "
          "CC BY 2.0, via Wikimedia Commons, changed.")
ALT = ("A page of search results where a yellow box with an engraving of Google's headquarters takes the top place, one rival "
       "result is left below it, and two more are only dotted outlines off the page.")
S = thumblib.U * thumblib.SS


# ---- a pen that draws like an old engraving --------------------------------
# Everything is placed in the photograph's own pixels, at 2000 pixels wide.
class Engraving:
    """Two layers: body, where the thing hides what is behind it, and ink, its lines."""
    K = 2
    LEFT = 900                                # room to the left of the photograph, for the whole tree

    def __init__(self, w, h, seed=4):
        self.size = ((w + self.LEFT) * self.K, h * self.K)
        self.body, self.ink = Image.new("L", self.size, 0), Image.new("L", self.size, 0)
        self.rng = np.random.default_rng(seed)

    def up(self, pts):
        return [((x + self.LEFT) * self.K, y * self.K) for x, y in pts]

    def face(self, pts, ink=0):
        """A flat face: covers what is behind it, in the paper's colour or in ink."""
        ImageDraw.Draw(self.body).polygon(self.up(pts), fill=255)
        ImageDraw.Draw(self.ink).polygon(self.up(pts), fill=ink)

    def stroke(self, pts, w, ink=255, on=None, wobble=1.0, tone=None):
        """A line by hand: it wavers a little, and its width swells and thins."""
        pts = np.asarray(pts, float)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        far = np.r_[0, np.cumsum(seg)]
        n = max(2, int(far[-1] / 7))
        t = np.linspace(0, far[-1], n)
        x, y = np.interp(t, far, pts[:, 0]), np.interp(t, far, pts[:, 1])
        knots = max(2, int(far[-1] / 70) + 1)
        wave = lambda a: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, knots), self.rng.normal(0, a, knots))
        x, y = x + wave(wobble), y + wave(wobble)
        r = np.full(n, w / 2) * (1 + wave(.12))
        if tone is not None:
            r = r * tone(x, y)
        x = x + self.LEFT
        d = ImageDraw.Draw(on or self.ink)
        for i in range(n):
            a = r[i] * self.K
            if a > .7:
                if i and r[i - 1] * self.K > .7:
                    d.line([(x[i - 1] * self.K, y[i - 1] * self.K), (x[i] * self.K, y[i] * self.K)], fill=ink, width=max(1, round(2 * a)))
                d.ellipse([x[i] * self.K - a, y[i] * self.K - a, x[i] * self.K + a, y[i] * self.K + a], fill=ink)

    def outline(self, pts, w=11, close=True):
        pts = list(pts) + ([pts[0]] if close else [])
        for a, b in zip(pts, pts[1:]):
            self.stroke([a, b], w, wobble=.8)

    def hatch(self, pts, lines, w, tone=None, lift=.0):
        """Lines laid over a face and cut to it. lift is the chance of a small break in a line."""
        layer, mask = Image.new("L", self.size, 0), Image.new("L", self.size, 0)
        ImageDraw.Draw(mask).polygon(self.up(pts), fill=255)
        for line in lines:
            def pen(x, y):
                k = np.ones(len(x)) if tone is None else tone(x, y)
                if self.rng.random() < lift:
                    i = self.rng.integers(len(x)); k[i:i + self.rng.integers(2, 6)] = 0
                return k
            self.stroke(line, w, on=layer, tone=pen)
        self.ink.paste(255, (0, 0), ImageChops.multiply(layer, mask))


def between(top, low, n, skip=0):
    """n lines spread evenly from one curve to another, both read at the same places along their length."""
    at = np.linspace(0, 1, 60)
    def even(c):
        c = np.asarray(c, float)
        far = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
        return np.stack([np.interp(at * far[-1], far, c[:, i]) for i in (0, 1)], -1)
    a, b = even(top), even(low)
    return [a + (b - a) * (i + .5) / n for i in range(skip, n)]


def at_x(curve, x):
    c = np.asarray(curve, float)
    return float(np.interp(x, c[:, 0], c[:, 1]))


def bush(e, blobs, leaf=13, w=6):
    """Foliage: a ragged edge of small leaves, clear where the light falls, hatched where it does not."""
    for x, y, r in blobs:
        e.face([(x + r * np.cos(t), y + r * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 40)])
    inside = lambda x, y, k=1.0: any((x - a) ** 2 + (y - b) ** 2 < (r * k) ** 2 for a, b, r in blobs)

    def shade(x, y):
        """Dark low and to the right of each clump, as the nearest clump to the eye has it."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        out = np.zeros(len(x))
        for a, b, r in blobs:
            near = (x - a) ** 2 + (y - b) ** 2 < r * r
            out[near] = np.clip(.15 + .75 * (.5 * (x - a) + .9 * (y - b)) / r, 0, 1)[near]
        return np.where(out < .12, 0, .35 + .8 * out)
    x0, x1 = min(x - r for x, _, r in blobs), max(x + r for x, _, r in blobs)
    y0, y1 = min(y - r for _, y, r in blobs), max(y + r for _, y, r in blobs)
    e.hatch([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [[(x0, y), (x1, y - (x1 - x0) * .45)] for y in np.arange(y0, y1 + (x1 - x0) * .45, 12)], 7.5, shade, lift=.9)
    for x, y, r in blobs:
        t = e.rng.uniform(0, 1)
        end = t + 2 * np.pi
        while t < end:
            s = leaf * e.rng.uniform(.65, 1.25)
            px, py = x + r * np.cos(t), y + r * np.sin(t)
            t += s * 1.45 / r
            hidden = inside(px, py, .94)
            if hidden and (np.sin(t) < .2 or e.rng.random() < .55):
                continue
            pts = [(px + s * .8 * np.cos(t + a) * 1.15, py + s * .8 * np.sin(t + a)) for a in np.linspace(-1.9, 1.9, 9)]
            if not hidden:
                e.face(pts)
            e.stroke(pts, w, wobble=.5)
        for _ in range(int(r / 7)):                                          # a few single leaves
            a, d = e.rng.uniform(0, 2 * np.pi), r * .85 * np.sqrt(e.rng.random())
            px, py, turn = x + d * np.cos(a), y + d * np.sin(a), e.rng.uniform(.2, 1.2)
            e.stroke([(px + leaf * .55 * np.cos(turn + s), py + leaf * .55 * np.sin(turn + s)) for s in np.linspace(-.3, 2, 6)], w * .8, wobble=.3)


def googleplex():
    """The building, traced from the photograph."""
    e = Engraving(2040, 1180)

    # the tall slab
    lit = [(254, 142), (361, 78), (352, 245), (345, 300), (294, 1092), (182, 1092)]
    e.face(lit)
    e.hatch(lit, [[(150, y + 30), (380, y - 25)] for y in range(500, 1130, 24)], 6, lambda x, y: np.clip((y - 430) / 420, .0, 1) * np.clip((330 - x) / 90, .25, 1))
    for y0, y1 in ((345, 290), (560, 520), (765, 740)):
        e.stroke([(254 - (y0 - 142) * .076, y0), (352 - (y1 - 245) * .07, y1)], 4)
    shade = [(361, 78), (480, 115), (477, 222), (425, 203), (352, 245)]
    e.face(shade, 255)
    for i in range(4):
        e.stroke([(378 + i * 27, 103 + i * 8), (374 + i * 27, 205 + i * 2)], 4, ink=0)
    e.outline(lit, 13); e.outline(shade, 13)

    # the glass tower
    rows = [(307, 280, 352), (367, 340, 398), (432, 402, 455), (492, 467, 515), (551, 530, 570), (615, 597, 625),
            (675, 662, 680), (735, 727, 745), (797, 795, 805), (862, 860, 868), (927, 927, 933)]
    edge, corner = (lambda y: 347 - (y - 247) * .063), (lambda y: 424 - (y - 203) * .062)
    left = [(347, 247), (425, 203), (369, 1092), (294, 1092)]
    right = [(425, 203), (700, 280), (708, 292), (700, 370), (610, 400), (530, 830), (690, 830), (690, 1092), (369, 1092)]
    e.face(left); e.face(right)
    e.hatch(right, [[(x, 190), (x - 56, 1100)] for x in range(384, 780, 13)], 10.5)
    e.hatch(left, [[(290, y + 26), (440, y - 30)] for y in range(260, 1150, 22)], 5.5, lambda x, y: np.clip((y - 180) / 800, .25, .9))
    for a, b, c in rows:
        e.stroke([(edge(a), a), (corner(b), b)], 5)
    for a, b, c in rows[1::2]:
        e.stroke([(corner(b), b), (700, c)], 10, ink=0)
    e.stroke([(386, 225), (340, 1000)], 5)
    for a, b in ((517, 475), (610, 575)):
        e.stroke([(a, 215 + (a - 425) * .28), (b, 1000)], 9, ink=0)
    e.stroke([(425, 222), (704, 298)], 13, ink=0)
    e.outline(left); e.outline([(425, 203), (700, 280), (708, 292), (702, 360)], close=False)

    # the long curved wall
    top = [(617, 375), (700, 350), (800, 325), (900, 300), (1000, 277), (1100, 257), (1200, 241), (1300, 225), (1400, 208), (1500, 193), (1650, 173), (1800, 155), (2040, 132)]
    j1 = [(605, 442), (780, 397), (900, 370), (1100, 332), (1300, 302), (1500, 275), (1650, 258), (1800, 245), (2040, 229)]
    j2 = [(592, 505), (780, 462), (900, 440), (1100, 405), (1300, 375), (1500, 352), (1650, 340), (1800, 330), (2040, 317)]
    j3 = [(580, 565), (690, 548), (1000, 500), (1300, 455), (1600, 438), (1740, 425), (2040, 410)]
    j4 = [(565, 632), (690, 615), (1740, 517), (2040, 509)]
    j5 = [(552, 700), (690, 682), (1740, 608), (2040, 604)]
    low = [(533, 826), (690, 824), (1740, 800), (2040, 800)]
    wall = top + low[::-1]
    e.face(wall)
    dusk = lambda x, y: np.clip((np.asarray(x) - 760) / 1000, 0, 1)
    fill = []
    for a, b, n in ((top, j1, 4), (j1, j2, 4), (j2, j3, 5), (j3, j4, 5), (j4, j5, 5), (j5, low, 8)):
        fill += between(a, b, n)
    e.hatch(wall, fill, 6.5, lambda x, y: np.where(dusk(x, y) < .1, 0, .3 + .7 * dusk(x, y)), lift=.5)
    for c in (j1, j2, j3, j4, j5):
        e.stroke(c, 5)
    for a, b in zip((700, 740, 837, 952, 1078, 1223, 1382, 1558), (590, 630, 805, 926, 1056, 1206, 1371, 1558)):
        y = 824 if a < 800 else 560
        e.stroke([(a, at_x(top, a)), (b, y)], 4.5)
    for a, b in ((1752, 1760), (1854, 1870), (1960, 1982)):
        e.stroke([(a, at_x(top, a)), (b, 800)], 4.5)
    e.outline(wall, 13)

    # the glass under the eyebrow, and the dark entrance below the canopy
    glass = [(683, 602), (1000, 541), (1090, 548), (1655, 500), (1742, 517), (1730, 800), (2040, 800), (2040, 1120), (1700, 1100), (1150, 1088), (676, 1092)]
    e.face(glass)
    e.hatch([(1742, 800), (2040, 800), (2040, 1130), (1700, 1100), (1090, 1085), (1000, 1085), (1000, 780)], [[(990, y), (2040, y)] for y in range(770, 1140, 9)], 12)
    upper = [(683, 602), (1000, 541), (1090, 548), (1655, 500), (1742, 517), (1730, 800), (1000, 800), (1000, 1088), (676, 1092)]
    e.hatch(upper, between([(676, 590), (1000, 528), (1090, 536), (1655, 488), (1742, 505)], [(676, 1060), (1000, 1060), (1090, 1060), (1655, 1060), (1742, 1060)], 30),
            8, lambda x, y: np.clip(.95 - .45 * np.sin((np.asarray(x) * .5 + np.asarray(y)) / 62) ** 4, .3, 1), lift=.3)
    for ys in ((668, 632, 630, 595, 607), (745, 716, None, None, None), (860, 846, None, None, None), (940, 935, None, None, None)):
        e.stroke([(683, ys[0]), (1000, ys[1])], 15, ink=0); e.stroke([(683, ys[0]), (1000, ys[1])], 4.5)
        if ys[2]:
            e.stroke([(1090, ys[2]), (1655, ys[3]), (1736, ys[4])], 15, ink=0); e.stroke([(1090, ys[2]), (1655, ys[3]), (1736, ys[4])], 4.5)
    for x in (732, 827, 938):
        y = 602 - (x - 683) * .19
        e.stroke([(x, y), (x - 8, 1030)], 15, ink=0); e.stroke([(x, y), (x - 8, 1030)], 4.5)
    for x in (1087, 1254, 1447, 1653):
        e.stroke([(x, 550 - (x - 1087) * .088), (x, 720)], 15, ink=0); e.stroke([(x, 550 - (x - 1087) * .088), (x, 720)], 4.5)
    for x in (1254, 1447, 1685, 1900):
        e.stroke([(x, 780), (x, 1100)], 7, ink=0)
    e.stroke([(1000, 850), (2040, 850)], 7, ink=0)
    door = [(1490, 905), (1618, 905), (1618, 1098), (1490, 1092)]
    e.face(door); e.hatch(door, [[(x, 890), (x, 1110)] for x in (1506, 1518, 1530, 1578, 1590, 1602)], 9); e.outline(door, 7); e.stroke([(1554, 905), (1554, 1095)], 7)

    # the eyebrow over the glass
    band = [(680, 548), (800, 523), (950, 495), (1100, 468), (1300, 440), (1450, 420), (1597, 403)]
    under = [(1597, 470), (1130, 517), (1000, 541), (800, 575), (680, 602)]
    e.face([(1000, 541), (1130, 517), (1597, 470), (1742, 517), (1655, 512), (1090, 560)], 255)
    e.face(band + under)
    side = [(1597, 403), (1748, 457), (1742, 517), (1597, 470)]
    e.face(side); e.hatch(side, [[(1590, y), (1760, y + 58)] for y in range(345, 530, 13)], 8)
    for a, b in ((880, 876), (1065, 1062), (1210, 1208), (1370, 1371)):
        e.stroke([(a, at_x(band, a)), (b, at_x(under[::-1], b))], 4.5)
    e.outline(band + under, 9); e.outline(side, 9)

    # masts, cables, posts and the canopy
    def post(a, b, w):
        e.stroke([a, b], w + 11, wobble=0); e.stroke([a, b], w, ink=0, wobble=0)
    for a, b in (((1010, 585), (905, 745)), ((1015, 585), (1215, 722)), ((1978, 530), (1775, 690))):
        e.stroke([a, b], 12, ink=0); e.stroke([a, b], 5)
    for a, b, w in (((893, 765), (893, 1040), 12), ((900, 815), (975, 1040), 10), ((1161, 785), (1161, 1085), 11), ((1017, 812), (1148, 1085), 11), ((1789, 775), (1789, 1094), 15), ((1808, 805), (1974, 1104), 13),
                    ((1008, 568), (1008, 1085), 15), ((1985, 510), (1985, 1108), 17)):
        post(a, b, w)
    roof = [(858, 745), (2040, 681), (2040, 768), (1000, 783), (950, 762)]
    e.face(roof)
    e.hatch([(880, 752), (2040, 712), (2040, 768), (1000, 783), (950, 762)], between([(880, 752), (2040, 712)], [(960, 783), (2040, 768)], 5), 6.5)
    e.stroke([(880, 750), (2040, 709)], 5)
    e.outline(roof, 9)

    # the ground, and the planting in front
    e.stroke([(-900, 1092), (900, 1092), (1160, 1088), (1700, 1100), (2040, 1126)], 10)
    for a, b, y in ((-830, -560, 1116), (-470, -200, 1116), (-690, -330, 1138), (20, 420, 1118), (640, 1010, 1114), (1180, 1500, 1120), (-180, 160, 1138), (480, 900, 1138), (1020, 1330, 1138), (1560, 1900, 1139)):
        e.stroke([(a, y), (b, y)], 5)
    bush(e, [(215, 1030, 62), (300, 1035, 58), (385, 1040, 52), (450, 1052, 42)])
    bush(e, [(520, 1075, 48), (600, 1030, 66), (690, 1005, 74), (790, 1030, 70), (880, 1040, 62), (960, 1030, 64), (1050, 1055, 52), (1120, 1078, 38)])
    e.stroke([(92, 1085), (98, 960), (88, 820)], 26); e.stroke([(92, 1085), (98, 960), (88, 820)], 9, ink=0)
    bush(e, [(40, 760, 66), (130, 770, 70), (215, 790, 62), (70, 680, 62), (165, 690, 66), (260, 735, 50), (20, 850, 46), (110, 850, 52), (200, 850, 44)])
    return e


def lens(b, x, y, r, k="m", ground="g"):
    """A small search sign."""
    b.line([(x + r * .6, y + r * .6), (x + r * 1.75, y + r * 1.75)], r * .5, k)
    b.dot(x, y, r, k); b.dot(x, y, r * .6, ground)


def dashes(b, x, y, w, h, k="m", t=.7, step=1.45):
    """A dotted outline whose corners always hold a dot."""
    nx, ny = round((w - t) / step), round((h - t) / step)
    for i in range(nx + 1):
        for yy in (y, y + h - t):
            b.box(x + (w - t) * i / nx, yy, t, t, k)
    for i in range(ny + 1):
        for xx in (x, x + w - t):
            b.box(xx, y + (h - t) * i / ny, t, t, k)


def lay(b, e, box, k, right, base, line=1092):
    """Lay the engraving in the yellow box: k cells a photograph pixel, its right edge and its ground line placed."""
    x, y, w, h = box
    b.box(x, y, w, h, "y")
    size = tuple(round(v / e.K * k * S) for v in e.size)
    at = (round(right * S) - round((2022 + e.LEFT) * k * S), round((base - line * k) * S))
    clip = Image.new("L", b.im.size, 0)
    ImageDraw.Draw(clip).rectangle([x * S, y * S, (x + w) * S - 1, (y + h) * S - 1], fill=255)
    for layer, c in ((e.body, "g"), (e.ink, "m")):
        m = Image.new("L", b.im.size, 0)
        m.paste(layer.resize(size, Image.LANCZOS), at)
        b.im.paste(b.p[c], (0, 0), ImageChops.multiply(m, clip))


# page    x, y, width, height of the window, and the height of its top bar
# bar     top of the search bar, its height, and the size of its search sign
# box     x, y, width, height of the yellow box
# photo   size of one photograph pixel in cells, and where its ground line falls
# result  top of the one rival left on the page, and the lengths of its two lines
# gone    x and y of the two rivals pushed off the page, and the lengths of their lines
LAYOUT = {"square": dict(page=(7, 4.5, 50, 43, 5), bar=(12, 5, .8), box=(11, 19.3, 42, 19.2), photo=(.0169, 37.5),
                         result=(40.8, 26, 18), gone=((11, 50), (11, 55.9)), lines=(26, 18)),
          "wide": dict(page=(2.5, 2.3, 41, 31.4, 3.5), bar=(7.1, 3.8, .6), box=(5.9, 12.3, 34.2, 13.9), photo=(.01225, 25.5),
                       result=(27.5, 21, 14.5), gone=((46.4, 15), (46.4, 20.9)), lines=(9.4, 6.5))}


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h, top = at["page"]
    b.box(x, y, w, h); b.box(x + 1.2, y + top, w - 2.4, h - top - 1.2, "g")
    for i in range(3):
        b.box(x + 2 + i * 2.6, y + (top - 1.6) / 2, 1.6, 1.6, "g")
    left, _, wide, _ = at["box"]
    y, h, r = at["bar"]
    b.box(left, y, wide, h); b.box(left + .9, y + .9, wide - 1.8, h - 1.8, "g")
    b.box(left + 2.2, y + h / 2 - .5, wide * .405, 1, "s"); lens(b, left + wide - 3.9, y + h / 2 - .44 * r, r)
    k, base = at["photo"]
    lay(b, googleplex(), at["box"], k, left + wide, base)
    y, one, two = at["result"]
    b.box(left, y, 3.6, 3.6, "s"); b.box(left + 6, y + .2, one, 1.1, "s"); b.box(left + 6, y + 2.3, two, 1.1, "s")
    one, two = at["lines"]
    for x, y in at["gone"]:
        dashes(b, x, y, 3.6, 3.6)
        b.path([(x + 6, y), (x + 6 + one, y)], "m", .7, 1.45)
        b.path([(x + 6, y + 2.9), (x + 6 + two, y + 2.9)], "m", .7, 1.45)
    return b.image()
