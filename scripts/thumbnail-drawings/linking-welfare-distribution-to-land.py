"""Thumbnail for "Linking welfare distribution to land records in India: Part 1" (2020-03-14).

Shows: a land passbook beside a real ear of rice. The book has a plan of the plots and one banknote; below
the note a second place is only a dotted outline. In the wide picture the book lies open, the plan on one
page and the note and the empty place on the other.

Yellow: the one payment, which goes to the owner on the record.

Finding: Telangana's new land record names only owners, so tenants get no income support. The article:
"restricting its benefits to land owners, and excluding tenants and share-croppers whose interests are no
longer recorded on the land".

The real picture: rice (Oryza sativa) from Köhler's Medizinal-Pflanzen, Franz Eugen Köhler, 1897, public
domain, Wikimedia Commons. Only the ear is used.
https://commons.wikimedia.org/wiki/File:Oryza_sativa_-_K%C3%B6hler%E2%80%93s_Medizinal-Pflanzen-232.jpg

Illustrative: the book is drawn and is not a copy of Telangana's Pattadar Passbook, and the plan is of no
real village. The article does not name rice: it stands for farming. The one note does not say how much is
paid or how often.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/03/linking-welfare-distribution-to-land"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Rice, from Köhler's Medizinal-Pflanzen, Franz Eugen Köhler, 1897, public domain, via Wikimedia Commons, changed."
ALT = "A land passbook with a plan of plots, one yellow banknote and an empty dotted place, beside an ear of rice."

WORK = tl.CACHE / "linking-welfare-distribution-to-land"


def dashed(b, x, y, w, h, t=.7, n=(8, 4), k="m"):
    """A dotted outline, with the same gaps all round."""
    nx, ny = n
    for i in range(nx):
        X = x + i * (w - t) / (nx - 1)
        b.box(X, y, t, t, k); b.box(X, y + h - t, t, t, k)
    for j in range(1, ny - 1):
        Y = y + j * (h - t) / (ny - 1)
        b.box(x, Y, t, t, k); b.box(x + w - t, Y, t, t, k)


def note(b, x, y, w, h):
    """A banknote."""
    b.box(x, y, w, h, "m"); b.box(x + .8, y + .8, w - 1.6, h - 1.6, "y")
    b.dot(x + w / 2, y + h / 2, h * .22, "m")
    for X in (x + 1.7, x + w - 2.6):
        b.box(X, y + h / 2 - .45, .9, .9, "m")


def plan(b, a, c, s):
    """The plan of the plots, 22 cells by 14, times s."""
    box = lambda u, v, w, h, k: b.box(a + u * s, c + v * s, w * s, h * s, k)
    box(0, 0, 22, 14, "s"); box(7, 0, 8, 7, "m")
    for X in (0, 7, 14, 21):
        box(X, 0, 1, 14, "m")
    for Y in (0, 6.5, 13):
        box(0, Y, 22, 1, "m")


def ear(p, h):
    """The ripe ear of rice from the botanical plate, cut out and in flat tones, h drawing pixels tall."""
    im = tl.commons("File:Oryza sativa - Köhler–s Medizinal-Pflanzen-232.jpg", WORK, 1920)
    keep = Image.new("L", im.size, 0)                        # the ear only, without the seeds and letters around it
    ImageDraw.Draw(keep).polygon([(305, 320), (315, 290), (317, 214), (347, 196), (347, 130), (360, 104), (374, 104), (376, 138), (396, 142), (402, 190), (398, 340), (424, 340), (424, 362), (392, 440),
                                  (388, 476), (354, 480), (352, 563), (338, 563), (338, 488), (344, 470), (305, 400)], fill=255)
    im = Image.composite(im, Image.new("RGB", im.size, "white"), keep).crop((305, 104, 427, 563))
    e = h / 2500
    im = im.resize((round(im.width * h / im.height), h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(5 * e))
    g = tl.lum(im)
    out = tl.clean(tl.poster(g, (.60, .74), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"])), max(3, int(9 * e) // 2 * 2 + 1))
    return Image.fromarray(out), Image.fromarray(((g < .86) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.5))


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        b.box(7, 7, 32, 50, "m"); b.box(8.6, 8.6, 28.8, 46.8, "g")
        plan(b, 12, 12, 1)
        note(b, 12, 30, 22, 9)
        dashed(b, 12, 43, 22, 9, 1, (12, 5))
        high, x, y = 50 * 50, 44.1, 7
    else:                                                    # the book lies open
        b.box(4, 4, 47, 28, "m")
        b.box(5.4, 5.4, 21.4, 25.2, "g"); b.box(28.2, 5.4, 21.4, 25.2, "g")
        s = 17.6 / 22
        plan(b, 7.3, 18 - 7 * s, s)
        note(b, 30.1, 9.5, 17.6, 7.4)
        dashed(b, 30.1, 19.1, 17.6, 7.4, .8, (12, 5))
        high, x, y = 30 * 50, 53.6, 3
    art, m = ear(b.p, high)
    b.im.paste(art, (round(x * 50), round(y * 50)), m)
    return b.image()
