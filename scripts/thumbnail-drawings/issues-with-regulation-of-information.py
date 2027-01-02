"""Issues with the regulation of Information Utilities (12 July 2017).

Shows   A great iron safe that has been broken into. One door stands open, the other is burnt through, and
        sheets of records have spilled out.
Yellow  The records of debt that were meant to be safe inside.
Finding The rules leave the new stores of debt records open to misuse and loss, so a court may not trust
        what they hold: "Without them, it is difficult to detect if the IU loses data or manipulates it in
        connivance with parties to the debt. The information in the IU loses its sanctity, so that judges
        can no longer trust it."
The real picture: an iron safe cracked with an oxygen cutter, in the police museum in Dresden, 1922, a press
photograph from the Spaarnestad collection (SFA022818117), photographer not named, public domain,
Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:Een_ijzeren_brandkast,_die_met_een_zuurstofapparaat_is_gekraakt,_in_het_politiemuseum_in_Dresden,_SFA022818117.jpg
Illustrative: the yellow sheets are drawn, and five is not a count from the article. The burglary stands
for the gaps in the rules. Nobody is said to have broken into an information utility.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/07/issues-with-regulation-of-information"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("An iron safe broken into with an oxygen cutter, police museum, Dresden. Photograph, photographer not named, 1922, Spaarnestad "
          "collection, public domain, via Wikimedia Commons, changed.")
ALT = "An old iron safe that has been broken open, with yellow sheets of records spilling out of it."

WORK = tl.CACHE / "issues-with-regulation-of-information"
S = tl.U * tl.SS
# the edge of the safe on a copy 745 wide
SAFE = [(130, 198), (162, 196), (162, 173), (302, 175), (302, 130), (312, 125), (309, 112), (314, 98), (320, 86), (327, 98), (330, 112),
        (328, 123), (350, 122), (385, 112), (420, 97), (448, 84), (470, 62), (476, 45), (482, 45), (490, 62), (512, 84), (545, 104),
        (580, 120), (610, 126), (646, 124), (643, 108), (648, 92), (655, 78), (662, 92), (667, 108), (664, 125), (745, 126), (745, 862),
        (690, 886), (655, 911), (636, 911), (470, 862), (308, 815), (306, 772), (150, 742), (130, 735)]
TOP, LOW, LEFT, RIGHT = 45, 911, 130, 745

# safe: left, top, height. sheets: centre x, y, turn, and their size
LAYOUT = {
    "square": dict(safe=(21.8, 4.2, 51), size=(8.4, 10.9),
                   sheets=((17.2, 44.4, 24), (26.5, 49.4, -16), (38, 50.8, 14), (12.8, 52, -32), (33, 39, -28))),
    "wide": dict(safe=(36, 2.6, 29.4), size=(6, 7.8),
                 sheets=((15.4, 27, 16), (24.4, 22.6, -22), (32.6, 28, 12), (45, 28.6, -14), (41.6, 20.8, -30))),
}


def sheet(b, cx, cy, turn, w, h):
    t = np.radians(turn)
    at = lambda u, v: (cx + u * np.cos(t) - v * np.sin(t), cy + u * np.sin(t) + v * np.cos(t))
    page = [at(-w / 2, -h / 2), at(w / 2, -h / 2), at(w / 2, h / 2), at(-w / 2, h / 2)]
    b.line(page + page[:1], 1.1, "m")
    b.poly(page, "y")
    for i in range(5):                                                    # its lines, in square pixels
        v = -h / 2 + h * (.2 + .15 * i)
        for j in range((6, 6, 4, 6, 3)[i]):
            u, s = -w / 2 + w * (.17 + .125 * j), w * .045
            b.poly([at(u - s, v - s), at(u + s, v - s), at(u + s, v + s), at(u - s, v + s)], "m")


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p = b.p
    left, top, high = at["safe"]
    im = tl.commons("File:Een ijzeren brandkast, die met een zuurstofapparaat is gekraakt, in het politiemuseum in Dresden, "
                    "SFA022818117.jpg", WORK, 1280)
    f, k = im.size[0] / 745, high * S / (LOW - TOP)
    im = im.crop([round(v * f) for v in (LEFT, TOP, RIGHT, LOW)])
    size = (round((RIGHT - LEFT) * k), round((LOW - TOP) * k))
    g = tl.soft(tl.lum(im.resize(size, Image.LANCZOS)), 3.5)
    g = np.clip(g + (g - tl.soft(g, 50)) * .7, 0, 1)
    tone = tl.clean(tl.poster(g, (.13, .3, .56), (p["m"], tl.mix(p["m"], p["s"], .45), p["s"], p["q"])), 9)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).polygon([((x - LEFT) * k, (y - TOP) * k) for x, y in SAFE], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(6)).point(lambda v: 255 if v > 127 else 0)
    b.im.paste(Image.fromarray(tone), (round(left * S), round(top * S)), mask)
    for cx, cy, turn in at["sheets"][::-1]:
        sheet(b, cx, cy, turn, *at["size"])
    return b.image()
