"""Do court vacations matter: Evidence from the Bombay High Court (2024-09-23)

Shows: the Bombay High Court and the clock tower beside it, on an old postcard, above a row of 27
bars, one for each courtroom that works on an ordinary day.
Yellow: the four courtrooms that work during a vacation. The article says "not more than four", so
four is the most.
Finding: the court slows down sharply in its vacations, though cases filed then take only marginally
longer. "On a non-vacation day, 27 courtrooms are functional. On the other hand, on vacation days,
not more than four courtrooms are functional." The picture shows the slowing down, not how little it
delays a case.

Picture from: "The High Court and Clock Tower, Bombay", an old postcard, photographer unknown,
undated. Public domain, via Wikimedia Commons:
https://commons.wikimedia.org/wiki/File:The_High_Court_and_Clock_Tower,_Bombay_(unknown_date).jpg

Changed: recoloured; the lawn in front, the printed caption and the dark edge of the card are left
out. The square shows the right-hand part of the postcard, the wide picture its whole width.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/09/do-court-vacations-matter-evidence-from"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The High Court and Clock Tower, Bombay, old postcard, photographer unknown, undated, public domain, via Wikimedia Commons."
ALT = ("The Bombay High Court and its neighbouring clock tower on an old postcard, above a row of twenty-seven bars, "
       "four yellow and the rest black.")
WORK = thumblib.CACHE / "do-court-vacations-matter-evidence-from"
PHOTO = "File:The High Court and Clock Tower, Bombay (unknown date).jpg"


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, cell = b.p, thumblib.U * thumblib.SS
    if shape == "square":
        left, right, foot, top, blur = 262, 762, 361, 1.5, 3        # the part of the postcard, in its pixels
        n, w, gap, bars, tall = 27, 1.4, 0.8, 52.2, 6.6
    else:
        left, right, foot, top, blur = 4, 796, 341, 0.9, 2
        n, w, gap, bars, tall = 27, 1.4, 0.8, 30.7, 3.7
    k = 64 / (right - left)                                          # cells per pixel of the postcard
    im = thumblib.commons(PHOTO, WORK).crop((left, 0, right, 368))
    g = thumblib.lum(im.resize((64 * cell, round(368 * k * cell)), Image.LANCZOS))
    g = thumblib.soft(g, blur)
    rows, cols = np.arange(g.shape[0]) / cell / k, np.arange(g.shape[1]) / cell / k + left
    edge = rows[:, None] < 14                                        # the card's edge at the top is wiped
    if shape == "wide":
        edge = (rows[:, None] < 14) & ((cols[None] < 640) | (cols[None] > 690))
    g = np.where(edge, 1, g)
    pic = thumblib.ramp(g, [(0.12, p["m"]), (0.45, thumblib.mix(p["m"], p["s"], 0.5)), (0.68, p["s"]), (0.86, p["g"])])
    full = np.zeros((b.rows * cell, 64 * cell, 3), np.uint8)
    full[:] = p["g"]
    y0 = round(top * cell)
    part = pic[:full.shape[0] - y0]
    full[y0:y0 + part.shape[0]] = part
    b.ground(full)
    base = top + foot * k
    b.box(0, base, 64, b.rows - base, "g")
    b.box(0, base, 64, 0.8, "m")
    x0 = (64 - (n * w + (n - 1) * gap)) / 2
    for i in range(n):
        b.box(x0 + i * (w + gap), bars, w, tall, "y" if i < 4 else "m")
    return b.image()
