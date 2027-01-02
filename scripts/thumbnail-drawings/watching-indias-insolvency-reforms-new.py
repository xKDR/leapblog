"""Thumbnail for "Watching India's insolvency reforms: A new dataset of insolvency cases" (2017-08-30).

Shows: A real engraved telescope trained on eleven case files, each of them ten cases.

Yellow: the eleven files: the 110 decided cases that the authors collected and read. The article: "Of the
110 cases that were disposed off during the sample period, 75 percent of the cases were triggered by
creditors."

The real picture: Buckingham telescope, engraving in The Engineer, artist unknown, 1869. public domain,
Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Buckingham_telescope_-_Im1869EnV27-p005.jpg

Illustrative or chosen: Each black square is a case: eleven files of ten make 110. The observatory, the man
and the yard in the engraving are left out. The telescope stands for close watching and is not in the
article.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/08/watching-indias-insolvency-reforms-new"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Mr Buckingham's telescope. Engraving from The Engineer, artist not named, 1869, public domain, via Wikimedia "
          "Commons, changed.")
ALT = "An old telescope on a pillar pointing up at eleven yellow case files, each holding ten small black squares."
WORK = tl.CACHE / "watching-indias-insolvency-reforms-new"
S = tl.U * tl.SS
# Outlines on a copy of the engraving 500 wide: the tube with its small finder, the arm with its weight, the pillar.
PARTS = (
    [(29, 343), (60, 317), (66, 320), (63, 333), (100, 302), (150, 264), (200, 222), (250, 188), (300, 154), (350, 121), (405, 86),
     (407, 77), (425, 68), (471, 32), (480, 40), (493, 62), (490, 66), (434, 107), (433, 112), (427, 114), (402, 131), (350, 168),
     (300, 206), (265, 234), (266, 245), (254, 254), (240, 268), (222, 273), (216, 262), (200, 271), (150, 306), (100, 342), (72, 369), (62, 376),
     (55, 373), (41, 373), (38, 369), (46, 362), (41, 350), (36, 342), (31, 345)],
    [(252, 254), (258, 254), (302, 300), (308, 304), (309, 313), (316, 312), (326, 316), (329, 327), (315, 341), (303, 334), (303, 322), (289, 314),
     (287, 306), (262, 278)],
    [(242, 264), (262, 265), (268, 276), (265, 300), (270, 346), (275, 352), (286, 545), (293, 552), (268, 559), (214, 559), (214, 551), (217, 549),
     (226, 350), (222, 342), (218, 328), (224, 322), (235, 320)],
)


def telescope(b, x, y, k):
    """The telescope alone; its left and top (29, 32 on the copy) go to x, y; k cells a pixel."""
    im = tl.commons("File:Buckingham telescope - Im1869EnV27-p005.jpg", WORK, 500).crop((29, 32, 494, 560))
    size = (round(im.size[0] * k * S), round(im.size[1] * k * S))
    mask = Image.new("L", size, 0)
    for part in PARTS:
        ImageDraw.Draw(mask).polygon([((px - 29) * k * S, (py - 32) * k * S) for px, py in part], fill=255)
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 2)
    art = tl.clean(tl.poster(g, (.5, .69), (b.p["m"], b.p["s"], b.p["q"])), 5)
    at = (round(x * S) - 20, round(y * S) - 20)
    mask = ImageOps.expand(mask, 20)
    b.im.paste(b.p["m"], at, mask.filter(ImageFilter.MaxFilter(13)))      # a firm edge, so that it reads when small
    b.im.paste(ImageOps.expand(Image.fromarray(art), 20), at, mask)


def file(b, x, y, w):
    """A case file, w cells wide, holding ten cases; x, y is its left top."""
    h = w * 1.12
    b.box(x, y, w * .5, h * .3, "y")
    b.box(x, y + h * .14, w, h * .86, "y")
    d = w * .1
    for i in range(10):
        b.box(x + w * (.14 + .155 * (i % 5)), y + h * (.45 + .22 * (i // 5)), d, d)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        w, gap = 7, 2
        for r, n in enumerate((6, 5)):
            for i in range(n):
                file(b, 32 - (n * (w + gap) - gap) / 2 + i * (w + gap), 4.6 + r * 9.8, w)
        telescope(b, 15.5, 24.9, .0657)
        b.box(9, 59.6, 46, .8)
    else:
        w, gap = 5.6, 1.6
        for i in range(11):
            r, c = divmod(i, 4)
            file(b, 33 + c * (w + gap), 5.5 + r * 8.6, w)
        telescope(b, 4, 3.4, .0545)
        b.box(4, 31.8, 56, .7)
    return b.image()
