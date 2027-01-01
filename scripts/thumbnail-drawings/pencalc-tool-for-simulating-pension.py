"""Thumbnail for "PenCalc: A tool for simulating pension outcomes" (2018-01-25).

Shows: a real old adding machine whose lit keys make a bell shape, the kind of answer a simulation
gives. The wide picture also draws the same 44 lit keys large, beside the machine.

Yellow: the keys that form the spread of results, many in the middle and few at the ends. The
article: "the outcomes can vary considerably, and retirees must factor in this uncertainty".

The real picture: a Burroughs adding machine in the Ridai Museum of Modern Science, Tokyo.
Photograph by Daderot, 2015, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Burroughs_adding_machine_-_Ridai_Museum_of_Modern_Science,_Tokyo_-_DSC07543.JPG

Illustrative: the columns (2, 4, 7, 9, 9, 7, 4, 2) follow a normal curve in steps, half a standard
deviation to a column. They are not the article's own results: it says that returns are drawn from a
normal distribution and gives only averages, standard deviations and percentiles of the pension. The
machine stands for calculation; penCalc is software. The keys are redrawn where they are on the
machine, in our colours.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/01/pencalc-tool-for-simulating-pension"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Burroughs adding machine, Ridai Museum of Modern Science, Tokyo. Photograph by Daderot, 2015, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old adding machine whose yellow keys form a bell shape, high in the middle and low at both ends."

WORK = tl.CACHE / "pencalc-tool-for-simulating-pension"

# the machine alone, traced on the copy 1280 pixels wide: the paper roll with its frame, the body, the crank
ROLL = [(378, 58), (666, 58), (668, 150), (700, 152), (700, 172), (670, 174), (684, 214), (714, 250), (716, 291), (838, 293), (842, 276),
        (866, 260), (904, 262), (908, 318), (906, 345), (900, 420), (250, 420), (248, 330), (300, 300), (298, 262), (310, 260), (312, 298),
        (336, 296), (332, 206), (342, 200), (344, 150), (378, 150)]
BODY = [(250, 330), (290, 300), (380, 300), (412, 318), (480, 306), (690, 312), (745, 318), (800, 312), (880, 316), (908, 340), (904, 440),
        (938, 520), (962, 700), (990, 900), (1004, 1070), (1000, 1200), (994, 1270), (980, 1288), (170, 1284), (158, 1262), (160, 1100),
        (200, 760), (220, 500), (238, 420)]
CRANK = [(1000, 392), (1008, 374), (1030, 368), (1090, 350), (1160, 346), (1210, 356), (1222, 384), (1206, 408), (1150, 424), (1090, 424),
         (1030, 422), (1012, 416), (1004, 470), (996, 600), (984, 760), (976, 800), (962, 700), (976, 600), (986, 480)]
# the eight columns of keys: top key and bottom key
KEYS = ((331, 562, 313, 996), (393, 562, 384, 996), (456, 561, 456, 996), (517, 560, 523, 994), (579, 559, 596, 981), (640, 558, 663, 983),
        (702, 557, 735, 977), (763, 557, 802, 977))
BELL = (2, 4, 7, 9, 9, 7, 4, 2)


def machine(p, k):
    """The adding machine in flat tones at k drawing pixels to a pixel of the photograph, and the mask that cuts it out."""
    im = tl.commons("File:Burroughs adding machine - Ridai Museum of Modern Science, Tokyo - DSC07543.JPG", WORK, 1280)
    if im.width != 1280:
        im = im.resize((1280, 1733), Image.LANCZOS)
    big = lambda pts: [(x * k, y * k) for x, y in pts]
    size = (round(1280 * k), round(1320 * k))
    im = im.crop((0, 0, 1280, 1320)).resize(size, Image.LANCZOS)
    g = tl.soft(tl.lum(im), 4.5 * k)
    dark = tl.mix(p["m"], p["s"], .5)
    art = Image.fromarray(tl.clean(tl.poster(g, (.285, .5, .72), (p["m"], dark, p["s"], p["g"])), 13 if k > 2 else 7))
    d = ImageDraw.Draw(art)
    # the plate under the keys, flat; then the keys, redrawn where they are
    plate = [(258, 524), (920, 524), (962, 1040), (218, 1040)]
    d.polygon(big(plate), fill=p["s"])
    d.line(big(plate + plate[:2]), fill=p["m"], width=round(20 * k), joint="curve")
    for c, (x0, y0, x1, y1) in enumerate(KEYS):
        for r in range(9):
            t = (r - .03 * r * (r - 8) / 8) / 8
            x, y, e = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 20 + 4 * t
            d.ellipse(big([(x - e, y - e * .84 + 10), (x + e, y + e * .84 + 10)]), fill=p["m"])
            d.ellipse(big([(x - e, y - e * .84), (x + e, y + e * .84)]), fill=p["y"] if 9 - r <= BELL[c] else dark)
    for x, y in ((880, 553), (884, 603), (896, 700), (901, 754), (906, 808)):
        d.ellipse(big([(x - 21, y - 8), (x + 21, y + 27)]), fill=p["m"])
        d.ellipse(big([(x - 21, y - 17), (x + 21, y + 17)]), fill=p["g"])
    m = Image.new("L", size, 0)
    for part in (ROLL, BODY, CRANK):
        ImageDraw.Draw(m).polygon(big(part), fill=255)
    return art, m.filter(ImageFilter.GaussianBlur(3 * k)).point(lambda v: 255 * (v > 127))


def draw(shape):
    b = tl.Board(shape, PAPER)
    s = tl.U * tl.SS
    art, m = machine(b.p, 2.16 if shape == "square" else 1.27)
    box = m.getbbox()
    w, h = box[2] - box[0], box[3] - box[1]
    left = (b.im.width - w) // 2 if shape == "square" else round(3.4 * s)
    b.im.paste(art.crop(box), (left, (b.im.height - h) // 2), m.crop(box))
    if shape == "wide":                                                  # the lit keys again, large
        step, rx, ry, drop = 3.3, 1.3, 1.1, .6
        x0, base = 60.6 - rx - 7 * step, (b.im.height + h) / 2 / s - ry - drop
        for c, n in enumerate(BELL):
            for r in range(n):
                x, y = x0 + c * step, base - r * step
                for dy, col in ((drop, "m"), (0, "y")):
                    b.d.ellipse([(x - rx) * s, (y - ry + dy) * s, (x + rx) * s, (y + ry + dy) * s], fill=b.col(col))
    return b.image()
