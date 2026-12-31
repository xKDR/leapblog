"""The usefulness of the CMIE household survey data for electricity research in India (8 May 2024).

Shows   Tamil Nadu with its hills, coast and lines of 230 kV and above, nine homes on it, and in the sea two stacks of
        coins: a home's average monthly spending on electricity before and after the subsidy of June 2016.
Yellow  Spending after the subsidy: five coins against eight, one coin for about Rs 40.
Finding "The mean electricity expenditure went down from INR 313 to INR 192." 313/40 is 7.8 and 192/40 is 4.8.
Picture Terrain Tiles on AWS (NASA SRTM and other open data); outline of Tamil Nadu from Natural Earth (public domain);
        power lines from OpenStreetMap (ODbL).
Illustrative  The homes are placed by eye and are not survey points; their kinds mean nothing. Only the first of the
        article's four price changes is shown. The article does not map the grid; the lines were mapped by volunteers.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw

FOLDER = "2024/05/the-usefulness-of-cmie-household-survey"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Tamil Nadu and its high-voltage grid. Power lines: OpenStreetMap contributors. Outline: Natural Earth. Terrain: Mapzen terrain tiles, from NASA SRTM and other open data."
ALT = "A map of Tamil Nadu with nine homes among its power lines, beside a stack of eight black coins and a shorter stack of five yellow ones."
WORK = thumblib.CACHE / "the-usefulness-of-cmie-household-survey"
S = thumblib.U * thumblib.SS

# longitude, latitude, kind of home
HOMES = ((79.95, 12.95, 1), (78.95, 12.35, 0), (78.0, 11.8, 3), (77.05, 11.2, 1), (78.4, 10.95, 2), (79.35, 10.6, 0),
         (77.75, 10.1, 3), (78.75, 10.0, 1), (77.75, 9.05, 0))
# the window: longitude, latitude, width in degrees; line widths for 400 kV and 230 kV; width of a home;
# coins: left edge, step across, top of the lowest, step up, width, height, corner; the shelf: x, y, width, height
LAYOUT = {"square": ((79.55, 10.75, 6.7), 11, 7, 6.4, (41, 10.3, 34, 3.5, 9.3, 3, .5), (40, 37.8, 21.6, .9)),
          "wide": ((80.6, 10.86, 10.5), 8, 5, 4.05, (39.5, 11, 28.2, 3.5, 10, 3, .5), (38.4, 32, 23.2, .9))}


def coin(b, x, y, w, h, k, n):
    """A coin seen from the side: a slab with its corners stepped off."""
    b.box(x + n, y, w - 2 * n, h, k)
    b.box(x, y + n, w, h - 2 * n, k)
    m = max(3, round(w / 2.6))
    for i in range(m):
        b.box(x + w * (i + 1) / (m + 1) - .25, y + h * .28, .5, h * .44, "m" if k == "y" else "g")


def house(b, x, base, w, kind):
    """An Indian home w cells wide, standing on base, x its centre: 0 tiled roof, 1 flat roof with a water tank,
    2 thatched hut, 3 two floors."""
    u = w / 10
    B = lambda i, j, a, c, q="m": b.box(x - w / 2 + i * u, base - (j + c) * u, a * u, c * u, q)      # j up from base
    if kind == 0:
        b.poly([(x - 5.4 * u, base - 5 * u), (x - 3 * u, base - 8.6 * u), (x + 3 * u, base - 8.6 * u), (x + 5.4 * u, base - 5 * u)])
        B(.6, 0, 8.8, 5.1); B(4, 0, 2, 3.4, "g"); B(1.7, 1.5, 1.5, 1.7, "g"); B(6.8, 1.5, 1.5, 1.7, "g")
    elif kind == 1:
        B(.4, 0, 9.2, 6.4); B(0, 6.2, 10, 1); B(6.2, 7.2, 2.6, 2.1)
        B(1.6, 0, 2, 3.6, "g"); B(5, 2, 3.2, 2, "g")
    elif kind == 2:
        b.poly([(x - 5.4 * u, base - 3.4 * u), (x, base - 9 * u), (x + 5.4 * u, base - 3.4 * u)])
        B(1.4, 0, 7.2, 3.6); B(4, 0, 2, 2.9, "g")
    else:
        B(1, 0, 8, 9.4); B(.3, 9.2, 9.4, .9); B(.3, 4.5, 9.4, .8)
        B(4.1, 0, 1.8, 3.2, "g"); B(2.1, 6.2, 1.7, 1.8, "g"); B(6.2, 6.2, 1.7, 1.8, "g")
        B(2, 1.4, 1.4, 1.6, "g"); B(6.7, 1.4, 1.4, 1.6, "g")


def draw(shape):
    window, thick, thin, w, (cx, across, low, up, cw, ch, n), shelf = LAYOUT[shape]
    b = thumblib.Board(shape, PAPER)
    p = b.p
    t = thumblib.terrain(*window, shape, WORK)
    inside = b.fit(t.mask(thumblib.outline("Tamil Nadu", WORK)).astype(np.float32)) > .5
    el = b.fit(t.el)
    land = el > 1
    base = np.zeros(el.shape + (3,), np.uint8)
    base[:] = p["g"]; base[land] = p["q"]
    state = inside & land
    base[state] = p["s"]
    base[state & (el > 700)] = thumblib.mix(p["s"], p["m"], .22)
    b.ground(thumblib.clean(base, 9))
    grid = thumblib.powerlines(75.37, 7.96, 81.23, 13.74, "square", WORK, kv=230)
    m = Image.new("L", b.im.size, 0)
    d = ImageDraw.Draw(m)
    for kv, pts in grid.lines:
        d.line([(x * S, y * S) for x, y in (t.to(*q) for q in pts)], fill=255, width=thick if kv >= 400 else thin, joint="curve")
    b.im.paste(p["m"], (0, 0), Image.fromarray(((np.asarray(m) > 0) & state).astype(np.uint8) * 255))
    b.d = ImageDraw.Draw(b.im)
    e = w / 6.4
    for lon, lat, kind in HOMES:
        x, y = t.to(lon, lat)
        b.box(x - w / 2 - .7 * e, y - 6.4 * e, w + 1.4 * e, 7.6 * e, "g")
        house(b, x, y + .6 * e, w, kind)
    for c, count in enumerate((8, 5)):
        for i in range(count):
            coin(b, cx + c * across, low - i * up, cw, ch, "y" if c else "m", n)
    b.box(*shelf)
    return b.image()
