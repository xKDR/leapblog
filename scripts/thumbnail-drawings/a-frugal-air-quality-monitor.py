"""A frugal air quality monitor (5 March 2018).

Shows   The branching airways of an engraving of 1686 inside a drawn pair of lungs, with dust in them, and a phone that shows
        the same dust.
Yellow  The dust in the lungs, and the screen that reads it.
Finding A cheap particle sensor plugged into a phone measures the air right where a person is. "I chose a sensor, the SDS021,
        which costs roughly $20. I wrote the software which runs on an Android phone and takes in data from this sensor and
        displays it."
Picture The lungs and trachea, engraving, 1686, Wellcome Collection (V0007781EL). CC BY 4.0, Wikimedia Commons:
        File:The lungs and trachea (windpipe). Engraving, 1686. Wellcome V0007781EL.jpg
        The Commons page names no artist. Its keywords are Steven Blankaart, Thomas Willis and Frederik Ruysch, without saying
        what part each had.
Changed in the picture  Only the upper figure of the plate is used, cut to one flat colour, with its letters and specks taken
        out. The lungs round it, the dust and the phone are ours.
Illustrative  The number of grains (34 in the lungs, 8 on the screen) and where they lie. The sensor itself is not drawn.
"""
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOLDER = "2018/03/a-frugal-air-quality-monitor"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("The lungs and trachea. Engraving, artist not named, 1686, Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "The branching airways of a pair of lungs, dotted with yellow dust, and a phone whose yellow screen shows the same dust."
WORK = thumblib.CACHE / "a-frugal-air-quality-monitor"
S = thumblib.U * thumblib.SS


def lungs(b):
    """The engraved airways inside the drawn lungs, with the dust, on a square board."""
    im = thumblib.commons("File:The lungs and trachea (windpipe). Engraving, 1686. Wellcome V0007781EL.jpg", WORK, 960)
    w, h = 2700, round(780 * 2700 / 850)
    k = w / 1530                                             # the outline below was set on a copy 1530 wide
    im = im.crop((20, 50, 870, 830)).resize((w, h), Image.LANCZOS)
    g = thumblib.soft(thumblib.lum(im), 5.5)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    figure = ((650, 45), (752, 45), (760, 320), (830, 320), (1020, 240), (1270, 330), (1400, 600), (1480, 1180), (1380, 1235), (1290, 1180), (1150, 1320),
              (1060, 1260), (880, 1290), (820, 1060), (870, 980), (790, 890), (700, 890), (548, 1010), (540, 1230), (300, 1380), (65, 1100), (64, 690),
              (66, 380), (360, 160), (600, 160), (648, 330))
    d.polygon([(x * k, y * k) for x, y in figure], fill=255)
    for box in ((500, 325, 555, 378), (190, 448, 240, 495), (1005, 520, 1055, 562), (748, 130, 900, 300)):      # the plate's letters
        d.rectangle([v * k for v in box], fill=0)
    ink = (g < .47) & (np.asarray(m) > 127)
    X, Y = round(1600 - 712 * k), 290
    lobe = [(27.6, 20), (25.5, 15.5), (21, 14.2), (16, 17), (10.5, 25), (6.5, 36), (4.8, 47), (5.6, 55), (9, 58.6), (14.5, 57.5), (20, 53.2), (25, 50), (28, 46), (28.6, 36)]
    pts = thumblib.drawing_tools().smooth(lobe + lobe[:1])
    b.poly([tuple(p) for p in pts], "q")
    b.poly([(64 - x, y) for x, y in pts], "q")
    arr = np.asarray(b.im).copy()
    plain = arr.copy()
    arr[Y:Y + h, X:X + w][ink[:3200 - Y]] = b.p["m"]
    for x, y, c, e in ((55.4, 30.4, 1.2, 1.3), (24.3, 48.6, 1.8, 1.6), (50.3, 19.8, .8, .9), (9.3, 30, .8, .8), (50.4, 41.4, 1, .9), (56.2, 44.6, .9, .9), (51.8, 35.6, .8, .7)):
        t = np.s_[round(y * S):round((y + e) * S), round(x * S):round((x + c) * S)]
        arr[t] = plain[t]                                    # specks of the old plate
    b.ground(arr)
    room = Image.new("L", (640, 640), 0)
    for side in (1, -1):
        ImageDraw.Draw(room).polygon([((x if side > 0 else 64 - x) * 10, y * 10) for x, y in pts], fill=255)
    room = np.asarray(room.filter(ImageFilter.MinFilter(19))) > 127
    rng, put = np.random.default_rng(12), []
    for _ in range(20000):                                   # dust: evenly spread, each grain wholly inside a lung
        x, y = rng.uniform(4, 59, 2)
        if len(put) < 34 and y > 20 and room[round((y + .7) * 10), round((x + .7) * 10)] and all(math.dist((x, y), p) > 5 for p in put):
            put.append((x, y))
    for x, y in put:
        b.box(x - .25, y - .25, 1.9, 1.9, "q")
        b.box(x, y, 1.4, 1.4, "y")


def phone(b, x, y, k=1.0):
    """The phone that reads the air, 8 x 12 cells times k, with eight of the same grains on its screen."""
    at = lambda u, v, w, h, c: b.box(x + u * k, y + v * k, w * k, h * k, c)
    at(0, 0, 8, 12, "m"); at(1, 1.5, 6, 9, "y")
    for u, v in ((1.9, 2.5), (4.9, 2.9), (3.1, 4.6), (5.2, 5.6), (1.9, 6.7), (4, 7.6), (5.4, 8.9), (2.3, 8.9)):
        at(u, v, 1.1, 1.1, "m")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        lungs(b)
        phone(b, 28, 49)
        return b.image()
    c = thumblib.Board("square", PAPER)                      # the lungs on the left, the phone beside them
    lungs(c)
    k = .645
    part = c.im.crop((round(4 * S), 7 * S, 60 * S, round(59.4 * S)))
    part = part.resize((round(part.width * k), round(part.height * k)), Image.LANCZOS)
    b.im.paste(part, (round(3.6 * S), round(18 * S - part.height / 2)))
    phone(b, 46, 8.4, 1.6)
    return b.image()
