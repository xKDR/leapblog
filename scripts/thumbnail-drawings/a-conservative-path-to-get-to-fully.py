"""A conservative path to get to a fully working Linux computer (25 July 2023).

Shows   A laptop with a terminal open: the prompt and an installation bar of twelve blocks. Tux, the Linux mascot, sits
        in front of it.
Yellow  The twelve blocks, one for each month of waiting. Tux's beak and feet are yellow too, as they always are.
Finding "For me, this minimum delay is 1 year: once the linux kernel is atleast a year younger than the laptop, I'm in
        good shape." One year is drawn as twelve months.
Picture Tux, by OpenClipart-Vectors, after the design by Larry Ewing and The GIMP. CC0, Wikimedia Commons:
        File:Linux mascot tux.png
Checked The licence: the Commons page marks this file CC0 (a Pixabay file of 2017, its licence confirmed by a Commons
        reviewer in 2023). It is not the original File:Tux.svg, which is marked "Attribution".
Changed in the picture  Tux is cut to the paper's colours and one stray speck is removed. The laptop is ours.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOLDER = "2023/07/a-conservative-path-to-get-to-fully"
PAPER = "blush"
KIND = "object"
CREDIT = "Tux: OpenClipart-Vectors, after the design by Larry Ewing, CC0, via Wikimedia Commons, changed."
ALT = "Tux, the Linux penguin, sits in front of a laptop whose terminal shows a prompt and twelve yellow blocks."
WORK = thumblib.CACHE / "a-conservative-path-to-get-to-fully"
TUX = "File:Linux mascot tux.png"
S = thumblib.U * thumblib.SS


def tux(b, x, base, h, halo):
    """Tux, h cells high, standing on base with his centre at x, with a clear margin round him."""
    thumblib.commons(TUX, WORK)                             # checks the licence and fetches the file
    src = Image.open(WORK / "sources" / "commons-linux-mascot-tux.png").convert("RGBA")      # again, for its transparency
    a = np.asarray(src).astype(int)
    r, bl, al = a[..., 0], a[..., 2], a[..., 3]
    white, warm = (r > 128) & (bl > 128), (r > 128) & (bl <= 128)
    warm[780:810, 825:850] = False                          # a stray speck in the source
    out = np.zeros(a.shape, np.uint8)
    out[..., :3] = b.col("m")
    out[white, :3] = b.col("g")
    out[warm, :3] = b.col("y")
    out[..., 3] = (al > 127) * 255
    if (al > 127).mean() > .99:                             # a flat white background: flood it from the corners
        m = Image.fromarray((white * 255).astype(np.uint8))
        w, hh = m.size
        for c in ((0, 0), (w - 1, 0), (0, hh - 1), (w - 1, hh - 1)):
            if m.getpixel(c) == 255:
                ImageDraw.floodfill(m, c, 128)
        out[..., 3] = np.where(np.asarray(m) == 128, 0, 255)
    im = Image.fromarray(out, "RGBA")
    H = round(h * S)
    W = round(H * im.width / im.height)
    im = im.resize((W, H), Image.LANCZOS)
    X, Y = round(x * S - W / 2), round(base * S - H)
    pad = round(halo * S) + 4
    m = Image.new("L", (W + 2 * pad, H + 2 * pad), 0)
    m.paste(im.getchannel("A"), (pad, pad))
    m = m.filter(ImageFilter.GaussianBlur(halo * S / 2)).point(lambda v: 255 if v > 12 else 0).filter(ImageFilter.GaussianBlur(1.5))
    b.im.paste(b.col("g"), (X - pad, Y - pad), m)
    b.im.paste(im, (X, Y), im)


def prompt(b, x, y, u):
    """The chevron and the cursor of a command line, u the size of one pixel."""
    for i in range(4):
        b.box(x + i * u, y + i * u, 2 * u, u, "g")
        b.box(x + i * u, y + (6 - i) * u, 2 * u, u, "g")
    b.box(x + 7 * u, y + 6 * u, 5 * u, u, "g")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        b.box(5, 8.5, 53, 40); b.box(3, 48.5, 50, 1.5); b.box(2, 50, 48, 3)
        b.box(6.5, 10, 50, 37, "g"); b.box(7.5, 11, 48, 35)
        prompt(b, 11.5, 15, 1.6)
        x, y, w, h, dx, dy, who = 11.5, 30.5, 3.1, 4.4, 3.9, 5.6, (47.5, 56, 34, .9)
    else:
        b.box(5, 2, 54, 27); b.box(3, 29, 50, 1.2); b.box(2, 30.2, 48, 2)
        b.box(6.25, 3.25, 51.5, 24.5, "g"); b.box(7.05, 4.05, 49.9, 22.9)
        prompt(b, 10.5, 6.6, 1.1)
        x, y, w, h, dx, dy, who = 10.5, 16.7, 3.6, 3.3, 4.4, 4.1, (48.5, 34.4, 27, .75)
    for i in range(12):                                     # two rows of six
        b.box(x + i % 6 * dx, y + i // 6 * dy, w, h, "y")
    tux(b, *who)
    return b.image()
