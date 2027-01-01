"""Delays in liquidated and resolved firms (30 March 2019).

Shows   An old sand glass, its sand nearly run through, with a factory sunk in the sand below. The wide picture has a
        pale copy of the same glass on each side, without a factory or yellow: other cases.
Yellow  The sand that has run through: the time already spent.
Finding "It shows a gloomy picture, where over half of the delays are worse than the outer limit in the law of
        270 days."
Picture Half-hour sand glass, German, first quarter of the 16th century. The Metropolitan Museum of Art, CC0, via
        Wikimedia Commons: File:Half-hour sand glass MET 12102.jpg. Cut out, put in flat tones; the sand and the
        factory are drawn.
Limits  The glass stands for time in general. It draws neither the 270 days nor the share of cases past them, and the
        two pale glasses are not a count.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/03/delays-in-liquidated-and-resolved-firms"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Half-hour sand glass, German, first quarter of the 16th century. The Metropolitan Museum of Art, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old sand glass with a factory sunk in the yellow sand that has run into its lower half."

WORK = tl.CACHE / "delays-in-liquidated-and-resolved-firms"
S = tl.U * tl.SS
GLASS = "File:Half-hour sand glass MET 12102.jpg"
# outlines on the photograph, in units of 1/1000 of its middle four fifths
OUTER = [(65, 140), (75, 110), (200, 55), (380, 24), (600, 24), (800, 62), (905, 115), (917, 145), (900, 185), (858, 215),
         (858, 370), (866, 385), (860, 480), (832, 494), (806, 486), (806, 520), (792, 545), (784, 600), (784, 700), (800, 790),
         (798, 860), (800, 930), (796, 1000), (792, 1060), (784, 1150), (800, 1130), (828, 1150), (828, 1200), (836, 1240),
         (826, 1262), (826, 1450), (885, 1500), (897, 1545), (880, 1590), (800, 1640), (600, 1676), (420, 1680), (240, 1650),
         (110, 1590), (78, 1545), (85, 1505), (130, 1466), (130, 1340), (120, 1318), (136, 1290), (138, 1262), (146, 1150),
         (128, 1010), (120, 960), (136, 915), (120, 890), (126, 855), (122, 800), (138, 700), (144, 560), (130, 490), (122, 440),
         (134, 425), (128, 215), (95, 190)]
HOLES = ([(196, 500), (215, 560), (250, 630), (300, 700), (335, 775), (298, 800), (300, 835), (345, 880), (365, 925), (372, 950),
          (290, 1030), (225, 1120), (196, 1190), (190, 1150), (203, 1000), (203, 850), (206, 780), (190, 690), (190, 560)],
         [(728, 620), (690, 690), (640, 750), (622, 785), (655, 800), (662, 835), (635, 885), (620, 930), (592, 942), (650, 1000),
          (700, 1060), (722, 1110), (722, 1060), (706, 990), (712, 890), (706, 820), (726, 720)])
SAND = [(204, 1255), (225, 1185), (262, 1135), (330, 1098), (440, 1070), (500, 1060), (570, 1078), (650, 1108), (700, 1145), (722, 1180),
        (718, 1290), (704, 1345), (688, 1378), (645, 1432), (600, 1462), (545, 1440), (500, 1400), (478, 1384), (468, 1345),
        (462, 1290), (428, 1264), (395, 1290), (388, 1350), (370, 1394), (330, 1432), (288, 1444), (240, 1410), (208, 1352)]


def factory(b, x, y, k, c="m", win="g"):
    """A works, 16 x 12 units of k cells: chimney, saw-tooth roof, windows; (x, y) is its foot on the left."""
    b.box(x, y - 5 * k, 16 * k, 5 * k, c)
    b.box(x + k, y - 12 * k, 2.4 * k, 8 * k, c)
    for i in range(3):
        a = x + (4 + 4 * i) * k
        for j in range(4):
            b.box(a + j * k, y - (5 + 4 - j) * k, k, (4 - j) * k, c)
    for i in range(4):
        b.box(x + (1.6 + 3.6 * i) * k, y - 3.4 * k, 2 * k, 1.5 * k, win)


def glass(b, tall, cx, top, quiet=False):
    """The glass `tall` cells high, its middle at cx and its top at `top`; returns the map from outline units to cells."""
    p = b.p
    im = tl.commons(GLASS, WORK, 1920)
    w, h = im.size
    im = im.crop((round(w * .1), round(h * .1), round(w * .9), round(h * .9)))
    k = tall * S / 1658                                       # drawing pixels to one unit of the outlines
    im = im.resize((round(1000 * k), round(1000 * k * im.size[1] / im.size[0])), Image.LANCZOS)
    f = tall / 56.5
    cols = ((p["s"], p["s"], p["q"], p["q"], p["g"]) if quiet else
            (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], tl.mix(p["q"], p["g"], .75)))
    art = Image.fromarray(tl.clean(tl.poster(tl.soft(tl.lum(im), 4 * f), (.36, .52, .66, .79), cols), 9 if f > .7 else 5))
    at = lambda pts: [(x * k, y * k) for x, y in pts]
    if not quiet:
        sand = Image.new("L", im.size, 0)
        ImageDraw.Draw(sand).polygon(at(SAND), fill=255)
        sand = sand.filter(ImageFilter.GaussianBlur(22 * f)).point(lambda v: 255 if v > 127 else 0)
        art.paste(p["y"], (0, 0), sand)
    m = Image.new("L", im.size, 0)
    e = ImageDraw.Draw(m)
    e.polygon(at(OUTER), fill=255)
    for hole in HOLES:
        e.polygon(at(hole), fill=0)
    m = m.filter(ImageFilter.GaussianBlur(12 * f)).point(lambda v: 255 if v > 127 else 0)
    x0, y0 = round(cx * S - 491 * k), round(top * S - 22 * k)
    b.im.paste(art, (x0, y0), m)
    return (lambda x: (x * k + x0) / S), (lambda y: (y * k + y0) / S), k / S


def draw(shape):
    b = tl.Board(shape, PAPER)
    cx, top, tall = (32, 3.75, 56.5) if shape == "square" else (32, 2.1, 31.8)
    if shape == "wide":                                       # the other cases: the same glass, pale, on the same line
        low = 24
        for x in (12, 52):
            glass(b, low, x, top + tall - low, quiet=True)
    X, Y, k = glass(b, tall, cx, top)
    factory(b, X(328), Y(1236), 296 * k / 16, win="y")
    return b.image()
