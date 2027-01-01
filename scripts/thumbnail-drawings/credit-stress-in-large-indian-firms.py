"""Thumbnail for "Credit stress in large Indian firms" (2018-11-21).

Shows: a great brick mill from an old print, chained to a coin as heavy as the works: a large firm tied
down by its debt.

Yellow: the coin, which is the debt. The finding: "Bank debt in stressed firms is about 60% of total bank
debt seen in the sample."

The real picture: Barbour's flax thread works, Paterson, New Jersey, an undated print, probably by the
American Photo-Litho Co., Library of Congress, public domain, Wikimedia Commons. The people, carts, hills
and sky are cut away.
https://commons.wikimedia.org/wiki/File:Barbour%27s_flax_thread_works._Patterson,_New_Jersey_LCCN2003677875.jpg

Illustrative: the mill is in New Jersey, not India, and stands for any large firm. The picture shows the
burden of debt and not the share of 60 per cent. In the wide picture the chain runs below the works to a
coin beside them.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/11/credit-stress-in-large-indian-firms"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Barbour's flax thread works, Paterson, New Jersey. Undated print, probably by the American Photo-Litho Co., Library of Congress, public domain, via Wikimedia Commons, changed."
ALT = "An old print of a large mill with a tall chimney, chained to a huge yellow coin."

WORK = tl.CACHE / "credit-stress-in-large-indian-firms"
S = tl.U * tl.SS


def link(b, x, y, a, l=5.4, h=2.9, t=.85, side=False):
    """One link of a chain, lying at angle a (degrees); side = seen edge on."""
    r = math.radians(a)
    R = lambda u, v: (x + u * math.cos(r) - v * math.sin(r), y + u * math.sin(r) + v * math.cos(r))
    if side:
        b.line([R(-l / 2 + .6, 0), R(l / 2 - .6, 0)], 1.1)
        return
    q = (l - h) / 2
    pts = [R(q + h / 2 * math.cos(u), h / 2 * math.sin(u)) for u in np.linspace(-math.pi / 2, math.pi / 2, 30)]
    pts += [R(-q + h / 2 * math.cos(u), h / 2 * math.sin(u)) for u in np.linspace(math.pi / 2, 3 * math.pi / 2, 30)]
    b.line(pts + pts[:2], t)


# the mill and its smoke, without the people, carts and hills: pixels of the window WINDOW at 1920 wide
MILL = [(72, 803), (75, 632), (145, 597), (180, 605), (328, 600), (336, 100), (338, 60), (380, 42), (460, 45), (500, 36), (600, 45), (632, 52),
        (636, 90), (630, 122), (560, 115), (440, 118), (388, 108), (384, 590), (400, 600), (440, 584), (480, 600), (600, 583), (683, 568),
        (700, 583), (1000, 573), (1036, 556), (1050, 570), (1193, 566), (1190, 525), (1245, 484), (1297, 530), (1293, 562), (1365, 557), (1383, 625),
        (1379, 850), (1290, 903), (1276, 919), (1188, 912), (1184, 884), (1050, 885), (870, 870), (705, 858), (585, 892), (425, 880), (360, 868),
        (301, 862), (304, 822), (260, 815), (228, 800)]
WINDOW = (225, 165, 1650, 1140)


# cells across for the works' 1310 pixels, their left edge and chimney top; the coin's middle and radius;
# the plate on the wall and the links of the chain (middle and angle)
LAYOUT = {"square": (56, 4, 5, 45.5, 49.5, 9.5, (17.4, 39.6), ((19.3, 44.2, 84), (20.9, 48, 50), (24.9, 50.7, 18), (29.6, 51.6, 2), (34, 50.6, -22))),
          "wide": (40, 2, 2.5, 53.5, 26, 9, (25.8, 26), ((29.3, 30.2, 48), (32.8, 32.6, 18), (37.1, 33.1, -4), (41.1, 31.7, -36), (43.4, 28.8, -66)))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    across, x0, y0, cx, cy, r, plate, links = LAYOUT[shape]
    im = tl.commons("File:Barbour's flax thread works. Patterson, New Jersey LCCN2003677875.jpg", WORK, 1920)
    k = im.width / 1920
    im = im.crop([round(v * k) for v in WINDOW])
    c = 1310 / across                                                # pixels of the window in one cell
    size = (round(1425 / c * S), round(975 / c * S))
    im = im.resize(size, Image.LANCZOS)
    q = size[0] / 1425
    u = across / 56
    odd = lambda n: max(3, round(n * u) // 2 * 2 + 1)
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon([(x * q, y * q) for x, y in MILL], fill=255)
    g = tl.lum(im.filter(ImageFilter.GaussianBlur(3 * u)))
    art = tl.clean(tl.poster(g, (.36, .50, .66), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"])), odd(7))
    high = np.arange(size[1])[:, None] < 540 * q                     # the chimney and its smoke: leave out the sky round them
    stack = (abs(np.arange(size[0])[None, :] - 363 * q) < 23 * q) & (np.arange(size[1])[:, None] > 112 * q)
    m = Image.fromarray(np.where(high & ~stack & (tl.soft(g, 5 * u) > .60), 0, np.asarray(m)).astype(np.uint8))
    left, top = x0 - 72 / c, y0 - 36 / c
    b.box(0, top + 800 / c, 64, 64, "q")                             # the yard
    b.im.paste(Image.fromarray(art), (round(left * S), round(top * S)), m)
    b.dot(cx, cy, r + .8, "q"); b.dot(cx, cy, r, "y")
    for i in range(20):                                              # the milled rim
        a = 2 * math.pi * (i + .5) / 20
        b.box(cx + 7 * r / 9.5 * math.cos(a) - .45, cy + 7 * r / 9.5 * math.sin(a) - .45, .9, .9)
    b.box(cx - r - 1, cy - 1.8, 2.6, 3.6)
    b.box(*plate, 3.8, 2.8)                                          # the plate on the wall
    for one in links:
        x, y, t = one
        link(b, x, y, t, l=5.6, h=3, t=.9)
    return b.image()
