"""Estimating customer complaints using Twitter feeds (14 May 2020).

Shows   A real bank in India, from an engraving of 1865, with its customers' messages going up above it: one for
        a normal week and three for the peak of the lockdown.
Yellow  The three messages: the rush of tweets in the lockdown.
Finding "at its peak, we find that all four banks witnessed tweet frequency that was three times higher than the
        pre-lockdown median for each bank."
Picture The New Oriental Bank and Share Market, Bombay, engraving from the Illustrated London News, 14 October
        1865. Public domain, Wikimedia Commons, in two halves (left half and right half), joined here.
Illustrative  The New Oriental Bank is long gone and is not one of the four banks in the article. Three messages to
        one follows the article's words; its chart shows a peak nearer four times on average (read by eye).
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/05/estimating-customer-complaints-using"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The New Oriental Bank, Bombay. Engraving from the Illustrated London News, 14 October 1865, public domain, via Wikimedia Commons, changed."
ALT = "An engraving of a bank in Bombay with one black message and three yellow messages rising above it."
WORK = tl.CACHE / "estimating-customer-complaints-using"
S = tl.U * tl.SS
LEFT = ("File:The New Oriental Bank and Share Market, Bombay, from the Illustrated London News, 1865 a very large scan "
        "of this engraving left half.jpg")
RIGHT = ('File:"The New Oriental Bank and Share Market, Bombay," from the Illustrated London News, 1865; a very large scan '
         'of this engraving *right half.jpg')
# the front of the bank, above the heads of the crowd, in pixels of the joined scan
FRONT = [(983, 836), (983, 808), (1010, 802), (1100, 753), (1732, 777), (1856, 826), (1932, 832), (1945, 860), (1929, 869),
         (1929, 1208), (992, 1208), (992, 848)]
# a message's width, height and pixel, the gap between messages, their tops, the bank's width and foot, the ground
LAYOUT = {"square": (11, 9.5, 1, 3, (14, 11, 8, 5), 53, 56.5, (4.5, 55, 2)),
          "wide": (9, 6.6, .75, 4, (4.4, 3.3, 2.2, 1.1), 44, 33.6, (9, 46, 1.3))}


def bubble(b, x, y, w, h, c, t):
    """A speech bubble: a box with its corners cut by one pixel, and a tail in steps at the bottom."""
    b.box(x + t, y, w - 2 * t, h, c); b.box(x, y + t, w, h - 2 * t, c)
    for i in range(3):
        b.box(x + 2 * t, y + h + i * t - .05, (3 - i) * t, t + .05, c)


def engraving():
    """The two halves of the scan, joined. Their names shorten to the same one, so each has its own folder."""
    left = tl.commons(LEFT, WORK / "left", None).convert("L")
    right = tl.commons(RIGHT, WORK / "right", None).convert("L")
    im = Image.new("L", (1389 + right.width, left.height), 255)
    im.paste(left, (0, 0))
    im.paste(right.crop((130, 0, right.width, right.height)), (1519, 15))
    return im


def draw(shape):
    b = tl.Board(shape, PAPER)
    bw, bh, t, gap, tops, w, base, (gx, gw, gh) = LAYOUT[shape]
    x0 = (64 - 4 * bw - 3 * gap) / 2
    u = bh / 9.5
    for i, y in enumerate(tops):
        x = x0 + i * (bw + gap)
        bubble(b, x, y, bw, bh, "m" if i == 0 else "y", t)
        c = "g" if i == 0 else "m"
        b.box(x + bw * .2, y + 2.6 * u, bw * .6, 1.3 * u, c); b.box(x + bw * .2, y + 5.6 * u, bw * (4.2 / 11), 1.3 * u, c)
    xs, ys = [q[0] for q in FRONT], [q[1] for q in FRONT]
    c = (min(xs), min(ys), max(xs), max(ys))
    im = engraving()
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon(FRONT, fill=255)
    size = (round(w * S), round(w * S * (c[3] - c[1]) / (c[2] - c[0])))
    im, m = im.crop(c).resize(size, Image.LANCZOS), m.crop(c).resize(size, Image.LANCZOS)
    p = b.p
    art = Image.fromarray(tl.ramp(tl.soft(tl.lum(im), 1.5), [(0, p["m"]), (.48, p["m"]), (.7, p["s"]), (.86, p["q"]), (1, p["q"])]))
    b.im.paste(art, (round((64 - w) / 2 * S), round(base * S) - size[1]), m)
    b.box(gx, base, gw, gh, "m")
    return b.image()
