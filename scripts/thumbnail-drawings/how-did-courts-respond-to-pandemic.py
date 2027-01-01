"""How did courts respond to the pandemic lockdowns: Evidence from the NCLT (27 March 2022).

Shows   A real empty courtroom, and over it a large screen with six places, of which three are filled.
Yellow  The three cases closed in each courtroom a day in 2021, where six were closed in 2019.
Finding "there was a decline in 2020 to 2 cases per courtroom per day from a disposal of 6 cases per courtroom per
        day in 2019. The output went up to 3 cases disposed per courtroom per day in 2021." The low point of
        2020, two cases, is not shown.
Illustrative: the courtroom is an American one of the first half of the twentieth century. It stands for any
courtroom and is not the NCLT. The screen is drawn.

The real picture: "Interior Court House", a negative in the Harris & Ewing Collection, Library of Congress,
between 1905 and 1945, public domain, Wikimedia Commons,
https://commons.wikimedia.org/wiki/File:Interior_Court_House_LOC_hec.14457.jpg . A hanging lamp, a blot and
faint lines on the wall were painted out; in the wide picture the wall lamps and the upper parts of the
windows, which the screen would cut through, were painted out too. The screen hides a carved eagle.
"""
import pathlib
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/03/how-did-courts-respond-to-pandemic"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("An empty courtroom. Photograph from the Harris & Ewing Collection, Library of Congress, between 1905 and 1945, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "An empty courtroom under a large screen with six places, three of them filled in yellow and three only dotted."

WORK = tl.CACHE / "how-did-courts-respond-to-pandemic"

# crop    the part of the photograph, in pixels of the copy 1920 wide
# wall    parts of the wall left plain
# screen  x, y, width, height; rim; gap between places; places in a row
# text    widths of the three lines, their left from the middle, first line, distance, thickness; outline: squares across, down, size
LAYOUT = {"square": dict(crop=(575, 60, 1870, 1355), wall=((40, 0, 24, 5), (0, 5, 5.9, 25), (58.7, 5, 5.3, 33.5), (22.4, 29.3, 1.3, 1.2)),
                         screen=(6, 5, 52, 24), rim=1.3, gap=1.6, row=3, text=((6, 6, 3.6), 3, 1.55, 1.95, 1.1), dots=(12, 7, .6)),
          "wide": dict(crop=(80, 285, 1870, 1292), wall=((0, 0, 64, 14.2),),
                       screen=(3, 2.4, 58, 10.6), rim=1, gap=1.3, row=6, text=((4.4, 4.4, 2.6), 2.2, 1.2, 1.45, .8), dots=(11, 9, .5))}


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    im = tl.commons("File:Interior Court House LOC hec.14457.jpg", WORK, 1920)
    if im.width != 1920:
        im = im.resize((1920, 1548), Image.LANCZOS)
    g = tl.soft(tl.lum(im.crop(at["crop"]).resize(b.im.size, Image.LANCZOS)), 2)
    b.ground(tl.ramp(g, ((.07, p["m"]), (.3, tl.mix(p["m"], p["s"], .62)), (.42, p["s"]), (.52, p["q"]), (.57, p["g"]))))
    for q in at["wall"]:
        b.box(*q, "g")
    x, y, w, h = at["screen"]
    r, gap, row = at["rim"], at["gap"], at["row"]
    b.box(x - .7, y - .7, w + 1.4, h + 1.4, "g")
    b.box(x, y, w, h); b.box(x + r, y + r, w - 2 * r, h - 2 * r, "g")
    lines = 6 // row
    tw, th = (w - 2 * r - (row + 1) * gap) / row, (h - 2 * r - (lines + 1) * gap) / lines
    widths, half, first, step, thick = at["text"]
    nx, ny, t = at["dots"]
    for i in range(6):
        xx, yy = x + r + gap + (i % row) * (tw + gap), y + r + gap + (i // row) * (th + gap)
        if i < 3:                                          # closed
            b.box(xx, yy, tw, th, "y")
            for j, l in enumerate(widths):
                b.box(xx + tw / 2 - half, yy + first + j * step, l, thick)
        else:                                              # would have been closed before the pandemic
            for c in range(nx):
                for q in range(ny):
                    if c in (0, nx - 1) or q in (0, ny - 1):
                        b.box(xx + c * (tw - t) / (nx - 1), yy + q * (th - t) / (ny - 1), t, t)
    return b.image()
