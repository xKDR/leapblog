"""Evaluating India's Customs Authority for Advance Rulings (CAAR) and charting a path for reform (11 March 2025).

Shows   A container ship under a port crane, from a photograph, with thirteen drawn containers on its deck and a
        drawn calendar for the limit of 90 days.
Yellow  Seven containers of the thirteen: the rulings that came after the 90 days. Also the last day on the calendar.
Finding "Only 46.2% of decisions were delivered within this mandated timeframe." Six in thirteen on time is 46.2 per
        cent, so the count is exact.
Picture "Port of Savannah Non-Intrusive Inspections (NII) and Cargo Operations", CBP Photography (United States
        Customs and Border Protection), public domain, Wikimedia Commons:
        https://commons.wikimedia.org/wiki/File:Port_of_Savannah_Non-Intrusive_Inspections_(NII)_and_Cargo_Operations_(53069306863).jpg
Changed It is recoloured in flat tones, its sky is cleared, the names on the ship, the cranes and the trucks are
        painted out, the mooring ropes are redrawn where they crossed a name, and the containers on the deck are ours.
Illustrative  The port is in the United States and stands for customs cargo in general, not for India. The calendar
        has twelve days, not ninety.
The positions below were set on a copy 3840 pixels wide; a smaller copy is enlarged to that.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/03/evaluating-indias-customs-authority-for"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A container ship at the Port of Savannah, United States. Photograph by CBP Photography, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("A container ship under a port crane with thirteen containers on its deck, seven of them yellow, and a "
       "calendar with its last day in yellow.")
WORK = tl.CACHE / "evaluating-indias-customs-authority-for"
NAME = "File:Port of Savannah Non-Intrusive Inspections (NII) and Cargo Operations (53069306863).jpg"
LATE = {1, 3, 4, 6, 8, 10, 11}                      # 7 of the 13 containers
# the window of the photograph, and the calendar: left, top, width, height
WINDOW = {"square": (40, 0, 2596, 2556), "wide": (0, 130, 3840, 2290)}
CALENDAR = {"square": (5, 5.5, 14, 13), "wide": (3, 3.4, 10, 9.3)}


def calendar(b, x, y, w, h):
    b.box(x - .7, y - 2.2, w + 1.4, h + 2.9, "g")
    b.box(x, y, w, h); b.box(x + 1, y + h * .27, w - 2, h * .73 - 1, "g")
    for i in (.22, .68):
        b.box(x + w * i, y - 1.5, w * .1, 3)
    cw, ch = (w - 2) / 4, (h * .73 - 1) / 3
    for i in range(12):
        last = i == 11
        t = min(cw, ch) * (.85 if last else .5)
        b.box(x + 1 + (i % 4 + .5) * cw - t / 2, y + h * .27 + (i // 4 + .5) * ch - t / 2, t, t, "y" if last else "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    im = tl.commons(NAME, WORK, 1920)
    if im.size[0] < 3840:
        im = im.resize((3840, 2556), Image.LANCZOS)
    im = im.crop(WINDOW[shape])
    im = im.resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    out = tl.poster(tl.soft(g, 3 if shape == "square" else 2), (.17, .34, .55, .78),
                    (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["q"], p["g"]))
    out[(a[..., 2] - a[..., 0] > .1) & (g > .25)] = p["g"]
    b.ground(tl.clean(out, 9 if shape == "square" else 7))

    # what is drawn on the photograph is placed in cells of the square, and moves with the photograph in the wide
    k = 1 if shape == "square" else 2556 / 3840
    X = lambda x: x if k == 1 else (40 + x * 2556 / 64) / 60
    Y = lambda y: y if k == 1 else (y * 2556 / 64 - 130) / 60
    put = lambda x, y, w, h, c: b.box(X(x), Y(y), w * k, h * k, c)
    put(0, 11.5, 3, 5, "g"); put(4, 21.6, 1.4, 1.4, "g")                     # two scraps of cloud
    put(28.2, 22.9, 11.4, 1.2, "s")                                          # the crane's and the ship's names
    put(8, 46, 35, 5.6, "m"); put(13, 51.5, 30, 1.6, "m")
    for (x0, y0), (x1, y1) in (((15.2, 48.6), (30.4, 53)), ((29.2, 48.2), (38.6, 53)), ((36.8, 48.6), (41.9, 53))):
        b.line([(X(x0), Y(y0)), (X(x1), Y(y1))], .26 * k, "s")               # its mooring ropes, redrawn
    if shape == "wide":
        more(b)
    n = 0
    for row, count in ((0, 5), (1, 5), (2, 3)):
        for i in range(count):
            x, y, late = 2.9 + i * 8.75, 38.6 - row * 4.6, n in LATE
            put(x - .4, y - .4, 8.8, 4.7, "g")
            put(x, y, 8, 3.9, "y" if late else "m")
            for j in range(4):
                put(x + (8 - 3 * 1.6 - .5) / 2 + j * 1.6, y + .8, .5, 2.3, "m" if late else "s")
            n += 1
    calendar(b, *CALENDAR[shape])
    return b.image()


def more(b):
    """Cloud, and names on a crane and on trucks, that only the wide picture shows."""
    dark = tl.mix(b.p["m"], b.p["s"], .55)
    b.box(0, 6.5, 1, 5, "g"); b.box(0, 10, .6, 1, "g")
    b.box(52.2, 13.05, 4.6, .8, "s")
    b.box(46.2, 34, 2, 1, "m"); b.box(50.9, 33.8, 3.8, 1.3, "m"); b.box(62.4, 33.6, 1.2, 1.7, dark)
