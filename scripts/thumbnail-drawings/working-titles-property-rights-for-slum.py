"""Working titles: Property rights for slum policy in India (9 February 2018).

Shows   A real home built of scrap wood and cartons. Its door is yellow. The sale board beside it is only a dotted
        outline: you may live here, but not sell.
Yellow  The door: the right to live there.
Finding "a working title may guarantee the right to cultivate or occupy land, but not to alienate it."
Picture Migratory Mexican field worker's home on the edge of a frozen pea field, Imperial Valley, California,
        Dorothea Lange, March 1937, Farm Security Administration, Library of Congress (fsa.8b38632).
        Public domain, Wikimedia Commons: File:Migratory Mexican field worker's home on the edge of a frozen pea
        field, Imperial Valley, California, 8b38632, edit.jpg
Checked The place, the photographer, the date and the licence, against Wikimedia Commons.
Stands for  It is a farm worker's home in California and not in an Indian slum. It stands for a home whose
        family has no title.
Changed in the picture  The home is cut out along an outline read off by hand and put in flat tones. The yellow
        door covers a child who stands in the doorway, and a man with a baby, who leans on a car to the right,
        is cut away with the car. Names printed on the cartons and a pair of boots are painted over.
Illustrative  The sale board is drawn. Some of the titles in the article do allow a sale: in Namibia, and in Brazil
        and Botswana a transfer with the approval of the municipality (its table of case studies).
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw
import thumblib

FOLDER = "2018/02/working-titles-property-rights-for-slum"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A farm worker's home, Imperial Valley, California. Photograph by Dorothea Lange, Farm Security Administration, 1937, public domain, via Wikimedia Commons, changed."
ALT = "A home built of scrap wood and cartons with a yellow door, and beside it the dotted outline of a sale board."
WORK = thumblib.CACHE / "working-titles-property-rights-for-slum"
FILE = "File:Migratory Mexican field worker's home on the edge of a frozen pea field, Imperial Valley, California, 8b38632, edit.jpg"

# The outline of the home, in pixels of the part of the photograph used (1920 wide, cut to 250, 400, 1350, 1300)
HOME = [(10, 298), (80, 264), (110, 222), (215, 190), (262, 152), (330, 138), (385, 166), (480, 136), (580, 106), (538, 76), (548, 72), (610, 98),
        (626, 96), (874, 188), (918, 40), (958, 50), (926, 206), (1003, 234), (1018, 250), (1018, 292), (985, 290), (968, 280), (968, 340), (988, 410), (982, 430),
        (964, 400), (964, 745), (54, 745), (54, 590), (70, 586), (66, 490), (48, 486), (46, 328), (16, 330)]
DOOR = [(428, 205), (594, 162), (584, 737), (411, 737), (411, 345), (432, 332)]
OVER = [[(314, 424), (420, 430), (414, 514), (312, 510)], [(664, 526), (722, 526), (722, 636), (666, 636)],      # names on the cartons
        [(872, 245), (922, 262), (922, 424), (872, 424)], [(226, 522), (412, 522), (412, 609), (226, 611)]]      # a name, a pair of boots

# In cells: width and left of the home, top of the ground line; left and width of the line; the board's left, top, side and dot
LAYOUT = {"square": dict(home=(42, 5), ground=47.5, line=(4, 56), board=(49, 21, 11, .8)),
          "wide": dict(home=(39.5, 4.5), ground=32.3, line=(3, 58), board=(47.5, 6.6, 12.2, .85))}


def dots(b, pts, t, step, k="m"):
    """A dotted line through corners, with a square on each corner."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, round(math.dist((x0, y0), (x1, y1)) / step))
        for i in range(n + 1):
            b.box(x0 + (x1 - x0) * i / n - t / 2, y0 + (y1 - y0) * i / n - t / 2, t, t, k)


def rupee(b, cx, cy, z, k):
    """The rupee sign, about 16 z cells high."""
    u = thumblib.U * thumblib.SS
    for y in (-7.9, -4):
        b.box(cx - 5.2 * z, cy + y * z, 10.4 * z, 1.7 * z, k)
    b.d.arc([(cx - 5.6 * z) * u, (cy - 7.9 * z) * u, (cx + 3.4 * z) * u, (cy + 1.4 * z) * u], -90, 90, fill=b.col(k), width=round(1.8 * z * u))
    b.box(cx - 5.2 * z, cy - .3 * z, 4.4 * z, 1.7 * z, k)
    b.poly([(cx + x * z, cy + y * z) for x, y in ((-5.2, .7), (-2.2, .7), (4.4, 7.9), (1.5, 7.9))], k)


def draw(shape):
    b, s, lay = thumblib.Board(shape, PAPER), thumblib.U * thumblib.SS, LAYOUT[shape]
    (wide, left), ground = lay["home"], lay["ground"]
    k = wide / 1010
    X, Y = lambda x: left + (x - 10) * k, lambda y: ground + (y - 735) * k
    at = lambda pts: [(X(x), Y(y)) for x, y in pts]
    im = thumblib.commons(FILE, WORK, 1920).crop((250, 400, 1350, 1300))
    size = round(1100 * k * s), round(900 * k * s)
    p = b.p
    flat = thumblib.clean(thumblib.poster(thumblib.soft(thumblib.lum(im.resize(size, Image.LANCZOS)), 3), (.3, .47, .64),
                                          (p["m"], thumblib.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)
    m = Image.new("L", (1100, 900), 0)
    ImageDraw.Draw(m).polygon(HOME, fill=255)
    b.im.paste(Image.fromarray(flat), (round(X(0) * s), round(Y(0) * s)), m.resize(size, Image.LANCZOS))
    for pts in OVER:
        b.poly(at(pts), "q")
    b.poly(at(DOOR), "y")
    b.box(lay["line"][0], ground, lay["line"][1], 1)
    x, y, w, t = lay["board"]
    a, c = t / 2, w - t / 2
    dots(b, [(x + a, y + a), (x + c, y + a), (x + c, y + c), (x + a, y + c), (x + a, y + a)], t, 2 * t)
    dots(b, [(x + w / 2, y + w + 1.5 * t), (x + w / 2, ground - 1.5 * t)], t, 2 * t)
    rupee(b, x + w / 2, y + w / 2, .42 * w / 11, "s")
    return b.image()
