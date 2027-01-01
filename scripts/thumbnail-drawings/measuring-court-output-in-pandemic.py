"""Thumbnail for "Measuring court output in the pandemic: Evidence from India's largest commercial tribunal" (2020-09-11).

Shows: an empty courtroom with the scales of justice on its wall. In front stand five seats: one is
there, and four are only dotted outlines.

Yellow: the one seat in five, for the fifth of its output that the tribunal had got back by June 2020.
The article: "court capacity even in the unlock period is around 19% of pre-lockdown capacity." One in
five is 20 per cent, so the count is rounded.

The real picture: the courtroom of the U.S. Courthouse in Toledo, Ohio. Photograph by Carol M.
Highsmith, 2007, Library of Congress, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Courtroom,_U.S._Courthouse,_Toledo,_Ohio_LCCN2010718802.tif

Illustrative: the room stands for a court and is not the tribunal. The seal on its wall is covered by
drawn scales, its hanging lamps are painted out, and the rail in front is made flat. The wide picture
shows more of the room, and there the two flags beside the bench are painted out too.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/09/measuring-court-output-in-pandemic"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Courtroom, U.S. Courthouse, Toledo, Ohio. Photograph by Carol M. Highsmith, 2007, Library of Congress, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "An empty courtroom with the scales of justice on its wall and five seats in front, one yellow and four only dotted outlines."

WORK = tl.CACHE / "measuring-court-output-in-pandemic"
S = tl.U * tl.SS
TONES = (.15, .25, .36)

# parts of the photograph made flat, on the copy 1280 pixels wide: left, top, right, bottom, brightness
FLAT = {"square": ((330, 220, 392, 261, .5), (849, 220, 910, 262, .5),       # the two lamps the edge would cut
                   (330, 228, 489, 424, .5), (753, 228, 910, 431, .5),       # the small lamps: flat wall
                   (540, 195, 701, 422, .05)),                               # the seal on the dark panel
        "wide": ((160, 195, 489, 420, .5), (753, 195, 1080, 420, .5),        # lamps and flags: flat wall
                 (284, 415, 489, 429, .5), (753, 415, 957, 429, .5),
                 (160, 420, 335, 583, .05), (905, 420, 1080, 536, .05),      # the flags below it, on the dark panels
                 (918, 530, 942, 604, .05),
                 (275, 434, 284, 583, .2), (957, 434, 966, 536, .2),         # the two corners of the room
                 (540, 195, 701, 422, .05))}
# the marble beside the panel, and in the wide picture that of the two corner pilasters
PILASTERS = {"square": ((496, 529), (711, 745)), "wide": ((496, 529), (711, 745), (209, 262), (979, 1032))}
# left, top, right, bottom of the part used; the backs of the chairs at the table, in cells: (left, right) each, top, bottom,
# corner; the scales: top, size; the rail: top; the seats: first, step, top, size
LAYOUT = {"square": ((335, 228, 907, 800), (((24.1, 34.3), (38.5, 48.6), (52.6, 62.5)), 40.9, 51, 1.6), (4, .9), 50, (6.5, 11, 53, 1)),
          "wide": ((173, 246, 1069, 750), (((1.4, 8.1), (26.9, 33.5), (36.1, 42.6), (45.1, 51.6)), 24.4, 30, 1), (1.5, .62), 27, (6.4, 11.45, 28.6, .76))}


def chair(b, x, y, k, dotted=False, s=1):
    """A seat seen from behind, 7 cells wide and 8 high, s times its size; only its outline in dots when nobody sits in it."""
    if not dotted:
        b.box(x + 1 * s, y, 5 * s, 1 * s, k)
        b.box(x, y + 1 * s, 7 * s, 4.6 * s, k)
        b.box(x - .6 * s, y + 6.3 * s, 8.2 * s, 1.7 * s, k)
        return
    t = .7 * s
    for i in range(6):
        b.box(x + i * 1.26 * s, y, t, t, k)
        b.box(x + i * 1.26 * s, y + 7.3 * s, t, t, k)
    for j in range(1, 6):
        b.box(x, y + j * 1.217 * s, t, t, k)
        b.box(x + 6.3 * s, y + j * 1.217 * s, t, t, k)


def scales(b, cx, top, u, k):
    """The scales of justice, 13 units wide and 16 high."""
    def X(v): return cx + v * u
    def Y(v): return top + v * u
    b.box(X(-.45), Y(0), .9 * u, 14 * u, k)
    b.box(X(-3.2), Y(14), 6.4 * u, 1.1 * u, k)
    b.box(X(-6), Y(2), 12 * u, .9 * u, k)
    for s in (-1, 1):
        c = 5.4 * s
        b.line([(X(c), Y(2.5)), (X(c - 2.2), Y(8))], .35 * u, k)
        b.line([(X(c), Y(2.5)), (X(c + 2.2), Y(8))], .35 * u, k)
        b.d.pieslice([X(c - 2.7) * S, Y(5.4) * S, X(c + 2.7) * S, Y(10.6) * S], 0, 180, fill=b.col(k))


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    (left, top, right, bottom), backs, (stop, u), rail, (sx, step, sy, size) = LAYOUT[shape]
    n, m = b.w * tl.SS, b.h * tl.SS
    k = n / (right - left)
    im = tl.commons("File:Courtroom, U.S. Courthouse, Toledo, Ohio LCCN2010718802.tif", WORK, 1280)
    im = im.crop((left, top, right, bottom)).resize((n, m), Image.LANCZOS)
    d = Image.fromarray(tl.soft(tl.lum(im), 4), "F")
    for x0, y0, x1, y1, v in FLAT[shape]:
        ImageDraw.Draw(d).rectangle([(x0 - left) * k, (y0 - top) * k, (x1 - left) * k, (y1 - top) * k], fill=v)
    for x0, x1 in PILASTERS[shape]:
        ImageDraw.Draw(d).rectangle([(x0 - left) * k, 0, (x1 - left) * k, ((427 if 489 < x0 < 753 else 417) - top) * k], fill=.3)
    g = np.asarray(d)
    seat = Image.new("L", (n, m), 0)                 # the backs of the chairs: one flat tone
    for x0, x1 in backs[0]:
        ImageDraw.Draw(seat).rounded_rectangle([x0 * S, backs[1] * S, x1 * S, backs[2] * S], backs[3] * S, fill=255)
    g = np.where((np.asarray(seat) > 127) & (g < .24), np.float32(.2), g)
    b.ground(tl.clean(tl.poster(g, TONES, (p["m"], p["s"], p["q"], p["g"])), 11))
    scales(b, 31.95 if shape == "square" else (620.5 - left) * k / S, stop, u, "g")
    b.box(0, rail, 64, b.rows - rail + 1, "m")       # the rail in front of the public, flat
    for i in range(5):
        chair(b, sx + i * step, sy, "y" if i == 0 else "g", dotted=i > 0, s=size)
    return b.image()
