"""Thumbnail for "India's communication surveillance through the Puttaswamy lens" (2018-05-18).

Shows   A reel tape recorder, from a photograph, with a private message on it: a conversation is being recorded.
Yellow  The private message.
Finding "There is no pre- or post-judicial oversight over the decision to place an individual under surveillance."
Picture Yauza 209 reel tape recorder, photograph by Retired electrician, 2021, CC0, Wikimedia Commons.
Changed The machine is cut out and put in flat tones; the maker's mark is covered and the knob, meter and buttons
        are redrawn. The speech bubble is ours.
Illustrative  The machine is a Soviet one for the home: a sign for phone tapping, not equipment used in India. The
        picture shows the recording, not the missing judge.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/05/indias-communication-surveillance"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Yauza 209 reel tape recorder, photograph by Retired electrician, 2021, CC0, via Wikimedia Commons, changed."
ALT = "A reel tape recorder seen from above with a yellow speech bubble on it."
WORK = tl.CACHE / "indias-communication-surveillance"


# how large the machine is against the square one, and the height in drawing pixels on which its point (660, 592) lands
LAYOUT = {"square": (1, 1600), "wide": (.73, 900)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, S = b.p, tl.U * tl.SS
    n_, mid = LAYOUT[shape]
    im = tl.commons("File:Yauza 209 (as is) 03.jpg", WORK, 1280)
    k = 2560 / 1138 * n_                                         # the machine is 1138 pixels wide
    x0, y0 = b.im.width / 2 - 660 * k, mid - 592 * k
    im = im.resize((round(1280 * k), round(1280 * k)), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 7 * n_)
    out = tl.clean(tl.poster(g, (.30, .645, .67), (p["m"], tl.mix(p["m"], p["s"], .4), p["s"], p["q"])), 21 if n_ == 1 else 15)
    reels = Image.new("L", im.size, 0)
    keep = Image.new("L", im.size, 0)
    q, d = ImageDraw.Draw(reels), ImageDraw.Draw(keep)
    d.rounded_rectangle([110 * k, 110 * k, 1218 * k, 1099 * k], 26 * k, fill=255)
    for cx, cy, r in ((368, 359, 275), (954, 361, 274)):
        for m in (q, d):
            m.ellipse([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k], fill=255)
    off = np.asarray(reels) < 127                                # the case itself: almost all black
    out[off] = p["m"]
    art = Image.fromarray(out)
    ImageDraw.Draw(art).ellipse([352 * k, 118 * k, 436 * k, 168 * k], fill=p["q"])           # a maker's mark
    dark, q = tl.mix(p["m"], p["s"], .55), ImageDraw.Draw(art)
    q.ellipse([(245 - 58) * k, (785 - 58) * k, (245 + 58) * k, (785 + 58) * k], fill=dark)     # a knob and a meter, drawn
    q.rectangle([(245 - 9) * k, (785 - 58) * k, (245 + 9) * k, 785 * k], fill=p["m"])
    q.rectangle([(1083 - 72) * k, 735 * k, (1083 + 72) * k, 835 * k], fill=dark)
    q.line([(1083 * k, 826 * k), (1120 * k, 752 * k)], fill=p["m"], width=round(9 * k))
    for cx in (245, 1083):
        for i in (-1, 0, 1):
            q.rectangle([(cx + i * 52 - 17) * k, 905 * k, (cx + i * 52 + 17) * k, 939 * k], fill=dark)
    b.im.paste(art, (round(x0), round(y0)), keep)
    b.d = ImageDraw.Draw(b.im)
    at = lambda x, y: ((x0 + x * k) / S, (y0 + y * k) / S)
    _, t = at(390, 690); w, h = 548 * k / S, 250 * k / S
    l, e = b.im.width / S / 2 - w / 2, n_
    b.box(l - .7 * e, t - .7 * e, w + 1.4 * e, h + 1.4 * e, "m")
    b.box(l, t, w, h, "y")
    b.poly([(l + 4 * e, t + h - .1), (l + 10.5 * e, t + h - .1), (l + 4 * e, t + h + 5 * e)], "y")
    for i, f in enumerate((.76, .76, .44)):
        b.box(l + w * .12, t + h * .2 + i * h * .24, w * f, 1.5 * e, "m")
    return b.image()
