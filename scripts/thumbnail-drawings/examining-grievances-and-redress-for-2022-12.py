"""Examining grievances and redress for banking products (28 December 2022).

The article of January 2023 on pensions has the same folder name; its drawing is
examining-grievances-and-redress-for-2023-01.py.

Shows   A real bank, the Bank of Bengal in Calcutta, on an old postcard, with ten drawn complaints.
Yellow  Five of the ten: the half of those with a grievance about a bank deposit who never complained.
Finding "Out of the 2112 consumers who faced a grievance regarding banking deposits, 1064 (50%) complained"
Picture Postcard of the Bank of Bengal, Calcutta, author unknown, about 1900. Public domain, Wikimedia
        Commons: File:Old Bank Of Bengal building.jpg
Checked The name of the bank and the city, which are printed on the card. The year 1900 is the one given on
        Wikimedia Commons, whose source is a blog; it was not verified elsewhere.
Stands for  The building is not in the article; it stands for banks.
Changed in the picture  Recoloured. The printed caption is taken out of the sky, and the street with its
        carriages is left out.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import thumblib

FOLDER = "2022/12/examining-grievances-and-redress-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The Bank of Bengal, Calcutta, on an old postcard, author unknown, about 1900, public domain, via Wikimedia Commons, changed."
ALT = "An old postcard view of the Bank of Bengal in Calcutta above ten speech bubbles with exclamation marks, five black and five yellow."
WORK = thumblib.CACHE / "examining-grievances-and-redress-for-2022-12"


def bubble(b, x, y, w, h, k, mark, u=1.0):
    """A speech bubble with an exclamation mark: a complaint. u is the size of its pixels."""
    c = .6 * u
    b.box(x + c, y, w - 2 * c, h, k); b.box(x, y + c, w, h - 2 * c, k)
    b.box(x + 1.2 * u, y + h, 2 * u, u, k); b.box(x + 1.2 * u, y + h + u, u, u, k)
    b.box(x + w / 2 - u / 2, y + h * .2, u, h * .36, mark); b.box(x + w / 2 - u / 2, y + h * .68, u, u, mark)


def bank(b, x0, y0, cw, ch, w, h):
    """A window of the postcard (in its own pixels, 1280 wide), w x h cells, at the top left. Its sky is made plain."""
    p = b.p
    s = thumblib.U * thumblib.SS
    im = thumblib.commons("File:Old Bank Of Bengal building.jpg", WORK, width=1280)
    g = thumblib.soft(thumblib.lum(im.crop((x0, y0, x0 + cw, y0 + ch)).resize((w * s, h * s), Image.LANCZOS)), 2.5)
    if b.shape == "square":                                         # the printed caption, and a twig
        g[:352, :632] = 1; g[:370, :520] = 1; g[:26, 2900:] = 1; g[:8] = 1
        g[:40] = np.where(g[:40] > .45, 1, g[:40])
    else:
        g[:360, :130] = 1; g[:8] = 1
    tones = ((.12, p["m"]), (.36, thumblib.mix(p["s"], p["m"], .5)), (.56, p["s"]), (.78, p["g"]))
    b.im.paste(Image.fromarray(thumblib.ramp(g, tones)), (0, 0))


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    kinds = (("m", "g"), ("y", "m"))
    if shape == "square":                                           # the bank above, two rows of five below
        bank(b, 110, 6, 940, 529, 64, 36)
        b.box(0, 36, 64, 1.2, "m")
        for j, (k, mark) in enumerate(kinds):
            for i in range(5):
                bubble(b, 4.5 + i * 11.5, 41.4 + j * 10.4, 9, 6.9, k, mark)
    else:                                                           # the bank at the left, two columns of five beside it
        bank(b, 255, 6, 632, 529, 43, 36)
        b.box(43, 0, 1.2, 36, "m")
        for j, (k, mark) in enumerate(kinds):
            for i in range(5):
                bubble(b, 45.7 + j * 9.2, 1.7 + i * 6.7, 7.6, 4.5, k, mark, .8)
    return b.image()
