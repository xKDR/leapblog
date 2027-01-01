"""Thumbnail for "An important change of course by policy in Indian Covid-19 vaccination" (2021-04-20).

Shows: a compass rose from a French chart of ships' flags, 1780. Its needle is a syringe, which has
turned away from north, the old course, to a new one. The black mark at the top is the old course.

Yellow: the vaccine in the syringe, and the dotted arc of the turn: the new course. The article: "State
governments, and private persons, will be able to buy/import vaccines and run vaccination programs."
Until the decisions of 19 April 2021 only the union government could do so.

The real picture: a compass rose cut from the Tableau de tous les pavillons que l'on arbore sur les
vaisseaux dans les quatre parties du monde, maker not known, 1780, public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Compass_rose_1780_art_-_Tableau_de_tous_les_pavillons_que_lon_arbore_sur_les_vaisseaux_dans_les_quatre_parties_du_monde,_1780_(cropped).jpg

Illustrative: the syringe, the mark and the arc are drawn. The size of the turn and the number of squares
in the arc mean nothing; the turn is a little wider in the wide picture, so that the needle fills the frame.
The compass is a sign for a course and is not in the article. The directions on the rose are in French.
"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/an-important-change-of-course-by-policy"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Compass rose from the Tableau de tous les pavillons que l'on arbore sur les vaisseaux dans les quatre parties du monde, "
          "maker not known, 1780, public domain, via Wikimedia Commons, changed.")
ALT = "An old compass rose whose needle is a syringe of yellow vaccine, turned away from north to a new direction."

WORK = tl.CACHE / "an-important-change-of-course-by-policy"
S = tl.U * tl.SS
ROSE = ("File:Compass rose 1780 art - Tableau de tous les pavillons que lon arbore sur les vaisseaux dans les quatre "
        "parties du monde, 1780 (cropped).jpg")


def syringe(b, cx, cy, s, deg, halo):
    """A syringe lying along a line: the needle points to `deg` (0 is up, 90 is right). It is 40 units long."""
    a = math.radians(deg)
    at = lambda u, v: (cx + s * (u * math.sin(a) + v * math.cos(a)), cy + s * (-u * math.cos(a) + v * math.sin(a)))

    def bar(u0, u1, half, k, e=0.0):
        b.poly([at(u0 - e, -half - e), at(u1 + e, -half - e), at(u1 + e, half + e), at(u0 - e, half + e)], k)
    parts = [(11, 20, .32), (9.4, 12.2, 1), (-10, 10, 3.3), (-11.6, -9.8, 5.4), (-18.4, -11, .95), (-20, -18, 3.9)]
    for p in parts:
        bar(*p, "g", halo)
    for p in parts:
        bar(*p, "m")
    bar(-9, 9, 2.45, "g")
    bar(-4.6, 9, 2.45, "y")                              # the vaccine
    bar(-6.2, -4.4, 2.45, "m"); bar(-9.5, -6, .95, "m")
    for i in range(4):
        u = -2.2 + i * 2.7
        b.poly([at(u, -2.45), at(u + .6, -2.45), at(u + .6, -.4), at(u, -.4)], "m")


# the rose: its left, top and width; the middle of the needle; its size; the turn from north in degrees;
# the arc: its radius, squares, size of a square, size of the arrow, degrees between the arrow and the needle; top of the mark
LAYOUT = {"square": (6.5, 8.7, 51, (32, 34.2), 1.2, 56, 28.3, 11, .62, 1, 3.4, 3.6),
          "wide": (16.75, 4.7, 30.5, (32, 19.95), 1.17, 68, 17.4, 9, .55, .8, 14, 1)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    x0, y0, size, (mx, my), s, turn, far, count, t, tip, short, top = LAYOUT[shape]
    im = tl.commons(ROSE, WORK, 1920)
    wide = im.size[0]
    c, r = wide * .5, wide * .49
    n = round(size * S)
    part = im.crop((round(c - r), round(c - r), round(c + r), round(c + r))).resize((n, n), Image.LANCZOS)
    g = tl.soft(tl.lum(part), 3 if shape == "square" else 2)
    out = tl.poster(g, (.30, .50, .80), (p["m"], tl.mix(p["m"], p["s"], .6), p["s"], p["g"]))
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse([0, 0, n - 1, n - 1], fill=255)
    b.im.paste(Image.fromarray(tl.clean(out, 5)), (round(x0 * S), round(y0 * S)), m)
    b.d = ImageDraw.Draw(b.im)
    w = 1.7 * tip
    b.poly([(32 - w, top), (32 + w, top), (32, top + 3.2 * tip)], "m")     # the old course, straight up
    last = turn - short                                  # where the arrow of the arc stands
    for i in range(1, count + 1):
        a = math.radians(i * (turn / 12.6 if shape == "square" else (last - 2) / (count + .9)))
        x, y = mx + far * math.sin(a), my - far * math.cos(a)
        b.poly([(x + t * (u * math.cos(a) - v * math.sin(a)), y + t * (u * math.sin(a) + v * math.cos(a)))
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "y")
    a = math.radians(last)
    x, y = mx + far * math.sin(a), my - far * math.cos(a)
    b.poly([(x + tip * (u * math.cos(a) - v * math.sin(a)), y + tip * (u * math.sin(a) + v * math.cos(a)))
            for u, v in ((-.4, -2.2), (3.4, 0), (-.4, 2.2))], "y")
    syringe(b, mx, my, s, turn, .5)
    return b.image()
