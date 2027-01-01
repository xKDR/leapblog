"""Thumbnail for "Financial regulation for the fintech world" (2018-03-21).

Shows: four old books. Three stand aside on a shelf, and one is on the screen of a phone.

Yellow: the one set of rules a fintech lender needs, consumer protection. The article: "Financial regulation
is based on exactly four motivations" and "for most NBFCs, there is a need for a little bit of consumer
protection and nothing else."

The real pictures: the spines of two old bindings in the British Library, "Ambassade du Mareschal de
Bassompierre en Suisse, l'an 1625" (a 17th century binding, used three times) and "A Mirour for Magistrates"
(a 19th century binding). Both CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:-Ambassade_du_Mareschal_de_Bassompierre_en_Suisse,_l%27an_1625.-_-_Spines_(683a28-30).jpg
https://commons.wikimedia.org/wiki/File:A_mirour_for_magistrates_-_Spine_(G11530).jpg

Illustrative: they are not law books; they stand for thick rulebooks. Titles and shelf marks are painted out.
The article's example is a lender that funds itself from the bond market and lends to companies.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/03/financial-regulation-for-fintech-world"
PAPER = "beige"
KIND = "real picture"
CREDIT = 'Bindings of Ambassade du Mareschal de Bassompierre en Suisse (17th century) and A Mirour for Magistrates (19th century), British Library, CC0, via Wikimedia Commons, changed.'
ALT = 'Three old books on a shelf and a fourth, in yellow, on the screen of a phone.'

WORK = tl.CACHE / "financial-regulation-for-fintech-world"
S = tl.U * tl.SS


THREE = "File:-Ambassade du Mareschal de Bassompierre en Suisse, l'an 1625.- - Spines (683a28-30).jpg"
ONE = "File:A mirour for magistrates - Spine (G11530).jpg"


def rounded(b, x, y, w, h, r, k):
    b.d.rounded_rectangle([round(x * S), round(y * S), round((x + w) * S) - 1, round((y + h) * S) - 1], round(r * S), fill=b.col(k))


def phone(b, x, y, w, h, f):
    rounded(b, x, y, w, h, 3 * f, "m")
    rounded(b, x + 1.6 * f, y + 4 * f, w - 3.2 * f, h - 8.5 * f, .8 * f, "g")
    b.box(x + w / 2 - 2.5 * f, y + 1.7 * f, 5 * f, .8 * f, "s")
    b.dot(x + w / 2, y + h - 2.25 * f, 1.1 * f, "s")


def spine(name, quad, cells, cuts, tones, plain=()):
    """The back of an old book, squared up from its four corners on the scan, `cells` high, in flat tones.
    plain: parts (x0, y0, x1, y1, from 0 to 1) painted flat, to take off shelf marks and titles."""
    im = tl.commons(name, WORK, 500)
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = quad             # top left, top right, bottom right, bottom left
    h = round(cells * S)
    w = round(h * ((bx - ax) + (cx - dx)) / ((dy - ay) + (cy - by)))
    im = im.transform((w, h), Image.QUAD, (ax, ay, dx, dy, cx, cy, bx, by), Image.BICUBIC)
    g = tl.soft(tl.lum(im), 3)
    g = np.clip(g - tl.soft(tl.lum(im), 90) + .4, 0, 1)
    out = tl.clean(tl.poster(g, cuts, tones), 7)
    for x0, y0, x1, y1, c in plain:
        out[round(y0 * h):round(y1 * h), round(x0 * w):round(x1 * w)] = c
    e = round(.28 * S)
    out[:e] = out[-e:] = out[:, :e] = out[:, -e:] = tones[0]
    return Image.fromarray(out)


# scale; the shelf's foot, left and width; the first book's left and the gap between books; the phone's left and top
LAYOUT = {"square": (1, 56.5, 4, 56, 5.5, .5, 31, 7), "wide": (.62, 33, 5, 54, 10, 1.4, 37, .35)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    f, base, left, width, x, gap, px, py = LAYOUT[shape]
    py = py if shape == "square" else base - 49.5 * f          # the phone stands on the shelf
    dark = tl.mix(p["m"], p["s"], .28)
    quads = ([(22, 20), (186, 20), (190, 975), (24, 975)], [(197, 26), (307, 26), (317, 978), (206, 978)],
             [(331, 15), (464, 15), (464, 975), (334, 975)])
    marks = [(.05, .025, .95, .095, p["m"]), (.05, .19, .95, .295, p["m"]), (.05, .355, .95, .415, p["m"]), (.05, .85, .95, .905, p["m"])]
    resized = lambda im: im if f == 1 else im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS)
    for q in quads:
        im = resized(spine(THREE, q, 43, (.38, .47), (p["m"], dark, p["s"]), marks))
        b.im.paste(im, (round(x * S), round(base * S) - im.height))
        x += im.width / S + gap
    b.box(left, base, width, 1.5)
    phone(b, px, py, 27.5 * f, 49.5 * f, f)
    one = spine(ONE, [(38, 18), (470, 30), (440, 1965), (28, 1950)], 37, (.455,), (p["y"], p["m"]),
                [(.04, .03, .96, .085, p["y"]), (.04, .195, .96, .305, p["y"]), (.04, .66, .96, .775, p["y"])])
    e = 22
    one = one.crop((14, 14, one.width - 14, one.height - 14))
    framed = Image.new("RGB", (one.width + 2 * e, one.height + 2 * e), p["m"])
    framed.paste(one, (e, e))
    one = resized(framed)
    b.im.paste(one, (round((px + 13.75 * f) * S - one.width / 2), round((py + 24.5 * f) * S - one.height / 2)))
    return b.image()
