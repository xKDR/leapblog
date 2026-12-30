"""MOCK-UP ONLY. Mixed-media thumbnails: an open-licence map, satellite image, chart or
photograph, toned into one of the journal's papers, with the drawn layer (pixels, dots,
yellow for the finding) on top. Squares, 1600 x 1600.

  python -I mixed.py [name ...]
"""
import json
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
S = pathlib.Path("/private/tmp/claude-501/s/246216150028/scratchpad")
SRC, OUT = S / "src", S / "out" / "mixed"
OUT.mkdir(parents=True, exist_ok=True)
N, SS, U = 1600, 2, 25
PAPERS = {  # ground, main, middle, pale
    "beige": ("#F1E9D6", "#161615", "#C3B797", "#DDD2B8"),
    "sage": ("#CFDDD0", "#161615", "#94AC99", "#B7CAB9"),
    "blush": ("#F3D6CC", "#161615", "#CF9D90", "#E4BCB0"),
    "black": ("#161615", "#FFF3DC", "#8B8677", "#34332F"),
}
YELLOW = "#FFCE00"
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def pal(paper):
    p = dict(zip("gmsq", map(rgb, PAPERS[paper])))
    p["y"] = rgb(YELLOW)
    return p


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def lum(im):
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def ramp(g, stops):
    """Continuous tone: g in 0..1 mapped through (position, colour) stops."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(g, xs, [s[1][c] for s in stops]) for c in range(3)], -1).astype(np.uint8)


def poster(g, cuts, cols):
    """Flat tone: g below cuts[0] gets cols[0], and so on."""
    out = np.zeros(g.shape + (3,), np.uint8)
    idx = np.digitize(g, cuts)
    for i, c in enumerate(cols):
        out[idx == i] = c
    return out


def clean(arr, size=7):
    """Remove specks from a flat-tone picture (mode filter on the palette image)."""
    im = Image.fromarray(arr).quantize(16, dither=Image.NONE)
    return np.asarray(im.filter(ImageFilter.ModeFilter(size)).convert("RGB"))


class Board:
    """The drawn layer. Units are the 25 px pixels of the approved drawings (64 x 64)."""

    def __init__(self, base, paper):
        self.p = pal(paper)
        self.im = Image.fromarray(base).resize((N * SS, N * SS), Image.LANCZOS) if base.shape[0] != N * SS else Image.fromarray(base)
        self.d = ImageDraw.Draw(self.im)

    def col(self, k):
        return self.p[k] if isinstance(k, str) else k

    def box(self, x, y, w=1, h=1, k="m"):
        s = U * SS
        self.d.rectangle([round(x * s), round(y * s), round((x + w) * s) - 1, round((y + h) * s) - 1], fill=self.col(k))

    def frame(self, x, y, w, h, k="m", t=1):
        self.box(x, y, w, t, k); self.box(x, y + h - t, w, t, k)
        self.box(x, y, t, h, k); self.box(x + w - t, y, t, h, k)

    def dot(self, x, y, r, k="m"):
        s = U * SS
        self.d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=self.col(k))

    def path(self, pts, k="m", t=1, step=2, snap=True):
        """Square pixels along straight segments, one every `step` units."""
        done = 0.0
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = max(abs(c - a), abs(d - b))
            i = (-done) % step
            while i <= n + 1e-6:
                x, y = a + (c - a) * i / n, b + (d - b) * i / n
                if snap:
                    x, y = round(x), round(y)
                self.box(x - t / 2 if not snap else x, y - t / 2 if not snap else y, t, t, k)
                i += step
            done += n

    def curve(self, p0, p1, p2, k="m", t=0.5, gap=1.4):
        """Dotted quadratic curve of small squares, evenly spaced."""
        pts = [tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p0, p1, p2)) for u in np.linspace(0, 1, 400)]
        acc, last = 0.0, pts[0]
        self.box(last[0] - t / 2, last[1] - t / 2, t, t, k)
        for q in pts[1:]:
            acc += math.dist(q, last); last = q
            if acc >= gap:
                self.box(q[0] - t / 2, q[1] - t / 2, t, t, k); acc = 0

    def ring(self, cx, cy, r, n, dr, k="m", phase=0.0):
        for i in range(n):
            a = 2 * math.pi * (i + phase) / n
            self.dot(cx + r * math.cos(a), cy + r * math.sin(a), dr, k)

    def save(self, name):
        out = self.im.resize((N, N), Image.LANCZOS)
        out.save(OUT / f"{name}.png")
        print("saved", name)


def square(im, cx, cy, half):
    """Crop a square from a PIL image (centre and half-size in source px)."""
    return im.crop((round(cx - half), round(cy - half), round(cx + half), round(cy + half)))


def up(g, size=N * SS):
    return np.asarray(Image.fromarray(g.astype(np.float32), "F").resize((size, size), Image.BICUBIC))


# ---------------------------------------------------------------------------
def kerala():
    """Is Kerala really credit-deficient? Real terrain (SRTM via AWS Terrain Tiles) and the real
    state outline (Natural Earth). Ten squares down the length of the state stand for every ten
    rupees deposited; three are yellow and arrive from across the sea: non-resident deposits."""
    p = pal("sage")
    el = np.load(SRC / "terrain" / "kerala.npy")              # lon 73.6-78.6, lat 7.9-13.0, z9 mercator
    H, W = el.shape
    z = 9
    def px(lon, lat):
        k = 2 ** z * 256
        X = (lon + 180) / 360 * k
        Y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * k
        X0 = (73.6 + 180) / 360 * k
        Y0 = (1 - math.asinh(math.tan(math.radians(13.0))) / math.pi) / 2 * k
        return X - X0, Y - Y0
    gj = json.load(open(SRC / "ne" / "admin1.geojson"))
    f = next(f for f in gj["features"] if f["properties"].get("name") == "Kerala")
    geom = f["geometry"]
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    for poly in polys:
        md.polygon([px(lon, lat) for lon, lat in poly[0]], fill=255)
    # square window: full width, rows trimmed
    top = (H - W) // 2
    el, mask = el[top:top + W], np.asarray(mask)[top:top + W]
    E = up(el)
    M = up(mask.astype(np.float32)) > 127
    land = E > 2
    base = np.zeros((N * SS, N * SS, 3), np.uint8)
    base[:] = p["g"]
    base[land] = p["q"]
    base[land & (E > 700)] = mix(p["q"], p["s"], 0.45)
    base[land & (E > 1500)] = mix(p["q"], p["s"], 0.8)
    kl = M & land
    base[kl] = p["s"]
    base[kl & (E > 120)] = mix(p["s"], p["m"], 0.28)
    base[kl & (E > 700)] = mix(p["s"], p["m"], 0.55)
    base[kl & (E > 1500)] = mix(p["s"], p["m"], 0.8)
    b = Board(base, "sage")
    # ten squares down the spine of the state
    ys, xs = np.nonzero(kl)
    y0, y1 = ys.min() / (U * SS), ys.max() / (U * SS)
    rows = np.linspace(y0 + 3.2, y1 - 4.2, 10)
    yellow = {2, 5, 8}
    spots = []
    for i, r in enumerate(rows):
        band = (ys > (r - 1) * U * SS) & (ys < (r + 1) * U * SS)
        cx = np.median(xs[band]) / (U * SS)
        x, y = round(cx - 1.5), round(r - 1.5)
        spots.append((x, y))
    for i, (x, y) in enumerate(spots):
        if i in yellow:
            b.curve((-2, y - 9 + i * 0.6), (x - 14, y - 9), (x - 1.2, y + 1.5), "y", 0.6, 1.5)
    for i, (x, y) in enumerate(spots):
        b.box(x - 0.4, y - 0.4, 3.8, 3.8, "g")
        b.box(x, y, 3, 3, "y" if i in yellow else "m")
    b.save("kerala")


def himalaya():
    """A narrow path for India and China. Real terrain: the plains pale, the plateau a middle
    shade, and the mountain wall between them black, found from how steep the ground is.
    Dotted routes stop at the wall; one narrow yellow path goes through."""
    p = pal("blush")
    el = np.load(SRC / "terrain" / "himalaya.npy")            # lon 72-98, lat 24-39, z7 mercator
    k = 2 ** 7 * 256
    X = lambda lon: (lon + 180) / 360 * k - (72 + 180) / 360 * k
    Y = lambda lat: (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * k - (1 - math.asinh(math.tan(math.radians(39))) / math.pi) / 2 * k
    x0, x1 = X(79.2), X(93.2)
    side = x1 - x0
    yc = Y(28.7)
    win = el[round(yc - side / 2):round(yc + side / 2), round(x0):round(x1)]
    lo, hi = float(win.min()), float(win.max())
    im8 = Image.fromarray(((win - lo) / (hi - lo) * 255).astype(np.uint8))
    relief = (np.asarray(im8.filter(ImageFilter.MaxFilter(9)), np.float32) - np.asarray(im8.filter(ImageFilter.MinFilter(9)), np.float32)) / 255 * (hi - lo)
    E, R = up(win), up(relief)
    base = np.zeros((N * SS, N * SS, 3), np.uint8)
    base[:] = p["g"]
    base[E > 500] = p["q"]
    base[E > 3600] = p["s"]
    base[(R > 1100) & (E > 500)] = mix(p["s"], p["m"], 0.45)
    base[(R > 1900) & (E > 900)] = p["m"]
    b = Board(clean(base, 9), "blush")
    to = lambda lon, lat: ((X(lon) - x0) / side * 64, (Y(lat) - (yc - side / 2)) / side * 64)
    # routes that stop at the wall
    for (a, c) in (((81.0, 25.6), (81.6, 28.3)), ((84.9, 25.2), (85.1, 27.3)), ((91.6, 25.3), (91.9, 26.9))):
        (ax, ay), (cx, cy) = to(*a), to(*c)
        b.path([(round(ax), round(ay)), (round(ax), round(cy))], "m", 1, 2)
        b.box(round(ax) - 1, round(cy) - 1, 3, 1, "m")
    # the one narrow path, stepped, through Sikkim to the plateau
    pts = [to(88.3, 25.0), to(88.3, 26.6), to(88.75, 26.6), to(88.75, 27.6), to(89.3, 27.6), to(89.3, 28.9), to(90.4, 28.9), to(90.4, 29.9)]
    pts = [(round(x), round(y)) for x, y in pts]
    for (a, c) in zip(pts, pts[1:]):
        xa, xb = sorted((a[0], c[0])); ya, yb = sorted((a[1], c[1]))
        b.box(xa - 0.35, ya - 0.35, xb - xa + 1.7, yb - ya + 1.7, "g")
    for (a, c) in zip(pts, pts[1:]):
        xa, xb = sorted((a[0], c[0])); ya, yb = sorted((a[1], c[1]))
        b.box(xa, ya, xb - xa + 1, yb - ya + 1, "y")
    for x, y in (pts[0], pts[-1]):
        b.box(x - 1.4, y - 1.4, 3.8, 3.8, "g"); b.box(x - 1, y - 1, 3, 3, "m"); b.box(x, y, 1, 1, "y")
    b.save("himalaya")


def hansalpur():
    """The Maruti Suzuki plant at Hansalpur. A Sentinel-2 picture of 27 December 2026, 10 km
    across, toned to night: fields dark, the plant's roofs yellow. Drawn: the 1 km and 4 km
    rings of the article, yellow near the plant and cream further out."""
    p = pal("black")
    im = Image.open(SRC / "s2" / "hansalpur" / "crop15km.png").convert("RGB")
    im = square(im, 750 + 10, 750 - 10, 500).resize((N * SS, N * SS), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = lum(im)
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    base = ramp(np.clip((g - 0.12) / 0.6, 0, 1) ** 1.05, [(0, p["g"]), (0.45, p["q"]), (0.8, mix(p["q"], p["s"], 0.55)), (1, p["s"])])
    sat = a.max(-1) - a.min(-1)
    roof = (g > 0.62) & (sat < 0.16)
    roof = np.asarray(Image.fromarray((roof * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255
    cx, cy = N * SS / 2, N * SS / 2
    yy, xx = np.mgrid[0:N * SS, 0:N * SS]
    d = np.hypot(xx - cx, yy - cy) / (N * SS / 10)             # km from the centre
    near = np.clip(1 - (d - 1.3) / 2.5, 0, 1)[..., None]
    lit = np.array(p["y"], np.float32) * near + np.array(p["m"], np.float32) * (1 - near)
    base = (base * (1 - roof[..., None]) + lit * roof[..., None]).astype(np.uint8)
    b = Board(base, "black")
    c = 32
    km = 6.4
    b.ring(c, c, 1 * km + 1.6, 40, 0.3, "y")
    b.ring(c, c, 1 * km + 2.9, 40, 0.2, "y", 0.5)
    b.ring(c, c, 2 * km + 1.2, 62, 0.2, mix(p["y"], p["m"], 0.35))
    b.ring(c, c, 3 * km + 0.6, 84, 0.2, mix(p["y"], p["m"], 0.65), 0.5)
    b.ring(c, c, 4 * km, 104, 0.3, "m")
    b.ring(c, c, 4 * km + 1.3, 104, 0.2, "m", 0.5)
    b.save("hansalpur")


def delhi():
    """Electricity outages in Delhi. An astronaut's photograph of Delhi at night (NASA, 2016),
    toned to the night paper. Drawn: three zones for three distribution companies, with blocks
    of the city switched off. One zone is yellow: the only company that counts consumers."""
    p = pal("black")
    im = Image.open(SRC / "commons" / "delhi47" / "image.jpg").convert("RGB")
    im = square(im, 1930, 1270, 1180).resize((N * SS, N * SS), Image.LANCZOS)
    g = lum(im)
    g = np.clip((g - 0.035) / 0.42, 0, 1) ** 0.72
    base = ramp(g, [(0, p["g"]), (0.25, p["q"]), (0.6, p["s"]), (1, p["m"])])
    b = Board(base, "black")
    zones = [((7, 21, 21, 21), "m", [(10, 25, 5, 4), (17, 33, 7, 5), (9, 35, 4, 3)]),
             ((36, 12, 21, 21), "m", [(40, 15, 6, 4), (47, 24, 6, 5), (39, 26, 4, 3)]),
             ((24, 37, 21, 21), "y", [(27, 41, 6, 5), (36, 49, 6, 4), (28, 51, 4, 3)])]
    for (x, y, w, h), k, cuts in zones:
        for (cx, cy, cw, ch) in cuts:
            b.box(cx, cy, cw, ch, "g")
            if k == "y":
                b.frame(cx, cy, cw, ch, "y", 0.5)
            else:
                for q in ((cx, cy), (cx + cw - 0.5, cy), (cx, cy + ch - 0.5), (cx + cw - 0.5, cy + ch - 0.5)):
                    b.box(q[0], q[1], 0.5, 0.5, "m")
        if k == "y":
            b.frame(x, y, w, h, "y", 0.5)
        else:
            b.path([(x, y), (x + w - 1, y), (x + w - 1, y + h - 1), (x, y + h - 1), (x, y)], "m", 0.5, 1.5, snap=False)
    b.save("delhi")


def bhadla():
    """Solar and batteries have beaten coal. A Sentinel-2 picture of the Bhadla solar park in
    Rajasthan, 12 km across: the panels black, the desert the paper. Drawn: the sun, and a row
    of batteries joined to the park; the batteries are yellow, the thing that made solar firm."""
    p = pal("beige")
    im = Image.open(SRC / "s2" / "bhadla" / "crop18km.png").convert("RGB")
    im = square(im, 1010, 880, 640).resize((N * SS, N * SS), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = lum(im)
    blue = a[..., 2] - (a[..., 0] + a[..., 1]) / 2
    panel = ((blue > -0.12) & (g < 0.62)) | (g < 0.40)
    panel = np.asarray(Image.fromarray((panel * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255 > 0.5
    gb = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255
    base = poster(gb, [0.60, 0.69], [p["s"], p["q"], p["g"]])
    base[panel] = p["m"]
    b = Board(clean(base, 9), "beige")
    # the sun, upper left: a disc with a dotted halo
    b.dot(53, 10, 4.3, "g"); b.dot(53, 10, 3.6, "y")
    b.ring(53, 10, 5.6, 22, 0.28, "y")
    # batteries, lower left: five containers, joined to the park by a dotted line
    x0, y0 = 5, 50
    b.box(x0 - 1, y0 - 1, 22, 8, "g")
    for i in range(5):
        b.box(x0 + i * 4, y0, 3, 5, "y")
        b.box(x0 + i * 4 + 1, y0 - 0.5, 1, 0.5, "y")
        b.box(x0 + i * 4 + 0.5, y0 + 1, 2, 0.5, "m"); b.box(x0 + i * 4 + 0.5, y0 + 2.25, 2, 0.5, "m")
    b.box(x0, y0 + 5.5, 19, 0.5, "m")
    b.path([(x0 + 19.5, y0 + 2.5), (33, y0 + 2.5), (33, 44)], "y", 0.6, 1.4, snap=False)
    b.save("bhadla")


def port():
    """Cross-border frictions. The Admiralty chart of the Port of Bombay, 1914 (public domain),
    printed in ink on the paper. Drawn: five ships, one for each kind of flow, heading for the
    docks; three are yellow and held outside: the flows where friction is rated high."""
    p = pal("blush")
    im = Image.open(SRC / "commons" / "chart" / "image.png").convert("L")
    im = square(im, 1860, 2800, 1150).resize((N * SS, N * SS), Image.LANCZOS)
    g = np.asarray(im, np.float32) / 255
    ink = np.clip((0.93 - g) / 0.55, 0, 1) ** 0.85
    base = ramp(ink, [(0, p["g"]), (0.35, p["q"]), (0.6, p["s"]), (1, p["m"])])
    b = Board(base, "blush")
    b.note = None
    return b


def court():
    """From statute to zero cost. A photograph of the Bombay High Court (Radoslaw Botev,
    CC BY 3.0 PL), reduced to the four tones of the paper. Drawn: the bill of costs, one line
    for each of twenty-five decisions; one is yellow, the one in twenty-five where costs were ordered."""
    p = pal("beige")
    im = Image.open(SRC / "commons" / "court" / "image.jpg").convert("RGB")
    im = square(im, 2240, 800, 760).resize((N * SS, N * SS), Image.LANCZOS)
    g = lum(im.filter(ImageFilter.GaussianBlur(3)))
    base = poster(g, [0.27, 0.50, 0.74], [p["m"], p["s"], p["q"], p["g"]])
    b = Board(clean(base, 11), "beige")
    return b


def finish_port(b):
    p = b.p
    ships = [(47, 14, "m", (30, 22)), (50, 25, "y", None), (52, 35, "y", None), (46, 45, "m", (31, 40)), (51, 53, "y", None)]
    for x, y, k, dock in ships:
        b.box(x - 0.6, y - 0.6, 7.2, 4.2, "g")
        b.box(x, y + 1, 6, 2, k); b.box(x + 1, y, 3, 1, k); b.box(x + 4, y - 0, 1, 1, k)
        if dock:
            b.path([(x - 1.5, y + 2), (dock[0], y + 2)], "m", 0.6, 1.5, snap=False)
        else:
            b.path([(x - 1.5, y + 2), (x - 6, y + 2)], "y", 0.6, 1.5, snap=False)
            b.box(x - 7.6, y + 0.2, 0.8, 3.6, "y")
    b.save("port")


def finish_court(b):
    x, y, w = 39, 8, 19
    b.box(x - 1, y - 1, w + 2, 50, "m")
    b.box(x - 0.4, y - 0.4, w + 0.8, 48.8, "g")
    b.box(x + 1, y + 1, 8, 1.4, "m")
    for i in range(25):
        yy = y + 4.2 + i * 1.72
        k = "y" if i == 16 else "m"
        ln = (11, 9, 12, 8, 10)[i % 5]
        if k == "y":
            b.box(x + 0.4, yy - 0.3, w - 0.8, 1.5, "y")
            b.box(x + 1, yy, ln, 0.9, "m"); b.box(x + w - 5, yy, 4, 0.9, "m")
        else:
            b.box(x + 1, yy, ln, 0.9, k); b.box(x + w - 2, yy, 0.9, 0.9, "m")
    b.save("court")


ALL = {"kerala": kerala, "himalaya": himalaya, "hansalpur": hansalpur, "delhi": delhi, "bhadla": bhadla,
       "port": lambda: finish_port(port()), "court": lambda: finish_court(court())}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
