"""Thumbnail for "Reconsidering SEBI disgorgement" (2022-06-15).

Shows: a real old cash register with its drawer open. A dotted arrow leads out of the drawer: the
takings have to be given up.

Yellow: the money in the drawer, and its way out. The article: "SEBI disgorgement is a regulatory remedy
to recover wrongful gains from entities that have violated securities laws."

The real picture: an antique cash register at Heritage Acres, Saanichton, British Columbia, Canada.
Photograph by Thomas Quine, 2018, CC BY 2.0, Wikimedia Commons. The room round it is cut away.
https://commons.wikimedia.org/wiki/File:Antique_cash_register_(43766820702).jpg

Illustrative: the picture explains the word disgorgement and not what the article found, which is that
"in 9% of the cases there is no finding that the noticee has made a benefit or avoided a loss, and yet
noticees have been ordered to disgorge". The machine is a shop till marked in dollars and cents; nothing
in it is from India or the stock market. The drawer in the photograph is empty: the money and the arrow
are drawn, and the number of dots means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/06/reconsidering-sebi-disgorgement"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Antique cash register. Photograph by Thomas Quine, 2018, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "An old cash register with yellow money in its open drawer and a dotted yellow arrow leading out of it."

WORK = tl.CACHE / "reconsidering-sebi-disgorgement"

# the machine's outline, and its open drawer, in pixels of the copy 1920 wide
TILL = [(880, 186), (888, 164), (937, 155), (1336, 183), (1345, 191), (1345, 262), (1372, 266), (1366, 400), (1358, 560), (1350, 700),
        (1490, 742), (1475, 792), (1478, 850), (1470, 876), (1235, 1137), (1162, 1100), (1118, 1155), (566, 866), (560, 790), (632, 752),
        (617, 736), (618, 712), (690, 675), (666, 640), (656, 590), (663, 530), (690, 472), (725, 440), (768, 388), (803, 364), (815, 322),
        (840, 297), (862, 292), (855, 258), (866, 240), (882, 240)]
DRAWER = [(588, 789), (640, 755), (1192, 996), (1118, 1046)]
WALLS = [((660, 824), (724, 790)), ((735, 860), (800, 823)), ((816, 899), (880, 858)), ((906, 942), (967, 896)), ((1010, 992), (1066, 940))]

# drawing pixels to a pixel of the photograph; where the machine's left and top edges fall; blur, speck filter and width of the
# drawer's walls; the dots of the arrow, their size; the arrow's head: left of its tallest bar, middle, scale
LAYOUT = {"square": (2.66, 7.5, 4.6, 5, 9, 20, [(25, 50.5), (25, 53.5), (25, 56.5), (22, 56.5), (19, 56.5), (16, 56.5)], 1.8, 11.6, 56.5, 1),
          "wide": (1.62, 25, 1.7, 3, 5, 12, [(28.5, 25.2), (28.5, 27.8), (28.5, 30.4)] + [(28.5 - 2.6 * i, 30.4) for i in range(1, 6)], 1.56,
                   11.7, 30.4, .8)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    S, p, (W, H) = tl.U * tl.SS, b.p, b.im.size
    k, left, top, blur, speck, wall, steps, t, hx, hy, e = LAYOUT[shape]
    im = tl.commons("File:Antique cash register (43766820702).jpg", WORK, 1920)
    if im.width != 1920:
        im = im.resize((1920, 1280), Image.LANCZOS)
    ox, oy = 560 - left * S / k, 155 - top * S / k       # the picture's point at the board's corner
    im = im.crop((round(ox), round(oy), round(ox + W / k), round(oy + H / k))).resize((W, H), Image.LANCZOS)
    at = lambda pts: [((x - ox) * k, (y - oy) * k) for x, y in pts]
    a = np.asarray(im, np.float32) / 255
    g = tl.soft(a[..., 2] * .7 + tl.lum(im) * .3, blur)  # mostly blue: brass and wood go dark, enamel stays pale
    out = tl.clean(tl.poster(g, (.25, .40, .62), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), speck)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(at(TILL), fill=255)
    b.im.paste(Image.fromarray(out), (0, 0), m)
    b.d.polygon(at(DRAWER), fill=p["y"])
    for w in WALLS:
        b.d.line(at(w), fill=p["m"], width=wall)
    b.d.line(at(DRAWER + DRAWER[:1]), fill=p["m"], width=wall, joint="curve")
    for x, y in steps:
        b.box(x - t / 2, y - t / 2, t, t, "y")
    for i, v in enumerate((8.4, 5.4, 2.4)):
        b.box(hx - i * 1.8 * e, hy - v * e / 2, 1.8 * e + .04, v * e, "y")
    return b.image()
