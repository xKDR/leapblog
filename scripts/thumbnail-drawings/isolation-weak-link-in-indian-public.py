"""Thumbnail for "Isolation: A weak link in Indian public health" (2020-03-29).

Shows: a hospital ward drawn in 1886, one open hall with bed after bed. A dotted outline marks the room
that is not there.

Yellow: the bed in front, of the person who is ill, and the missing room around it. The article: "Such a
recipe for isolation has been designed for countries where the number of members living in a dwelling
unit is low" and "self-isolation at home will not work for most people in India."

The real picture: a ward in the Hopital Saint-Louis, Paris, drawn by Rene Maurice Fath, 1886, Musee
Carnavalet, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:L%27h%C3%B4pital_Saint-Louis._Une_salle_du_rez-de-chauss%C3%A9e_(hommes)._D.12596.jpg

Illustrative: the ward is in Paris, not India, and the article is mostly about homes. The front bed was
redrawn in clean lines. Small figures in the drawing are painted out. The wide picture shows more of the
ward to the right and less of the vault; the foot of the bed runs off its lower edge.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/03/isolation-weak-link-in-indian-public"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A ward in the Hôpital Saint-Louis, Paris, drawn by René Maurice Fath, 1886, Musée Carnavalet, CC0, via Wikimedia Commons, changed."
ALT = "A long open hospital ward of beds, with the nearest bed in yellow and a dotted yellow outline of a room that is not there."

WORK = tl.CACHE / "isolation-weak-link-in-indian-public"
WARD = "File:L'hôpital Saint-Louis. Une salle du rez-de-chaussée (hommes). D.12596.jpg"
# the bed in front, traced on a copy 1920 pixels wide
BED = [(70, 1210), (110, 1196), (180, 1180), (200, 1164), (255, 1160), (320, 1180), (385, 1225), (420, 1270), (460, 1290), (520, 1302),
       (700, 1296), (850, 1302), (895, 1312), (960, 1300), (1100, 1296), (1230, 1284), (1290, 1310), (1360, 1345), (1425, 1385),
       (1432, 1440), (1428, 1580), (70, 1580)]

PILLOW = [(100, 1226), (175, 1180), (255, 1160), (330, 1182), (400, 1240), (474, 1296), (400, 1346), (262, 1372), (160, 1310)]


def soft_line(pts, n=14):
    """A smooth closed curve through the points."""
    m, out = len(pts), []
    for i in range(m):
        a, b, c, d = (np.array(pts[(i + j) % m], float) for j in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    return out

# figures in the drawing that are painted out: (left, top, right, bottom) and where the patch is taken from
FIGURES = (((538, 930, 614, 1002), (640, 1002)), ((826, 888, 905, 1058), (907, 888)),
           ((1298, 890, 1352, 1002), (1298, 1010)), ((770, 950, 826, 1012), (770, 880)))
MORE = (((1655, 950, 1765, 1040), (1655, 845)),)           # the patient in the next bay, seen only in the wide picture

# the part of the drawing shown (left, top, width), and the dotted outline, in cells: three sides of a room
LAYOUT = {"square": (74, 330, 1400, (((3, 34.5), (3, 9)), ((3, 9), (59.6, 9)), ((59.6, 9), (59.6, 38)))),
          "wide": (70, 622, 1785, (((3, 17.15), (3, 3)), ((3, 3), (59.6, 3)), ((59.6, 3), (59.6, 28.5))))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    x0, y0, side, walls = LAYOUT[shape]
    wide_px, tall_px = b.im.size
    tall = round(side * tall_px / wide_px)
    im = tl.commons(WARD, WORK, 1920).convert("L")
    a = np.asarray(im, np.float32) / 255
    a = a.copy()
    for (l, t, r, e), (fx, fy) in FIGURES + (MORE if shape == "wide" else ()):
        a[t:e, l:r] = a[fy:fy + e - t, fx:fx + r - l]
    k = 3200 / side
    g = np.asarray(Image.fromarray((a[y0:y0 + tall, x0:x0 + side] * 255).astype(np.uint8)).resize((wide_px, tall_px), Image.BICUBIC), np.float32) / 255
    broad = tl.soft(g, 220)
    near = tl.soft(g, 9)
    g = np.clip(near + .45 * (.48 - broad), 0, 1)             # lift the dark corners, so that the beds can be seen
    dark = tl.mix(p["m"], p["s"], .5)
    out = tl.clean(tl.poster(g, (.30, .42, .54, .68), (p["m"], dark, p["s"], p["q"], p["g"])), 19)
    art = Image.fromarray(out)
    d = ImageDraw.Draw(art)
    at = lambda pts: [((x - x0) * k, (y - y0) * k) for x, y in pts]
    d.rectangle([*at([(290, 1560)])[0], *at([(610, 1664)])[0]], fill=p["m"])
    d.polygon(at(BED), fill=p["y"])
    pillow = soft_line(PILLOW)
    d.polygon(at(pillow), fill=p["g"])
    def stroke(pts, w):                                       # the lines of the bed, redrawn clean
        pts = at(pts)
        d.line(pts, fill=p["m"], width=w, joint="curve")
        for x, y in pts:
            d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=p["m"])
    stroke(pillow + pillow[:1], 16)
    stroke([(700, 1300), (640, 1372), (604, 1420), (594, 1500), (592, 1580)], 16)               # where the sheet is turned down
    stroke([(60, 1580), (1440, 1580)], 24)
    for x, y in ((1310, 1206), (1342, 1214), (1374, 1222), (1406, 1230)):
        stroke([(x, y), (x, 1318 + (x - 1310) * .6)], 12)
    stroke([(1302, 1200), (1444, 1238)], 24); stroke([(1444, 1238), (1440, 1725)], 30)
    b.ground(art)
    for pts in walls:                                         # the room that is not there
        b.path(pts, "y", 1.4, 2.83)
    return b.image()
