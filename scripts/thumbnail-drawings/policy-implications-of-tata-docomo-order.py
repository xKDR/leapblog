"""Policy implications of the Tata-Docomo order (9 May 2017).

Shows   An old table telephone. Its cord has been pulled from the wall and runs out through an open door.
Yellow  The cord and its plug, the partner that is leaving.
Finding Japan's NTT Docomo put money into Tata Teleservices in 2009 and had to go to arbitration and to court to
        leave on the terms it had agreed. The article says that the ruling "presents an opportunity to reform the
        complex regulatory framework governing foreign investment in India", above all the rules on "exits from
        Indian investment, including price controls applicable to the entry and exit of foreign investment".
The real picture: "Ericsson Taxen ritn", the maker's drawing of the Ericsson table telephone, about 1890, public
        domain, Wikimedia Commons. Only the handset, its cradle and the foot are used, filled in black. The
        wiring and the lettering are taken out.
        https://commons.wikimedia.org/wiki/File:Ericsson_Taxen_ritn.jpg
Illustrative: the cord, the plug and the door are drawn. The telephone stands for a telephone company and is
neither firm's product.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

thumb = tl.drawing_tools()

FOLDER = "2017/05/policy-implications-of-tata-docomo-order"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Table telephone by L. M. Ericsson, the maker's drawing, about 1890, public domain, via Wikimedia Commons, changed.")
ALT = "An old table telephone whose yellow cord has been unplugged and runs out through an open door."

WORK = tl.CACHE / "policy-implications-of-tata-docomo-order"
S = tl.U * tl.SS
PART = (30, 32, 656, 428)                                       # on the copy 960 wide: handset, cradle and foot

DRUM = [(290, 272), (390, 272), (390, 360), (290, 360)]                                   # the column under the cradle
HORN = [(508, 186), (545, 206), (557, 178), (600, 178), (598, 215), (580, 258), (548, 277), (508, 292)]     # the mouthpiece

# phone: x, width; floor; door: x, top, width of the opening
# cord: the points it runs through, from the phone's foot; plug: where it ends, and its turn; k: scale of the plug
LAYOUT = {"square": dict(phone=(3.6, 37), floor=48, door=(45, 9.5, 14), k=1,
                         cord=((30.2, 46.6), (34, 47.2), (37.4, 51.4), (33, 55.4), (38.5, 57), (46, 54), (49.6, 49.5), (50.2, 44), (49.5, 40.6)), plug=(49.3, 39.8, -12)),
          "wide": dict(phone=(6, 32.5), floor=28.6, door=(46.5, 3.4, 10.6), k=.78,
                       cord=((29.4, 27.5), (33, 27.9), (36.6, 31), (42, 32.6), (47.5, 31.6), (50, 28.6), (50.5, 24.5), (50, 22)), plug=(49.9, 21.4, -12))}


def phone(b, x, base, w):
    """The telephone, filled in black with its lines left pale, standing on base."""
    im = tl.commons("File:Ericsson Taxen ritn.jpg", WORK, 960).crop(PART)
    k = w * S / im.size[0]
    size = (round(w * S), round(im.size[1] * k))
    a = np.asarray(im.resize(size, Image.LANCZOS), np.float32) / 255
    red = (a[..., 0] - a[..., 1] > .25) & (a[..., 0] > .45)
    ink = (tl.soft(a.max(-1), 1.5) < .55) & ~red
    wall = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))
    wide = Image.new("L", (size[0] + 2, size[1] + 2), 0)
    wide.paste(wall, (1, 1))
    ImageDraw.floodfill(wide, (0, 0), 128)
    at = lambda pts: [((u - PART[0]) * k + 1, (v - PART[1]) * k + 1) for u, v in pts]
    d = ImageDraw.Draw(wide)
    d.polygon(at(DRUM), fill=255)
    d.polygon(at(HORN), fill=255)
    d.rectangle([*at([(606, 190)])[0], *wide.size], fill=128)               # a speck on the paper
    body = np.asarray(wide)[1:-1, 1:-1] != 128
    body = np.asarray(Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.ModeFilter(9))) > 127
    inner = np.asarray(Image.fromarray((body * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(21))) > 127
    lines = np.asarray(Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 127
    out = np.zeros(size[::-1] + (3,), np.uint8)
    out[:] = b.p["m"]
    out[lines & inner] = b.p["g"]
    b.im.paste(Image.fromarray(out), (round(x * S), round(base * S - np.nonzero(body.any(1))[0].max())), Image.fromarray((body * 255).astype(np.uint8)))


def door(b, x, y, w, floor):
    """An open doorway with its door swung towards us on the right."""
    f = 1.3
    b.box(x - f, y - f, w + 2 * f, floor - y + f)
    b.box(x, y, w, floor - y, "q")
    b.poly([(x, floor), (x + w, floor), (x + w, floor - 5), (x, floor - 5)], "s")
    lean = w * .36
    b.poly([(x + w, y), (x + w - lean, y + 2.2), (x + w - lean, floor + 2.6), (x + w, floor)], "m")
    b.dot(x + w - lean + 1.3, (y + floor) / 2 + 2, .6, "g")


def plug(b, x, y, turn, k):
    """A two-pin plug pointing away from the cord, which joins it at x, y."""
    a = np.radians(turn)
    put = lambda pts: [(x + k * (u * np.cos(a) - v * np.sin(a)), y + k * (u * np.sin(a) + v * np.cos(a))) for u, v in pts]
    for s in (-1, 1):
        b.poly(put([(s * 1.1 - .4, -8.2), (s * 1.1 + .4, -8.2), (s * 1.1 + .4, -4), (s * 1.1 - .4, -4)]))
    b.poly(put([(-2.9, -5.4), (2.9, -5.4), (2.9, -2.2), (1.3, .6), (-1.3, .6), (-2.9, -2.2)]))
    b.poly(put([(-2.5, -5), (2.5, -5), (2.5, -2.3), (1, .6), (-1, .6), (-2.5, -2.3)]), "y")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    floor = at["floor"]
    b.box(3, floor, b.cols - 6, .8)
    door(b, *at["door"], floor)
    x, w = at["phone"]
    k, cord = at["k"], thumb.smooth(at["cord"], 90)
    for p in cord:
        b.dot(*p, 1.05 * k)
    phone(b, x, floor + .5, w)
    for p in cord:
        b.dot(*p, .65 * k, "y")
    plug(b, *at["plug"], k)
    return b.image()
