"""Digitising land record management in Maharashtra (December 2017).

Shows   A thick old register lying open. Its left page is still ink on paper. Its right page has turned into
        pixels, and some of them are already lifting off.
Yellow  The records that are now digital: one pixel for each taluka (sub-district) of Maharashtra whose written land
        records are on a computer, 357 of them. The one dark place in the middle of the page is the single taluka left out.
Finding The state has put nearly all of its written land records on computers, in 357 of its 358 talukas. The maps
        that go with them lag far behind: only 3.79 per cent are in digital form. The picture shows the written
        records only.
The real picture: the account book of the Hochstetter general store, before 1828, in the Wuerttemberg State Museum,
Waldenbuch, Germany. Photograph by Andreas Praefcke, July 2007, public domain, Wikimedia Commons. Recoloured.
https://commons.wikimedia.org/wiki/File:Hauptbuch_Hochstetter_vor_1828.jpg
It is a shop's ledger from Germany and stands for a land register. It is not an Indian land record, and it holds
no living person's name.
"""
import pathlib
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/12/digitising-land-record-management-in"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Account book of the Hochstetter general store, before 1828, Wuerttemberg State Museum. Photograph by "
          "Andreas Praefcke, 2007, public domain, via Wikimedia Commons, changed.")
ALT = ("A thick old register lying open. The left page is covered in handwriting. The right page has turned into "
       "yellow pixels, and some of them are lifting off into the air.")

WORK = tl.CACHE / "digitising-land-record-management-in"
S = tl.U * tl.SS
TALUKAS, DONE = 358, 357
# on the picture, 1280 wide: the outline of the book, the left page, and the corners of the right page
BOOK = [(20, 628), (206, 122), (262, 106), (330, 84), (400, 58), (480, 37), (560, 31), (606, 40), (632, 68), (700, 65), (780, 78),
        (870, 82), (1020, 83), (1046, 124), (1140, 372), (1236, 618), (1232, 632), (1120, 634), (735, 641), (660, 630),
        (606, 606), (585, 578), (560, 574), (360, 604), (150, 632)]
LEFT = [(262, 110), (330, 89), (400, 63), (480, 42), (560, 36), (604, 45), (629, 72), (632, 545), (590, 520), (520, 520),
        (440, 530), (330, 560), (230, 580), (104, 588)]
PAGE = [(642, 80), (1022, 94), (1198, 560), (646, 552)]
COLS, ROWS = 18, 20


def quad(u, v):
    """A point of the right page: u across and v down, both 0 to 1, in the perspective of the photograph."""
    a = np.array([[x, y, 1, 0, 0, 0, -x * p, -y * p] if i % 2 == 0 else [0, 0, 0, x, y, 1, -x * p, -y * p]
                  for (x, y), q in zip(((0, 0), (1, 0), (1, 1), (0, 1)), PAGE) for i, p in enumerate(q)], float)
    h = np.append(np.linalg.solve(a, np.array(PAGE, float).ravel()), 1).reshape(3, 3)
    x, y, w = h @ (u, v, 1)
    return x / w, y / w


# book: left, top and width; rise: how high the loose pixels go; loose: how many come off
LAYOUT = {"square": dict(book=(4.5, 25.5, 55), rise=23, loose=.95), "wide": dict(book=(9, 8.5, 46), rise=7.4, loose=.55)}


def draw(shape):
    b, l = tl.Board(shape, PAPER), LAYOUT[shape]
    f = WORK / "sources" / "commons-hauptbuch-hochstetter-vor-1828.jpg"
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Hauptbuch Hochstetter vor 1828.jpg", WORK, 1280)
    x0, y0, w = l["book"]
    k = w / 1216                                                             # cells for one pixel of the picture
    at = lambda q: (x0 + (q[0] - 20) * k, y0 + (q[1] - 31) * k)
    c = im.crop((20, 31, 1236, 642))
    c = c.resize((round(c.size[0] * k * S), round(c.size[1] * k * S)), Image.LANCZOS)
    grey = c.convert("L")
    g = np.asarray(grey.filter(ImageFilter.GaussianBlur(2.2)), np.float32)
    around = np.asarray(grey.filter(ImageFilter.GaussianBlur(20)), np.float32)
    rgb = np.asarray(c.filter(ImageFilter.GaussianBlur(7)), np.float32)
    pink = (rgb[..., 0] - rgb[..., 1]) / (rgb[..., 0] + 1)
    at_book = lambda pts: [((x - 20) * k * S, (y - 31) * k * S) for x, y in pts]
    edge, page = Image.new("L", c.size, 0), Image.new("L", c.size, 0)
    ImageDraw.Draw(edge).polygon(at_book(BOOK), fill=255)
    ImageDraw.Draw(page).polygon(at_book(LEFT), fill=255)
    writing = Image.fromarray(((g < around * .9) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    writing = np.asarray(writing.filter(ImageFilter.GaussianBlur(1.5))) > 127
    p, out = b.p, np.empty(g.shape + (3,), np.uint8)
    out[:] = p["g"]
    inside = np.asarray(page) > 0
    out[~inside] = p["s"]
    out[~inside & ((g < around * .82) | (g < 42))] = p["m"]
    out[inside & writing] = p["m"]
    o = (round(x0 * S), round(y0 * S))
    b.poly([at(q) for q in BOOK], "m")
    b.line([at(q) for q in BOOK + BOOK[:2]], 1.1 * w / 55, "m")
    b.im.paste(Image.fromarray(tl.clean(out, 5)), o, edge)
    b.poly([at(quad(u, v)) for u, v in ((-.01, -.03), (1.01, -.03), (1.01, 1.01), (-.01, 1.01))], "m")
    rng = random.Random(7)
    cells = [(i, j) for j in range(ROWS) for i in range(COLS)][:TALUKAS]     # the last two places stay empty
    gone = [(i, j) for i, j in cells if rng.random() < max(0, 1 - j / 7) * l["loose"] * (.45 + .55 * i / COLS)]
    left_out = (9, 13)
    for i, j in cells:
        u, v, du, dv = i / COLS, j / ROWS, .84 / COLS, .84 / ROWS
        sq = [at(quad(*q)) for q in ((u, v), (u + du, v), (u + du, v + dv), (u, v + dv))]
        if (i, j) != left_out and (i, j) not in gone:
            b.poly(sq, "y")
    step = 1.5 * w / 55                                                      # the loose ones, each in a place of its own, smaller and fewer higher up
    left, right = at(quad(0, 0))[0], at(quad(1, 0))[0]
    across, up = int((right - left + 3) / step), int(l["rise"] / step)
    spots = [(a, n) for n in range(up) for a in range(across)]
    rng.shuffle(spots)
    spots.sort(key=lambda q: rng.random() * 1.1 + q[1] / up)
    for a, n in spots[:len(gone)]:
        s = step * (.8 - .3 * n / up)
        b.box(left + a * step, at((0, 58))[1] - (n + 1) * step, s, s, "y")
    assert len(cells) - 1 == DONE
    return b.image()
