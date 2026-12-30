"""When remedies become regulation: The Karnataka High Court's intervention in food licensing and
street vending (9 June 2026).

Shows   The Attara Kacheri in Bengaluru, now the High Court of Karnataka, on a postcard of the early
        1900s. A drawn colonnade carries the court out of its building and over a food cart.
Yellow  The part added to the court: its reach over street vendors.
Finding "it has not 'impleaded' and 'heard' street vendors and pliers of food trucks, before proceeding
        to pass directions concerning them. Yet it ordered the State to write new health-and-safety rules
        for them and to keep 'strict vigil' over them". There is no number in the picture.
Picture Postcard "Cubbon Park, Bangalore" by Raphael Tuck and Sons, early 1900s, from TuckDB.org.
        Public domain, Wikimedia Commons:
        File:Attara Katcheri, Bangalore (Early 1900s), Tucks Post Card.jpg
Checked The card's own caption says only "Cubbon Park, Bangalore". Wikimedia Commons names the building
        as the Attara Kacheri, gives its position in Cubbon Park, and files the card under Raphael Tuck
        and Sons, whose mark is on it. OpenStreetMap has the High Court of Karnataka at the same
        spot, with a board there reading High Court Attara Kacheri.
Illustrative  The colonnade and the one cart, which stands for all vendors.
Soft    The scan is only 744 pixels wide, so the building is a little soft up close.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import ImageFilter
import thumblib

FOLDER = "2026/06/when-remedies-become-regulation"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The Attara Kacheri, Bangalore, now the High Court of Karnataka: postcard by Raphael Tuck and Sons, early 1900s, from TuckDB.org, public domain, via Wikimedia Commons."
ALT = "An old postcard of the colonnaded Karnataka High Court building in Bengaluru, from which a drawn yellow colonnade reaches out over a street food cart."
WORK = thumblib.CACHE / "when-remedies-become-regulation"
CARD = "File:Attara Katcheri, Bangalore (Early 1900s), Tucks Post Card.jpg"

# window   left, top and width of the part of the card shown, in its own pixels
# lawn     where the lawn is smoothed from, as a share of the height, and over how much of it the change is spread
# at       left end and top of the colonnade, in cells; size: its scale (1 in the square)
LAYOUT = {"square": ((262, 44, 400), (.815, 0), (0, 34), 1),
          "wide": ((45, 43, 660), (.895, .05), (15.7, 17), .8)}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    (x0, y0, n), lawn, (ox, oy), u = LAYOUT[shape]
    im = thumblib.commons(CARD, WORK)
    small = im.crop((x0, y0, x0 + n, y0 + round(n * b.rows / b.cols))).filter(ImageFilter.MedianFilter(3))
    g = b.fit(thumblib.lum(small))
    yy = np.mgrid[0:g.shape[0], 0:g.shape[1]][0] / g.shape[0]
    t = np.clip((yy - lawn[0]) / lawn[1], 0, 1) if lawn[1] else yy > lawn[0]
    g = thumblib.soft(g, 5) * (1 - t) + thumblib.soft(g, 40) * t
    b.ground(thumblib.ramp(g, [(.12, p["m"]), (.36, thumblib.mix(p["m"], p["s"], .72)), (.55, p["s"]), (.70, p["q"]),
                               (.80, p["g"]), (1, p["g"])]))

    # The drawn parts, placed from the colonnade's own left end and top.
    box = lambda x, y, w, h, k: b.box(ox + x * u, oy + y * u, w * u, h * u, k)
    dot = lambda x, y, r, k: b.dot(ox + x * u, oy + y * u, r * u, k)
    long, foot, posts = 27, 19, (2, 23)                   # up to the building's corner
    for x, y, w, h in [(0, 0, long, 3)] + [(x, 3, 2, foot - 3) for x in posts]:
        box(x - .5, y - .5, w + 1, h + 1, "g")
    box(0, 0, long, 3, "y")
    for x in posts:
        box(x, 3, 2, foot - 3, "y")
        box(x - 1, 3, 4, 1, "y")
        box(x - 1, foot - 1, 4, 1, "y")
    cx = 14                                               # the cart: awning, two posts, counter, two wheels
    for m, k in ((.5, "g"), (0, "m")):
        box(cx - 6 - m, 6 - m, 12 + 2 * m, 3 + 2 * m, k)
        box(cx - 5 - m, 8, 1 + 2 * m, 5, k)
        box(cx + 4 - m, 8, 1 + 2 * m, 5, k)
        box(cx - 6 - m, 12 - m, 12 + 2 * m, 4 + 2 * m, k)
        for x in (cx - 3.5, cx + 3.5):
            dot(x, 17, 2 + m, k)
    for i in range(3):
        box(cx - 4 + i * 4, 6, 2, 3, "s")
    for x in (cx - 3.5, cx + 3.5):
        dot(x, 17, .7, "g")
    return b.image()
