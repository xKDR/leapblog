"""What happens when arbitration deadlines are missed.

Shows: a timeline above the great sundial at Delhi, from a print of 1815. Six black
steps run up to the deadline, a post with a clock on it, and the time runs on past it.
Yellow: the time after the deadline, five steps and an arrow head.
Finding: "Out of 202 cases, the court granted extensions in 198 (98%)" (index.qmd, "What
the data shows"). The picture shows time running on past the deadline, not the 98 per cent.
Real picture: "The Observatory at Delhi", published by Thomas and William Daniell, London,
1815 (the title, publishers and year are printed under the picture itself). Wellcome
Collection V0024773, CC BY 4.0, https://commons.wikimedia.org/wiki/File:Jantar_Mantar,_the_open_air_observatory_at_Delhi_Wellcome_V0024773.jpg
Its sky is left out along a line traced by hand, and its tones are cut to four.
Illustrative: the number of steps, and the hour on the clock. The sundial stands for time
and for Delhi, where the court sits; the article does not mention it.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/04/what-happens-when-arbitration-deadlines"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The Observatory at Delhi (Jantar Mantar), print published by Thomas and William Daniell, 1815. "
          "Wellcome Collection, CC BY 4.0, via Wikimedia Commons, changed.")
ALT = ("A timeline above an old print of the great sundial at Delhi: black steps run up to a post with a clock on it, "
       "and yellow steps run on past it.")

FILE = "File:Jantar Mantar, the open air observatory at Delhi Wellcome V0024773.jpg"
K = 2935 / 2268                                   # positions below were read off a 2268-wide view of the print
LEFT, RIGHT = 240, 1990                           # the print inside its ruled border
SKYLINE = [(240, 694), (345, 690), (400, 640), (398, 566), (470, 552), (540, 514), (560, 572), (586, 580), (600, 655),
           (640, 690), (690, 652), (752, 643), (818, 660), (818, 692), (1126, 686), (1128, 404), (1150, 384), (1168, 386),
           (1168, 352), (1196, 352), (1200, 390), (1215, 392), (1500, 668), (1600, 688), (1600, 658), (1664, 658),
           (1664, 684), (1738, 690), (1740, 618), (1800, 614), (1830, 580), (1915, 578), (1915, 640), (1935, 602),
           (1965, 602), (1968, 676), (1990, 680)]

# For each shape: the rows of the print that are used; the timeline's top and height; the arrow
# head's half-height at its base; the post's foot; the clock's centre row, radius and rim
PARTS = {
    "square": ((330, 1190), 22, 5, 5, 30, 11, 8, 2),
    "wide": ((330, 900), 10.4, 3.2, 3.6, 14.8, 5.4, 4.6, 1.2),
}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    (y0, y1), top, tall, head, foot, cy, r, rim = PARTS[shape]
    im = thumblib.commons(FILE, thumblib.CACHE / "what-happens-when-arbitration-deadlines", 2935)
    W, full = b.w * thumblib.SS, b.h * thumblib.SS
    H = round(W * (y1 - y0) / (RIGHT - LEFT))
    crop = im.crop([round(v * K) for v in (LEFT, y0, RIGHT, y1)]).resize((W, H), Image.LANCZOS)
    g = thumblib.soft(thumblib.lum(crop), 12)
    # the print stays in the quieter tones, so that the timeline is the only black
    flat = thumblib.poster(g, (.19, .36, .54), [thumblib.mix(p["s"], p["m"], .45), p["s"],
                                                thumblib.mix(p["s"], p["q"], .55), p["q"]])
    k = W / (RIGHT - LEFT)
    sky = Image.new("L", (W, H), 255)
    ImageDraw.Draw(sky).polygon([((x - LEFT) * k, (y - y0) * k) for x, y in SKYLINE + [(RIGHT, 1400), (LEFT, 1400)]], fill=0)
    flat[np.asarray(sky) > 127] = p["g"]
    flat = thumblib.clean(flat, 25)
    base = np.zeros((full, W, 3), np.uint8)
    base[:] = p["g"]
    base[full - H:] = flat
    b.ground(base)
    # the timeline: equal steps, six to the deadline and five past it
    post = 31
    for i in range(6):
        b.box(4 + i * 4.5, top, 3.5, tall, "m")
    for i in range(5):
        b.box(post + 3 + i * 4.5, top, 3.5, tall, "y")
    mid = top + tall / 2
    for i in range(5):                            # the arrow head, in steps
        h = head * (1 - i / 5)
        b.box(post + 25.5 + i, mid - h, 1, 2 * h, "y")
    # the deadline
    b.box(post, cy + r - rim / 2, 2, foot - cy - r + rim / 2, "m")
    cx, z = post + 1, r / 8
    b.dot(cx, cy, r, "m")
    b.dot(cx, cy, r - rim, "g")
    b.box(cx - .6 * z, cy - 4.6 * z, 1.2 * z, 5.2 * z, "m")
    b.box(cx - .6 * z, cy - .6 * z, 4 * z, 1.2 * z, "m")
    return b.image()
