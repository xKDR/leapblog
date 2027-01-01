"""Thumbnail for "A glitch in the payments at the U2 concert, and lessons for design principles" (2019-12-25).

Shows: a tap-to-pay card snapped in two.

Yellow: the card's chip and its radio sign, now on separate pieces. The article: "Customers were informed that food and
beverages could only be purchased at the concert venue using the RFID card". And: "In the event, the grand scheme
collapsed because it just did not work."

Illustrative: the card is drawn and is not a copy of the concert's card. The real card did not break: the system
behind it did. It has no number, name or brand.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/12/a-glitch-in-payments-at-u2-concert-and"
PAPER = "sage"
KIND = "object"
CREDIT = ""
ALT = "A payment card snapped in two, with its yellow chip on one piece and its yellow radio sign on the other."

# the card's size against the square
LAYOUT = {"square": 1, "wide": .89}

def draw(shape):
    b = tl.Board(shape, PAPER)
    u = 50 * LAYOUT[shape]                                         # one cell, in drawing pixels
    W, H = round(48 * u), round(31 * u)
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    m, y, g, s = (b.p[k] + (255,) for k in "mygs")
    R = lambda a, c, w, h, k: d.rectangle([round(a * u), round(c * u), round((a + w) * u) - 1, round((c + h) * u) - 1], fill=k)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 2 * u, fill=m)
    R(5, 8.4, 9, 7.4, y); R(8, 10.4, 3, 3.4, m)                                # the chip
    for c in (10.4, 13.2):
        R(5, c, 3, .6, m); R(11, c, 3, .6, m)
    for i in range(4):                                                        # a card number with no number
        for j in range(4):
            R(4.6 + i * 10.4 + j * 2, 20, 1.2, 1.2, g)
    R(5, 25, 15, 1.2, s)
    for r in (3.4, 6.2, 9):                                                   # the radio sign
        d.arc([(36.8 - r) * u, (10.5 - r) * u, (36.8 + r) * u, (10.5 + r) * u], -42, 42, fill=y, width=round(1.3 * u))
    steps = [(28, -1), (28, 5), (25, 5), (25, 10), (29, 10), (29, 16), (24, 16), (24, 22.5), (27, 22.5), (27, 32)]
    for side in (0, 1):
        mask = Image.new("L", (W, H), 0)
        far = -5 if side == 0 else 60
        ImageDraw.Draw(mask).polygon([(far * u, -u)] + [(a * u, c * u) for a, c in steps] + [(far * u, 32 * u)], fill=255)
        half = Image.composite(card, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask)
        half = half.rotate(7 if side == 0 else -7, resample=Image.BICUBIC, expand=True)
        x = b.cols * 25 - half.width // 2 + (-3.2 if side == 0 else 3.2) * u
        b.im.paste(half, (round(x), b.rows * 25 - half.height // 2), half)
    return b.image()
