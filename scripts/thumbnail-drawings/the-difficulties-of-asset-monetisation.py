"""The difficulties of asset monetisation in the transmission sector (9 January 2024).

Shows   Transmission towers near Koradi, outside Nagpur, with a price tag hung on the line. Below, five coins that are
        only dotted outlines.
Yellow  The tag: lines offered to private operators.
Finding "It has been over one year since the introduction of the model and it has seen no uptake from states so far."
        The coins are outlines because no payment has come.
Picture Photograph by Ganesh Dhamodkar, 18 June 2012. CC BY 3.0, Wikimedia Commons:
        File:High-power lines coming from Koradi near Mahurzari - panoramio.jpg
Checked The place, author, date and licence, on the Commons page (its position is 21.220 N, 78.994 E).
Illustrative  Five coins is not a number from the article. The article does not name these towers, and who owns them was
        not established. A tag suggests a sale; the article describes a transfer for a limited time.
Changed in the picture  Only the dark steel and the clearer wires are kept, in one tone. The ground is a flat band.
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOLDER = "2024/01/the-difficulties-of-asset-monetisation"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Power lines near Koradi, Nagpur. Photograph by Ganesh Dhamodkar, 2012, CC BY 3.0, via Wikimedia Commons, changed. Tag and coins drawn by us."
ALT = "A yellow price tag hangs from a power line between two transmission towers, above five coins that are only dotted outlines."
WORK = thumblib.CACHE / "the-difficulties-of-asset-monetisation"
PHOTO = "File:High-power lines coming from Koradi near Mahurzari - panoramio.jpg"
S = thumblib.U * thumblib.SS

# the part of the photograph (1920 wide) used and where its top is laid; the foot of the towers;
# the tag: left edge, top, scale, where its string meets the wire; coins: first centre, step, height, radius
LAYOUT = {"square": ((340, 200, 1700, 1100), 3.0, 42.6, (27.5, 20.4, 1, 18.1), (9, 11.5, 53.3, 4.6)),
          "wide": ((0, 262, 1920, 1100), 0, 25.9, (27.6, 10.2, .74, 8.5), (8, 12, 31, 3.6))}


def steel(im, p):
    """The towers and the long wires of the photograph in one tone, without the loose specks: what is darker than the
    sky round it, and joined to the foot of the picture."""
    k = 64 * S / 1360                                       # always worked at the same scale
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    g = thumblib.soft(thumblib.lum(im), 3)
    rel = g - thumblib.soft(g, 90)
    a = np.asarray(Image.fromarray(((rel < -.045) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    w, h = a.shape[1] // 4, a.shape[0] // 4                 # a coarse copy is enough to find what joins what
    small = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BOX)) > 40
    seen = np.zeros_like(small)
    seen[-6:, :] = small[-6:, :]
    while True:
        grown = (np.asarray(Image.fromarray((seen * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0) & small
        if (grown == seen).all():
            break
        seen = grown
    keep = np.asarray(Image.fromarray((seen * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).resize(a.shape[::-1], Image.NEAREST)) > 0
    out = np.zeros(g.shape + (3,), np.uint8)
    out[:] = p["g"]
    out[a & keep] = p["m"]
    return Image.fromarray(thumblib.clean(out, 5))


def tag(b, x, y, u, hook):
    """A blank price tag, its left edge at x and its top at y, u the scale; its string goes up to hook."""
    mid = x + 7 * u
    b.box(x - u, y + 4 * u, 16 * u, 16.6 * u, "g")
    for j in range(5):
        b.box(mid - (3.8 + j) * u, y + (j - .8) * u, (7.6 + 2 * j) * u, 1.8 * u, "g")
    b.line([(mid, hook), (mid, y + 3 * u)], .7 * u)
    for j in range(5):
        b.box(mid - (3 + j * .9) * u, y + j * u, (6 + 1.8 * j) * u, 1.02 * u, "y")
    b.box(x, y + 5 * u, 14 * u, 14.4 * u, "y")
    b.box(mid - 1.2 * u, y + 2.2 * u, 2.4 * u, 2.4 * u)
    b.box(x + 3 * u, y + 9 * u, 8 * u, 1.8 * u)
    b.box(x + 3 * u, y + 13 * u, 5 * u, 1.8 * u)


def draw(shape):
    part, top, foot, hung, (first, step, cy, r) = LAYOUT[shape]
    b = thumblib.Board(shape, PAPER)
    im = steel(thumblib.commons(PHOTO, WORK, 1920).crop(part), b.p)
    if im.width != 64 * S:
        im = im.resize((64 * S, round(im.height * 64 * S / im.width)), Image.LANCZOS)
    b.im.paste(im, (0, round(top * S)))
    b.d = ImageDraw.Draw(b.im)
    if shape == "wide":
        b.box(38.3, 12.5, 3.6, .85, "g")                    # a scrap of another wire, left loose beside the tag
    b.box(0, foot, 64, b.rows - foot)
    tag(b, *hung)
    s = .8 * r / 4.6
    for i in range(5):
        cx = first + i * step
        for k in range(20):
            t = 2 * math.pi * k / 20
            b.box(cx + r * math.cos(t) - s / 2, cy + r * math.sin(t) - s / 2, s, s, "g")
        for dx, dy in ((-1.25, -1.25), (.25, -1.25), (-1.25, .25), (.25, .25)):
            b.box(cx + dx * s, cy + dy * s, s, s, "g")
    return b.image()
