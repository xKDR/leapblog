"""Fairy Tales of Western Development, by Yuen Yuen Ang: a review.

Shows: "The offer". The disguised queen of Snow White, cut out of an old German print and laid in the
paper's flat tones, holds an apple up to a government block. One of its windows is a cottage window,
open, with a heart cut in each shutter. The queen and her basket are the print's; the apple, her thumb
over it, the block, its flag and the window are drawn.
Yellow: the apple, the tale that is being offered to governments.
Finding: the essay's title calls the usual history of Western development a fairy tale. "Ang argues that
this account gives an incomplete, sanitised history of Western development. This has then shaped policy
advice to poorer countries." (index.qmd, "Introduction")
Picture from: "Schneewittchen", plate 8, by Lothar Meggendorfer, about 1910 (the date Commons gives).
Public domain, via Wikimedia Commons:
https://commons.wikimedia.org/wiki/File:Schneewittchen_(Meggendorfer)_08.jpg
Changed: the figure is cut out by outlines traced by hand in the print's own pixels, recoloured in flat
tones, and given an even ink line. The knife and the slice of apple in her lower hand are left out.
Illustrative: the review does not mention Snow White; the tale stands for fairy tales. The block is no
particular building and its flag is plain.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/10/fairy-tales-of-western-development-by"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Snow White and the disguised queen, by Lothar Meggendorfer, about 1910. Public domain, via Wikimedia Commons, "
          "recoloured.")
ALT = ("The disguised queen of Snow White, in a wide straw hat, holds a yellow apple up to an open cottage window with "
       "heart shutters in a tall government building.")

WORK = tl.CACHE / "fairy-tales-of-western-development-by"
MEGG = "File:Schneewittchen (Meggendorfer) 08.jpg"
S = tl.U * tl.SS                                                # one cell, in drawing pixels

# ---- the queen's outlines, traced on the print (1274 x 939) --------------------
HAT = [(266,405),(267,395),(269,382),(274,363),(281,358),(300,341),(320,326),(328,321),(339,315),(345,304),(353,292),(360,290),(380,288),(392,284),
       (405,281),(415,279),(430,274),(445,268),(462,265),(475,266),(490,271),(503,279),(512,290),(518,303),(520,316),(518,328),(510,340),(497,352),
       (480,361),(460,372),(440,387),(418,402),(390,420),(365,434),(345,441),(312,446),(297,445),(280,430),(269,417)]
ARM = [(500,330),(521,319),(536,310),(560,302),(585,294),(590,289),(597,275),(603,258),(610,248),(620,243),(632,244),(636,258),(639,268),(636,277),
       (630,282),(632,290),(628,302),(617,309),(600,316),(580,334),(560,350),(540,363),(520,374),(502,382),(490,386),(470,380),(470,350)]
TORSO = [(344,440),(462,365),(480,360),(491,361),(493,366),(486,374),(480,378),(486,381),(485,388),(479,394),(484,398),(481,404),(484,412),(482,420),
         (466,428),(480,427),(500,423),(506,426),(516,438),(527,450),(530,470),(520,463),(500,458),(478,460),(484,468),(500,473),(508,479),(520,497),
         (527,514),(525,540),(524,565),(510,545),(495,533),(478,521),(480,540),(476,562),(470,582),(458,603),(440,622),(440,640),(340,645),(311,595),(311,560),
         (340,545),(344,500)]
FIST = [(360,636),(440,624),(470,629),(500,634),(522,639),(536,640),(548,632),(558,625),(563,617),(570,611),(577,613),(583,627),(590,627),(592,634),
        (590,642),(581,647),(579,652),(568,655),(560,663),(548,669),(535,671),(500,672),(460,674),(420,676),(390,660),(370,645)]
SKIRT = [(262,629),(260,620),(261,611),(266,601),(275,592),(283,583),(291,580),(300,582),(311,589),(340,600),(380,600),(400,640),(426,674),(430,690),(433,720),
         (434,750),(434,790),(437,830),(443,860),(448,885),(450,905),(451,934),(207,934),(214,912),(219,890),(220,870),(217,845),(211,820),(206,795),
         (203,770),(201,750),(202,735),(207,712),(218,690),(230,668),(240,652),(252,640)]
TAIL1 = [(281,391),(270,416),(255,448),(242,475),(232,497),(221,520),(213,535),(209,543),(195,553),(183,560),(185,578),(190,592),(200,597),(217,600),(230,592),
         (239,580),(240,568),(236,558),(231,557),(222,566),(213,576),(203,571),(193,569),(203,553),(215,550),(235,547),(243,543),(258,529),(268,510),(276,488),
         (284,468),(297,440),(310,410),(325,375),(330,365),(320,362),(300,374)]
TAIL2 = [(330,366),(318,400),(313,440),(310,465),(306,490),(302,515),(298,530),(293,542),(285,549),(275,551),(273,542),(265,541),(258,548),(253,557),(264,565),
         (268,574),(278,572),(286,567),(290,573),(300,574),(310,569),(320,557),(338,546),(343,530),(345,480),(344,440),(350,405),(357,368)]
HANDLE = [(579,640),(581,690),(580,738),(595,738),(595,690),(593,665),(588,638)]
BASKET = [(471,721),(479,707),(502,697),(536,691),(579,691),(599,691),(622,694),(636,700),(644,710),(641,723),(641,731),(656,739),(665,750),(667,773),(662,796),
          (656,819),(641,844),(622,863),(591,871),(576,863),(565,850),(561,836),(556,827),(558,819),(534,814),(502,804),(495,794),(498,787),(488,764),(484,741)]
QUEEN = [HAT, ARM, TORSO, FIST, SKIRT, TAIL1, TAIL2, HANDLE, BASKET]



def smooth(p, n=2):
    """Round a traced outline a little (Chaikin), so that it reads as drawn."""
    p = np.array(p, float)
    for _ in range(n):
        q = np.roll(p, -1, 0)
        p = np.stack([p * .8 + q * .2, p * .2 + q * .8], 1).reshape(-1, 2)
    return p


def outline(polys, size, k, ox, oy):
    """The union of traced outlines as a mask on the drawing."""
    m = Image.new("L", size, 0); d = ImageDraw.Draw(m)
    for p in polys:
        d.polygon([((x - ox) * k, (y - oy) * k) for x, y in smooth(p)], fill=255)
    return m


def place(b, art, mask, x, y, line):
    """Lay a cut-out on the board with its corner at cell (x, y) and an even ink line round it."""
    at = (round(x * S), round(y * S))
    grow = lambda m, r: Image.fromarray(((np.asarray(m.filter(ImageFilter.GaussianBlur(r)), np.float32) > 255 * .17) * 255).astype(np.uint8))
    full = Image.new("L", b.im.size, 0); full.paste(mask, at)
    b.im.paste(b.col("m"), (0, 0), grow(full, line * S))
    lay = Image.new("RGB", b.im.size); lay.paste(art, at)
    b.im.paste(lay, (0, 0), full)
    b.d = ImageDraw.Draw(b.im)


def queen(b, x, y, high, line=.22):
    """Meggendorfer's disguised queen. high is her height in cells; (x, y) the corner of her box. Returns where a point of the print falls."""
    im = tl.commons(MEGG, WORK, 1280)
    ox, oy, w, h = 176, 228, 500, 707
    k = high * S / h
    size = (round(w * k), round(h * k))
    up = lambda r: np.asarray(im.filter(ImageFilter.GaussianBlur(r)).crop((ox, oy, ox + w, oy + h)).resize(size, Image.BICUBIC), np.float32)
    a, fine = up(2.0), up(.7)
    c = lambda q: b.col(q) if isinstance(q, str) else q
    kinds = [((246, 226, 196), "g"), ((250, 205, 70), "q"), ((240, 45, 25), "m"), ((250, 178, 112), "g"), ((120, 165, 180), "s"), ((165, 195, 205), "s"),
             ((110, 160, 40), "s"), ((215, 205, 190), "g"), ((70, 15, 10), "m"), ((15, 15, 20), "m")]
    d = np.stack([((a - np.array(r, np.float32)) ** 2).sum(-1) for r, _ in kinds])
    out = np.array([c(q) for _, q in kinds], np.uint8)[d.argmin(0)]
    yy, xx = np.mgrid[:size[1], :size[0]]
    sx, sy = xx / k + ox, yy / k + oy
    inb = (sx > 468) & (sy > 685)
    out[inb & (d.argmin(0) == 2)] = c("s")
    out[(sx < 245) & (sy > 738)] = c("m")          # a loose end of the bow, which reads as a stain
    out = tl.clean(out, 13)
    ink = fine.max(-1) < 105
    out[ink] = c("m")
    out = tl.clean(out, 5)
    place(b, Image.fromarray(out), outline(QUEEN, size, k, ox, oy), x, y, line)
    return lambda u, v: (x + (u - ox) * k / S, y + (v - oy) * k / S)


def apple(b, x, y, r, line=.3):
    """The apple, drawn: two lobes, a stalk and a leaf, with an ink line."""
    def body(g, q):
        t = np.linspace(0, 2 * math.pi, 240)
        rr = r * (1 - .20 * np.exp(-((t - math.pi / 2) / .33) ** 2) - .09 * np.exp(-((t - 3 * math.pi / 2) / .30) ** 2)) + g
        b.poly([(x + a * 1.06 * math.cos(u), y - a * math.sin(u) * .98) for a, u in zip(rr, t)], q)
    body(line, "m")
    b.line([(x, y - r * .72), (x + r * .18, y - r * 1.38)], r * .17, "m")
    t = np.linspace(0, 1, 40)
    b.poly([(x + r * (.2 + .95 * u), y - r * (1.12 + .25 * u + .26 * math.sin(math.pi * u))) for u in t] +
           [(x + r * (.2 + .95 * u), y - r * (1.12 + .25 * u - .2 * math.sin(math.pi * u))) for u in t[::-1]], "m")
    body(0, "y")


def heart(b, x, y, s, k):
    """A small heart in square pixels, as cut in a cottage shutter."""
    for j, row in enumerate(("0110110", "1111111", "1111111", "0111110", "0011100", "0001000")):
        for i, v in enumerate(row):
            if v == "1":
                b.box(x + i * s, y + j * s, s, s, k)


def thumb(b, at):
    """The queen's thumb, laid over the apple so that the hand is seen to hold it."""
    r = at(1, 0)[0] - at(0, 0)[0]
    tip, root, palm = at(644, 265), at(625, 281), at(617, 288)
    b.line([tip, root], 15.5 * r, "m"); b.line([tip, root, palm], 9.5 * r, "g")


def window(b, x, y, w, h):
    """A cottage window, open: a dark opening between two shutters, each with a heart cut in it."""
    sh = w * .62
    for X in (x - sh - .5, x + w + .5):
        b.box(X - .3, y - .3, sh + .6, h + .6, "m"); b.box(X, y, sh, h, "s")
        heart(b, X + sh / 2 - 7 * .33 / 2, y + h * .30, .33, "g")
    b.box(x - .3, y - .3, w + .6, h + .6, "m")
    b.box(x - sh - 1.1, y + h + .3, w + 2 * sh + 2.2, .9, "m")


def square(b):
    base = 58.5
    X, W, top = 37.5, 23, 11.5
    fx = X + W / 2
    b.box(X, top, W, base - top, "q")
    b.box(X + 5, top - 4, W - 10, 4, "q")
    b.box(X - 1, top - 1, W + 2, 1.2, "m"); b.box(X + 4, top - 4.6, W - 8, 1, "m")
    b.box(fx - .3, 1.6, .6, top - 6, "m"); b.box(fx + .3, 1.6, 6, 3.6, "s")
    window(b, fx - 2.9, top + 3.6, 5.8, 7.4)
    for j in range(4):
        for i in range(4):
            if j == 3 and i in (1, 2):
                continue
            b.box(X + 2.5 + i * 5, top + 15.4 + j * 7.4, 3, 4.4, "s")
    b.box(fx - 2.5, base - 8.6, 5, 8.6, "m"); b.box(fx - 4, base - 9.8, 8, 1.2, "m")
    at = queen(b, 2.2, base - 42, 42)
    u, v = at(667, 250)
    apple(b, u, v, 2.6); thumb(b, at)
    b.box(2, base, 60, 1.2, "m")


def wide(b):
    """The same parts with more air between them: a broader, lower block, and the apple alone against the paper."""
    base = 33
    X, W, top = 36, 24, 7.5
    fx = X + W / 2
    b.box(X, top, W, base - top, "q")
    b.box(X + 5, top - 2.6, W - 10, 2.6, "q")
    b.box(X - 1, top - .9, W + 2, 1, "m"); b.box(X + 4, top - 3.2, W - 8, .8, "m")
    b.box(fx - .25, 1, .5, top - 4.2, "m"); b.box(fx + .25, 1, 4, 2.3, "s")
    window(b, fx - 2.3, top + 2.1, 4.6, 5.8)
    for j in range(3):
        for i in range(5):
            if i == 2:                                            # the middle column is the door's
                continue
            b.box(X + 2 + i * 4.4, top + 10.6 + j * 4.8, 2.4, 3, "s")
    b.box(fx - 1.7, base - 4.7, 3.4, 4.7, "m"); b.box(fx - 2.5, base - 5.5, 5, .8, "m")
    b.box(fx - 1.2, top + 10.6, 2.4, 3, "s")
    at = queen(b, 7, base - 27, 27, line=.14)
    u, v = at(672, 247)
    apple(b, u, v, 2.0, line=.25); thumb(b, at)
    b.box(2, base, 60, 1, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    (square if shape == "square" else wide)(b)
    return b.image()
