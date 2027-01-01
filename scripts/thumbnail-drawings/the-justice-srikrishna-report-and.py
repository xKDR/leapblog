"""Thumbnail for "The Justice Srikrishna report and digital monopolies" (2018-10-15).

Shows: a real suitcase from about 1914, open to be packed with your data. Three records are in it and six
places are empty. In the square the empty places are in the lid; in the wide picture they wait beside it.

Yellow: the records you can take with you. The article: "The draft Bill gives us extensive rights to say
'Do not share my data'. It does not give us nearly as many rights to say 'Do share my data'."

The real picture: leather suitcase, Auckland Museum (2001.25.958), photographer not named, CC BY 4.0,
Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Suitcase_(AM_2001.25.958-7).jpg

Illustrative: three in nine is only a picture of some but not all; the article gives no count. The front,
the catches and the handle are redrawn, because a museum label hid part of the handle. The date of about
1914 is the museum's, as recorded when the option was made.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/10/the-justice-srikrishna-report-and"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Leather suitcase, about 1914, Auckland Museum (2001.25.958), photographer not named, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An open suitcase with three yellow data records packed and six empty places marked in dots."

WORK = tl.CACHE / "the-justice-srikrishna-report-and"
S = tl.U * tl.SS


def record(b, x, y, s, k="y", ink="m"):
    """A record of data: a square with two lines of writing."""
    b.box(x, y, s, s, k)
    for i, w in ((.24, .56), (.58, .38)):
        b.box(x + s * .22, y + s * i, s * w, s * .16, ink)


def dotted(b, x, y, w, h, k="m", t=.5, n=None):
    """A dotted outline of small squares."""
    nx, ny = round(w / 1.2), round(h / 1.2)
    for i in range(nx + 1):
        for yy in (y, y + h):
            b.box(x + w * i / nx - t / 2, yy - t / 2, t, t, k)
    for j in range(1, ny):
        for xx in (x, x + w):
            b.box(xx - t / 2, y + h * j / ny - t / 2, t, t, k)


# the suitcase without its loose label, string and catches, in pixels of the finished picture
EDGE = [(327, 190), (560, 178), (800, 173), (1040, 178), (1192, 190), (1220, 240), (1232, 480), (1224, 742), (1200, 756), (1216, 815), (1254, 980),
        (1279, 1188), (1254, 1360), (315, 1366),
        (292, 1190), (322, 960), (360, 800), (355, 756), (338, 748), (318, 480)]
LID = [(388, 262), (800, 250), (1160, 262), (1168, 480), (1160, 735), (404, 735), (384, 480)]
TRAY = [(378, 927), (1186, 927), (1208, 1170), (362, 1170)]


SIDE, GAP = 7.6, 2.1                                                   # a record and the space between two
BOX = (2 * 286, 2 * 166, 2 * 1286, 2 * 1418)                           # the suitcase on its page


def case(b, lid):
    """The suitcase and its mask on a page 3200 square, three records in it, and the six places in its lid if `lid`."""
    p = b.p
    dark = tl.mix(p["m"], p["s"], .45)
    im = tl.commons("File:Suitcase (AM 2001.25.958-7).jpg", WORK, 1280).crop((90, 110, 1230, 1600))
    k = 57.5 * S / im.height
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    page = Image.new("RGB", (3200, 3200), "white")
    page.paste(im, (round((3200 - im.width) / 2), round(3.2 * S)))
    out = Image.fromarray(tl.clean(tl.poster(tl.soft(tl.lum(page), 9), (.17, .29), (p["m"], dark, p["s"])), 13))
    d = ImageDraw.Draw(out)
    two = lambda pts: [(2 * x, 2 * y) for x, y in pts]
    d.polygon(two(LID), fill=p["s"]); d.polygon(two(TRAY), fill=dark)
    d.polygon(two([(306, 1204), (1266, 1204), (1246, 1366), (324, 1366)]), fill=p["s"])   # the stained front, made flat
    for x in (374, 1138):                                           # its two catches
        d.rectangle([2 * x, 2 * 1240, 2 * (x + 60) - 1, 2 * 1310 - 1], fill=p["m"])
        d.rectangle([2 * x + 40, 2 * 1264, 2 * x + 79, 2 * 1310 - 1], fill=p["s"])
    m = Image.new("L", (3200, 3200), 0)
    ImageDraw.Draw(m).polygon(two(EDGE), fill=255)
    for dd, col in ((d, p["m"]), (ImageDraw.Draw(m), 255)):         # its handle, drawn where the label hid it
        dd.arc([2 * 622, 2 * 1160, 2 * 950, 2 * 1418], 10, 170, fill=col, width=2 * 30)
        for x in (612, 924):
            dd.rectangle([2 * x, 2 * 1262, 2 * (x + 36) - 1, 2 * 1336 - 1], fill=col)
    keep = b.im, b.d
    b.im, b.d = out, d                                              # the records, drawn on the picture before it is scaled
    x0 = 31.1 - (3 * SIDE + 2 * GAP) / 2
    for c in range(3):
        x = x0 + c * (SIDE + GAP)
        if lid:
            for r in range(2):
                dotted(b, x + .3, 11.4 + r * (SIDE + GAP), SIDE - .6, SIDE - .6, "m", .6)
        record(b, x, 38.2, SIDE)
    b.im, b.d = keep
    return out, m


def draw(shape):
    b = tl.Board(shape, PAPER)
    wide = shape == "wide"
    out, m = case(b, not wide)
    k = .66 if wide else 1.1                                        # enlarge or reduce, and place
    size = (round((BOX[2] - BOX[0]) * k), round((BOX[3] - BOX[1]) * k))
    at = (round(3.5 * S), (b.im.height - size[1]) // 2) if wide else ((3200 - size[0]) // 2, (3200 - size[1]) // 2)
    b.im.paste(out.crop(BOX).resize(size, Image.LANCZOS), at, m.crop(BOX).resize(size, Image.LANCZOS))
    if wide:                                                        # the six places that stay empty, beside it
        s, gap = 7.6, 2.4
        x0 = 33.5
        for c in range(3):
            for r in range(2):
                dotted(b, x0 + c * (s + gap), 18 - s - gap / 2 + r * (s + gap), s, s, "m", .6)
    return b.image()
