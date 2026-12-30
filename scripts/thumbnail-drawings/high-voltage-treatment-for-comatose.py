"""High-Voltage Treatment for a Comatose Elephant: a review of Unshackling the Elephant by Anand Prasad.

Shows      The High Court at Calcutta in an archive photograph, with scaffolding drawn round its
           tower: an old court under careful repair, still standing, not pulled down.
Yellow     The scaffolding, for the modernising of court processes that the review calls a safe bet.
Finding    "These are safe bets. They enhance capacity without demanding discretionary overreach."
           The review is wary of the book's more radical proposals, which the picture leaves out.
Picture    The High Court at Calcutta, unknown photographer, from Indian Engineering, 1888, public
           domain. https://commons.wikimedia.org/wiki/File:High_Court_Calcutta.jpg
Not data   The scaffolding is our metaphor: it was never there, and the number of poles and decks means
           nothing. The review is about India's courts in general and does not name this one. The
           street is laid in as one flat tone.
"""
import pathlib
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

SLUG = "high-voltage-treatment-for-comatose"
FOLDER = "2025/12/" + SLUG
PAPER = "beige"
KIND = "real picture"
CREDIT = "The High Court at Calcutta. Unknown photographer, 1888, public domain, via Wikimedia Commons. Scaffolding drawn by us."
ALT = "The High Court at Calcutta in an archive photograph, with yellow scaffolding drawn round its tower."


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    # the window in the photograph's own pixels (1616 wide)
    x0, y0, side = (575, 128, 770) if shape == "square" else (310, 172, 1266)
    im = tl.commons("File:High Court Calcutta.jpg", tl.CACHE / SLUG)
    k = im.width / 1616
    im = im.crop([round(v * k) for v in (x0, y0, x0 + side, y0 + side * b.h / b.w)]).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 3 if shape == "square" else 2)
    # a printed plate, so smooth tones: the paper's four, in order
    flat = tl.ramp(g, [(.06, p["m"]), (.42, tl.mix(p["m"], p["s"], .7)), (.62, p["s"]), (.8, p["q"]), (.9, p["g"])])
    c = 64 / side
    street = (856 - y0) * c
    flat[round(street * tl.U * tl.SS):] = p["m"]               # the street, one flat tone
    b.ground(flat)
    if shape == "square":
        b.box(0, 0, (617 - x0) * c, street, "g")               # trees and carriages at the left edge
        poles, decks, top, foot, left, wide = (8, 14, 24, 30), (13, 22, 31, 40, 49), 9, 62, 6, 27
    else:
        poles, decks, top, foot, left, wide = (18, 22, 28, 32), (6, 11.5, 17, 22.5, 28), 3, 35.25, 16.5, 18
    for x in poles:
        b.box(x - .25, top - .25, 1.5, foot - top + .25, "g")
    for y in decks:
        b.box(left - .25, y - .25, wide + .5, 1.5, "g")
    for x in poles:
        b.box(x, top, 1, foot - top, "y")
    for y in decks:
        b.box(left, y, wide, 1, "y")
    return b.image().quantize(72, dither=Image.NONE).convert("RGB")
