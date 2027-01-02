"""Understanding the recent Insolvency and Bankruptcy Code amendment (December 2017).

Shows   Three old bentwood chairs at a sale. Two stand behind a rope and one is free. Above them are nine
        bidding paddles: eight are only dotted outlines and one is left.
Yellow  The rope, which keeps bidders out.
Finding The Ordinance shuts so many people out of bidding for failed firms that few bidders remain: it
        "identifies eight categories of participants and bars them", and "significantly reduces the number of
        likely resolution plans".
The real picture: Bentwood Side Chair, Henry I. Seymour, 1870 to 1878, The Metropolitan Museum of Art, CC0,
Wikimedia Commons. Cut out, its shadows taken away, and recoloured.
https://commons.wikimedia.org/wiki/File:Bentwood_Side_Chair_MET_235591.jpg
Illustrative: the eight dotted paddles are the eight barred categories; the ninth, and the three chairs, stand
for whoever is left and are not counts from the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/12/understanding-recent-ibc-amendment"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A bentwood side chair by Henry I. Seymour, 1870 to 1878. The Metropolitan Museum of Art, CC0, "
          "via Wikimedia Commons, changed.")
ALT = ("Three old bentwood chairs in a row, two of them behind a yellow rope and one free. Above, eight bidding "
       "paddles are only dotted outlines and one is solid.")

WORK = tl.CACHE / "understanding-recent-ibc-amendment"
S = tl.U * tl.SS
BOX = (290, 190, 1000, 1490)                          # the chair on a copy 1280 wide


def source():
    f = WORK / "sources" / "commons-bentwood-side-chair-met-235591.jpg"
    return Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Bentwood Side Chair MET 235591.jpg", WORK, 1280)


def chair(h):
    """The chair's dark lines and its seat, as two masks h cells high. The ground is uneven, so each
    spot is compared with the tone around it."""
    im = source()
    g = tl.lum(im)
    small = Image.fromarray((g * 255).astype(np.uint8)).resize((128, 164), Image.BOX)
    around = small.filter(ImageFilter.MedianFilter(41)).filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BICUBIC)
    d = tl.soft(.5 + (g - np.asarray(around, np.float32) / 255), 1.5) - .5
    ink = Image.fromarray(((d < -.07) * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(9))
    q = ImageDraw.Draw(ink)
    for p in ([(0, 1180), (384, 1180), (384, 1316), (552, 1316), (552, 1700), (0, 1700)],      # shadows on the floor
              [(430, 1262), (552, 1262), (552, 1330), (420, 1330)],
              [(604, 1228), (672, 1228), (672, 1290), (716, 1290), (716, 1228), (948, 1228), (966, 1386), (1280, 1386), (1280, 1700), (596, 1700)],
              [(992, 1290), (1280, 1290), (1280, 1400), (992, 1400)]):
        q.polygon(p, fill=0)
    seat = Image.new("L", im.size, 0)
    ImageDraw.Draw(seat).ellipse((424, 764, 944, 884), fill=255)
    size = (round(h * S * (BOX[2] - BOX[0]) / (BOX[3] - BOX[1])), round(h * S))
    return [m.crop(BOX).resize(size, Image.LANCZOS) for m in (ink, seat)]


def put(b, x, base, parts):
    w, h = parts[0].size
    at = (round(x * S), round(base * S) - h)
    for m, c in zip(parts[::-1], "sm"):
        b.im.paste(b.col(c), (*at, at[0] + w, at[1] + h), m)


def rope(b, x0, x1, y, sag, w):
    x0, x1 = x0 + .7, x1 - .7                         # the ends stay behind the posts
    for u in np.linspace(-1, 1, 500):
        b.dot((x0 + x1) / 2 + u * (x1 - x0) / 2, y + sag * (1 - u * u), w / 2, "y")


def post(b, x, top, base):
    b.box(x - .55, top, 1.1, base - top); b.dot(x, top, 1.35); b.box(x - 2.2, base - .9, 4.4, .9)


def paddles(b, cx, y, pitch, r):
    for i in range(9):
        x = cx + (i - 4) * pitch
        if i == 8:
            b.dot(x, y, r); b.box(x - .45, y + r - .2, .9, r * 1.7)
        else:
            b.ring(x, y, r - .25, 12, .25)
            for k in range(3):
                b.box(x - .25, y + r + .45 + k * 1.1, .5, .5)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        h, base, xs, posts, ends = 31.8, 56.4, (6.3, 24.2, 42.1), (5.2, 23.1, 41), (3, 61)
        top, sag, thick = base - 19.4, 4.6, 1.9
        paddles(b, 32, 10.2, 6.4, 2.4)
    else:
        h, base, xs, posts, ends = 20.5, 33, (11.2, 26.2, 44.6), (9.7, 24.7, 39.7), (4, 60)
        top, sag, thick = base - 12.2, 3, 1.4
        paddles(b, 32, 5, 6, 1.9)
    c = chair(h)
    for x in xs:
        put(b, x, base + .1, c)
    b.box(ends[0], base, ends[1] - ends[0], .8)
    for x0, x1 in zip(posts, posts[1:]):
        rope(b, x0, x1, top + 1.6, sag, thick)
    for x in posts:
        post(b, x, top, base)
    return b.image()
