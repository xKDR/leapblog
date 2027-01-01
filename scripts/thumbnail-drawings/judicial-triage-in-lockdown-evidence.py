"""Thumbnail for "Judicial triage in the lockdown: Evidence from India's largest commercial tribunal" (2020-10-14).

Shows: a wall of government file boxes from an engraving of 1892, with one large case file called
forward and marked with a gavel.

Yellow: the one case file that is heard, out of all that wait. The article: "The share of IBC cases
dropped from 68% in the pre-lockdown phase to 11% during lockdown." When a court can hear few cases,
it must choose, and the tribunal chose company schemes over insolvency.

The real picture: a room in the Department of Justice, Washington, D.C., fitted with document files.
Engraving in a catalogue of the Office Specialty Mfg. Co., 1892, public domain, Wikimedia Commons. https://commons.wikimedia.org/wiki/File:Files_in_the_Department_of_Justice,_1892.jpg
Commons gives no author, but the block is signed at its lower right "Higinbotham Rochester", so the
credit names him.

Illustrative: the wall is in the United States, not in an Indian tribunal. It stands for a court with
more files than it can hear. The two men in the engraving are left outside the picture. No share from
the article is drawn, and the file and the gavel are invented.
"""
import math
import pathlib
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/10/judicial-triage-in-lockdown-evidence"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Files in the Department of Justice, Washington. Engraving signed Higinbotham, in an Office Specialty Mfg. Co. "
          "catalogue, 1892, public domain, via Wikimedia Commons, changed.")
ALT = "A wall of old government file boxes, with one large yellow case file marked with a gavel in front of it."

WORK = tl.CACHE / "judicial-triage-in-lockdown-evidence"


def gavel(b, cx, cy, s, k="m"):
    """A gavel s cells across, over its block."""
    c, n = math.cos(math.radians(-40)), math.sin(math.radians(-40))

    def r(x0, y0, x1, y1):
        b.poly([(cx + x * c - y * n, cy + x * n + y * c)
                for x, y in ((x0 * s, y0 * s), (x1 * s, y0 * s), (x1 * s, y1 * s), (x0 * s, y1 * s))], k)
    r(-.34, -.42, .1, -.12)                                  # the head, and its two bands
    r(-.44, -.46, -.37, -.08)
    r(.13, -.46, .2, -.08)
    r(-.18, -.1, -.06, .62)                                  # the handle
    b.box(cx - s * .55, cy + s * .42, s * .6, s * .1, k)


# the part of the engraving, on the copy 1920 pixels wide (the right-hand wall, with no person in it);
# the file: x, y, w, h; the width of its tab; the gavel: x, y, size; the lines of writing: x, y, step, lengths
LAYOUT = {"square": ((1090, 40, 1888, 838), (15, 15, 34, 36), 34 * .42, (15 + 34 / 2 + 1, 15 + 10.5, 17), (20, 38, 3.6, (24, 11, 24))),
          "wide": ((928, 262, 1888, 802), (11, 8, 42, 23), 15, (24, 17.9, 17), (34, 14, 4.6, (14, 7, 14)))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    wall, (x, y, w, h), tab, hammer, (lx, ly, step, lengths) = LAYOUT[shape]
    im = tl.commons("File:Files in the Department of Justice, 1892.jpg", WORK, 1920).crop(wall)
    g = tl.soft(tl.lum(im.resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)), 5)
    b.ground(tl.clean(tl.poster(g, (.38, .62), (b.p["s"], b.p["q"], b.p["g"])), 7))
    b.box(x - 1.4, y - 4, tab + 2.8, 6, "m")
    b.box(x - 1.4, y - 1.4, w + 2.8, h + 2.8, "m")
    b.box(x, y - 2.6, tab, 4, "y")
    b.box(x, y, w, h, "y")
    gavel(b, *hammer)
    for i, v in enumerate(lengths):
        b.box(lx, ly + i * step, v, 1.5, "m")
    return b.image()
