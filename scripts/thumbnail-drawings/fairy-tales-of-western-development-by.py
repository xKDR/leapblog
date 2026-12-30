"""Fairy Tales of Western Development, by Yuen Yuen Ang: a review.

Shows: a closed book, our own drawing, seen straight on. Its cover carries the real hills
of New York State and the route of the Erie Canal, with squares at Buffalo, Rochester,
Syracuse, Utica and Albany. Two plain bars stand for a title. The square is an upright
book; the wide one is a book of the wide kind with the same cover.
Yellow: the canal, for income a state earned without a tax.
Finding: American states "earned income from canal tolls, dividends on bank stock, and
land sales, alongside indirect taxes on business. Rising asset income allowed many states
to reduce or eliminate their state property taxes." (index.qmd, on Wallis's history, which
Ang cites.)
Picture from: Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM; open data;
https://registry.opendata.aws/terrain-tiles/. No border is drawn.
Not from the article: it speaks of canals and tolls but does not name this canal, which is
our example. That the canal's tolls repaid the state's debt was checked on Wikipedia
("Erie Canal"). This is not the cover of a real book: the work reviewed is an essay.
Simplified: the canal is drawn as straight runs between seventeen towns on its old route,
much wider than life. The towns' positions were checked against OpenStreetMap and agree to
within the width of the line; the route between them was not checked.
"""
import pathlib
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/10/fairy-tales-of-western-development-by"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Terrain of New York State, with the route of the Erie Canal. "
          "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data.")
ALT = ("A closed book whose cover carries a map of the hills of New York State, "
       "with the Erie Canal crossing it in yellow.")

WORK = tl.CACHE / "fairy-tales-of-western-development-by"
S = tl.U * tl.SS                                                # one cell, in drawing pixels
# Albany, Cohoes, Schenectady, Amsterdam, Little Falls, Utica, Rome, Canastota, Syracuse,
# Weedsport, Lyons, Palmyra, Rochester, Brockport, Lockport, Tonawanda, Buffalo
TOWNS = [(-73.75, 42.65), (-73.72, 42.78), (-73.94, 42.81), (-74.19, 42.94), (-74.86, 43.04), (-75.23, 43.10),
         (-75.46, 43.21), (-75.75, 43.08), (-76.15, 43.05), (-76.57, 43.04), (-76.99, 43.06), (-77.23, 43.06),
         (-77.61, 43.13), (-77.94, 43.21), (-78.69, 43.17), (-78.82, 43.04), (-78.88, 42.88)]
MARKED = (0, 5, 8, 12, 16)                                      # Albany, Utica, Syracuse, Rochester, Buffalo


def land(p):
    """The hills in the paper's flat tones, drawn 64 cells wide, and a way to place towns on them."""
    t = tl.terrain(-76.3, 42.8, 7.0, "square", WORK)
    a = tl.poster(tl.Board("square", PAPER).fit(t.el), [76, 200, 420, 620],
                  [p["g"], p["q"], tl.mix(p["q"], p["s"], .6), p["s"], tl.mix(p["s"], p["m"], .55)])
    return Image.fromarray(tl.clean(a, 13)), t


def lay(b, im, t, src, dst):
    """Put the part `src` (x, y, w in map cells) of the land into the box `dst` (x, y, w, h), and give the canal's points there."""
    x, y, w = src
    X, Y, W, H = dst
    k = W / w
    part = im.crop([round(v * S) for v in (x, y, x + w, y + H / k)]).resize((round(W * S), round(H * S)), Image.LANCZOS)
    b.im.paste(part, (round(X * S), round(Y * S)))
    return [(X + (u - x) * k, Y + (v - y) * k) for u, v in (t.to(*q) for q in TOWNS)]


def canal(b, pts, w=2.2, ends=1.8, mid=1.1):
    b.line(pts, w + .9, "g")
    b.line(pts, w, "y")
    for i in MARKED:
        h = ends if i in (0, 16) else mid
        x, y = pts[i]
        b.box(x - h - .4, y - h - .4, 2 * h + .8, 2 * h + .8, "g")
        b.box(x - h, y - h, 2 * h, 2 * h, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    im, t = land(b.p)
    if shape == "square":
        b.box(9, 4, 46, 56, "m")                                # the boards
        b.box(14, 56, 41, 3, "g")                               # the pages, seen at the foot
        b.box(14, 57.2, 41, .6, "s")
        b.box(12, 4, .8, 52, "s")                               # the hinge beside the spine
        pts = lay(b, im, t, (3, 3, 58), (14, 18, 39, 36))
        b.box(14, 6, 39, 12, "g")                               # a blank title panel
        b.box(18, 9, 31, 2, "m")
        b.box(18, 13, 19, 2, "m")
        canal(b, pts)
    else:                                                       # a book of the wide kind, the same parts
        b.box(4, 2, 56, 32, "m")
        b.box(9, 30.5, 51, 2.5, "g")
        b.box(9, 31.5, 51, .5, "s")
        b.box(7, 2, .8, 28.5, "s")
        pts = lay(b, im, t, (3, 16.5, 58), (9, 10.5, 49.5, 18.5))
        b.box(9, 3.5, 49.5, 7, "g")
        b.box(12, 5, 34, 1.5, "m")
        b.box(12, 7.5, 21, 1.5, "m")
        canal(b, pts)
    return b.image()
