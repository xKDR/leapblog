"""The Indian bankruptcy reform: Old defaults vs. recent ones (11 April 2019).

Shows: an abandoned factory, in front of it a sale board with an auctioneer's hammer, and below ten squares
for ten old firms.
Yellow: the sale board, and nine of the ten squares: old firms that went into liquidation.
Finding: Table 1: of the legacy (BIFR) cases that were decided, 220 were liquidated and 28 resolved, so
about nine in ten (88.7 per cent) were liquidated.
The real picture: "Abandoned factory - panoramio (13)", photograph by Piotr Kubowicz, 2011, CC BY 3.0, Wikimedia
Commons. Taken in Krakow, Poland (the file page's tags, category Prefabet Krakow, and coordinates). https://commons.wikimedia.org/wiki/File:Abandoned_factory_-_panoramio_(13).jpg
Illustrative: the factory stands for an old, failed firm. It is in Poland, not India, and is none of the
firms in the article. The picture shows the old cases only.
Changed: flat tones, the clouds removed.
"""
import pathlib
import sys
import math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/04/the-indian-bankruptcy-reform-old"
PAPER = "beige"
KIND = "real picture"
CREDIT = "An abandoned factory in Kraków, Poland. Photograph by Piotr Kubowicz, 2011, CC BY 3.0, via Wikimedia Commons, changed."
ALT = "An abandoned factory with a yellow sale board in front and ten squares below, nine of them yellow."
WORK = tl.CACHE / "the-indian-bankruptcy-reform-old"


def gavel(b, cx, cy, u, k="m"):
    """An auctioneer's hammer coming down on its block. cx, cy: the middle of its head."""
    r = math.sqrt(.5)
    T = lambda p, q: (cx + (p * r + q * r) * u, cy + (-p * r + q * r) * u)       # p along the head, q along the handle
    bar = lambda p0, p1, q0, q1: b.poly([T(p0, q0), T(p1, q0), T(p1, q1), T(p0, q1)], k)
    bar(-2.9, 2.9, -2, 2)
    bar(-4.5, -3.4, -2.6, 2.6); bar(3.4, 4.5, -2.6, 2.6)
    bar(-.75, .75, 2, 11)
    b.box(cx - 5.6 * u, cy + 6.4 * u, 8 * u, 1.5 * u, k)


def factory(p):
    """The photograph in flat tones, from 128 source px above the square's crop to its foot: 3200 x 3520."""
    src = tl.commons("File:Abandoned factory - panoramio (13).jpg", WORK, 1280)
    im = src.crop((0, 500, 1280, 1780)).resize((3200, 3200), Image.LANCZOS)
    light = tl.lum(im)
    yy = np.mgrid[0:3200, 0:3200][0]
    low = np.clip((yy - 2050) / 200, 0, 1)                # the bushes at the foot are made quieter than the walls
    g = tl.soft(light, 6) * (1 - low) + tl.soft(light, 17) * low
    out = tl.clean(tl.poster(g, (.24, .42, .6), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["q"])), 15)
    m = Image.new("L", (1600, 1600), 0)                   # the sky, without its clouds
    d = ImageDraw.Draw(m)
    for area in (((0, 0), (1600, 0), (1600, 958), (1400, 885), (1310, 850), (1060, 745), (1055, 566), (1076, 548), (1050, 524), (550, 421), (440, 421),
                  (440, 220), (365, 220), (365, 424), (262, 430), (262, 480), (270, 485), (270, 604), (216, 604), (216, 640), (270, 640), (266, 1003), (0, 1032)),
                 ((1056, 840), (1308, 934), (1300, 1096), (1060, 1076)), ((1396, 970), (1420, 975), (1420, 1100), (1390, 1108))):
        d.polygon(area, fill=255)
    d.rectangle([1327, 285, 1392, 1120], fill=0)
    sky = np.asarray(m.resize((3200, 3200))) > 127
    out[sky] = p["g"]
    for x0, y0, x1, y1 in ((366, 218, 442, 422), (214, 602, 272, 642), (262, 428, 300, 442), (1326, 284, 1394, 840)):
        part = out[y0 * 2:y1 * 2, x0 * 2:x1 * 2]          # no pale fringe round the thin parts
        part[(part == np.array(p["q"])).all(-1)] = p["g"]
    sky_above = np.full((320, 3200, 3), p["g"], np.uint8)   # above the square's crop there is sky only
    return np.concatenate([sky_above, out])


def draw(shape):
    b = tl.Board(shape, PAPER)
    S = tl.U * tl.SS
    out = factory(b.p)
    if shape == "square":
        b.ground(out[320:])
        band, sq, (x, y) = 58.5, 60, (6, 34)
    else:                                                  # the whole height of the building, on the right
        part = Image.fromarray(out[:2880]).resize((40 * S, 36 * S), Image.LANCZOS)
        b.im.paste(part, (24 * S, 0))
        b.d = ImageDraw.Draw(b.im)
        band, sq, (x, y) = 31.8, 32.8, (5, 9.8)
    b.box(0, band, 64, b.rows - band, "m")
    for i in range(10):                                    # of ten old firms, nine were closed for good
        b.box(11.9 + i * 4.2, sq, 2.4, 2.4, "y" if i < 9 else "s")
    w, h = 22, 20                                          # the sale board
    for px in (x + 3, x + w - 4.6):
        b.box(px, y + h, 1.6, 5 if shape == "square" else band - y - h, "m")
    b.box(x - .8, y - .8, w + 1.6, h + 1.6, "g")
    b.box(x, y, w, h, "m"); b.box(x + 1, y + 1, w - 2, h - 2, "y")
    gavel(b, x + 9.1, y + 7.9, 1.12)
    return b.image()
