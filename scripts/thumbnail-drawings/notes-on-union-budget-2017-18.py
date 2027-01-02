"""Thumbnail for "Notes on Union Budget 2017-18" (2017-02-09).

Shows: a leather despatch box, the kind of box a finance minister carries the budget in. With it are ten
sheets of paper. Three are ticked. Seven are only dotted outlines.

Yellow: the three ticked sheets, what this budget did well.

Finding: the budget keeps good house but leaves the long-standing problems where they were. The three ticks:
"The budget scores reasonably well on fiscal prudence, changes in the reporting formats, and reform of the
budget process." The seven blanks: the article then lists, numbered 1 to 7, fiscal issues that need to be
addressed in the medium to long term, and says the budget "does not do much to address most of the persistent
fiscal issues in India".

The real picture: "Box, despatch (AM 1961.65-1)", a red leather despatch box used by Queen Victoria for her
letters to the prime minister Benjamin Disraeli. Photograph by Auckland Museum, CC BY 4.0, Wikimedia Commons.
Cut out and recoloured. It is not a budget box: it stands for the case in which a budget
is brought to parliament.
https://commons.wikimedia.org/wiki/File:Box,_despatch_(AM_1961.65-1).jpg

To note: on some of the seven issues the article sees a small step forward. The blanks mean not settled.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/notes-on-union-budget-2017-18"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A leather despatch box used by Queen Victoria for letters to her prime minister. Photograph by Auckland Museum, "
          "CC BY 4.0, via Wikimedia Commons, changed.")
ALT = ("An old leather despatch box with gilt ornament on its lid. Beside it are ten sheets of paper: three are yellow and "
       "ticked, and seven are only dotted outlines.")

WORK = tl.CACHE / "notes-on-union-budget-2017-18"
S = tl.U * tl.SS
LID = [(222, 90), (640, 78), (1084, 86), (1100, 128), (1239, 632), (1233, 655), (760, 655), (60, 642), (56, 628), (208, 120)]
FRONT = [(56, 628), (60, 646), (168, 760), (178, 764), (700, 773), (1132, 771), (1146, 764), (1236, 652), (1239, 632)]


def picture():
    f = next(iter((WORK / "sources").glob("*despatch-am-1961-65-1*")), None)
    return Image.open(f).convert("RGB") if f else tl.commons("File:Box, despatch (AM 1961.65-1).jpg", WORK, 1280)


def box(b, x, y, w):
    """The box w cells wide, its corner at x, y."""
    im = picture()
    q, k = im.size[0] / 1280, w / 1184
    im = im.crop([round(v * q) for v in (56, 78, 1240, 774)])
    size = (round(1184 * k * S), round(696 * k * S))
    im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    green = a[..., 1]                                            # gold is bright in green light, red leather is dark
    gilt = tl.soft(np.clip((green - tl.soft(green, 32 * k * 25)) * 4, 0, 1), 2.2)
    p = b.p
    arr = tl.poster(gilt, (.20, .30), (p["m"], tl.mix(p["m"], p["s"], .5), p["q"]))
    face = Image.new("L", size, 0)
    at = lambda pts: [((u - 56) * k * S, (v - 78) * k * S) for u, v in pts]
    ImageDraw.Draw(face).polygon(at(FRONT), fill=255)
    front = Image.new("RGB", size, tl.mix(p["m"], p["s"], .5))
    seam = at([(70, 655), (92, 678), (640, 690), (1206, 684), (1228, 655)])        # where the lid meets the box
    ImageDraw.Draw(front).line(seam[1:4], fill=p["m"], width=round(.4 * S))
    arr = np.where((np.asarray(face) > 127)[..., None], np.asarray(front), arr)
    mask = face.copy()
    ImageDraw.Draw(mask).polygon(at(LID), fill=255)
    out = Image.fromarray(arr.astype(np.uint8)).quantize(8, dither=Image.NONE).filter(ImageFilter.ModeFilter(5)).convert("RGB")
    b.im.paste(out, (round(x * S), round(y * S)), mask)


def sheet(b, x, y, w, h, done):
    """One sheet of paper: ticked, or only a dotted outline."""
    if done:
        b.box(x, y, w, h, "y")
        b.line([(x + w * .24, y + h * .5), (x + w * .43, y + h * .67), (x + w * .77, y + h * .33)], w * .13)
        return
    t = .5
    nx, ny = round(w / 1.05), round(h / 1.05)
    for i in range(nx + 1):
        for v in (y, y + h - t):
            b.box(x + i * (w - t) / nx, v, t, t)
    for j in range(1, ny):
        for u in (x, x + w - t):
            b.box(u, y + j * (h - t) / ny, t, t)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        box(b, 6, 5.5, 52)
        for i in range(10):
            r, c = divmod(i, 5)
            sheet(b, 10 + c * 9.4, 40.6 + r * 10.2, 6.4, 8.2, i < 3)
    else:
        box(b, 3.5, 9.2, 30)
        for i in range(10):
            r, c = divmod(i, 5)
            sheet(b, 37 + c * 4.85, 11.2 + r * 7.6, 4.1, 6, i < 3)
    return b.image()
