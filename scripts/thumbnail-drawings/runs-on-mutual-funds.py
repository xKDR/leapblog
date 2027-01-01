"""Thumbnail for "Runs on mutual funds" (2018-10-12).

Shows: a real bath from Cooch Behar Palace with its plug out, and money running down the drain. Coins in
groups of 1, 2, 3 and 8 are the redemption requests the Reserve Primary Fund had received by four moments
in September 2008: 5, 10, 16.5 and 40 billion dollars. In the square the groups are rows, in the wide
picture columns.

Yellow: the money that is running out, and what is left in the bath. The article: "redemption requests
aggregating to two-thirds of the value of the assets of the fund were received in a span of less than 48
hours", and its table of 5, 10, 16.5 and 40 billion.

The real picture: a bathtub in Cooch Behar Palace, West Bengal. Photograph by Kingshuk Mondal, 2024,
CC BY 4.0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:A_Bathtub_inside_Cooch_Behar_Palace_01.jpg

Illustrative: one coin is 5 billion dollars, so 16.5 is drawn as three coins. The pipe and the floor are
drawn, and the far foot is made longer to stand on the floor. The palace has nothing to do with the
article, and the fund was American, not Indian.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/10/runs-on-mutual-funds"
PAPER = "beige"
KIND = "real picture"
CREDIT = "A bathtub in Cooch Behar Palace, West Bengal. Photograph by Kingshuk Mondal, 2024, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An old bath draining through a pipe into growing groups of yellow coins."

WORK = tl.CACHE / "runs-on-mutual-funds"
S = tl.U * tl.SS


# the bath, in pixels of a crop 1560 wide: its outline, and the inside that can be seen
BATH = [(38, 135), (48, 108), (75, 82), (120, 62), (180, 47), (250, 39), (330, 35), (420, 36), (900, 47), (1200, 58), (1260, 64), (1305, 80),
        (1400, 130), (1480, 172), (1505, 190), (1519, 212), (1515, 230), (1490, 239), (1438, 242), (1425, 300), (1395, 400), (1372, 445), (1340, 480),
        (1290, 505), (1285, 530), (1255, 550), (1247, 580), (1256, 648), (1250, 661), (1192, 661), (1186, 646), (1192, 580), (1190, 545), (1172, 517),
        (620, 532), (600, 550), (570, 585), (581, 640), (572, 660), (515, 662), (502, 645), (508, 600), (496, 560), (478, 534), (440, 530),
        (385, 508), (340, 480), (300, 440), (265, 390), (200, 285), (165, 222), (148, 206), (90, 185), (50, 160)]
INSIDE = [(108, 138), (118, 112), (170, 84), (250, 73), (400, 71), (900, 80), (1190, 90), (1260, 102), (1360, 148), (1438, 190), (1446, 203), (1420, 211), (1000, 206), (400, 200), (270, 192), (165, 172), (120, 152)]



def coin(b, x, y, r):
    u = r / 2.7
    b.dot(x, y, r, "m"); b.dot(x, y, r - .45 * u, "y"); b.dot(x, y, r - u, "m"); b.dot(x, y, r - 1.35 * u, "y")


# the bath's width, left and top, in cells
LAYOUT = {"square": (55, 4.5, 6), "wide": (38, 1.8, 10.5)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    across, x0, y0 = LAYOUT[shape]
    k, left, top = across * S / 1482, x0 * S, y0 * S
    u = across / 55
    odd = lambda n: max(3, round(n * u) // 2 * 2 + 1)
    at = lambda pts: [((x - 38) * k + left, (y - 35) * k + top) for x, y in pts]
    im = tl.commons("File:A Bathtub inside Cooch Behar Palace 01.jpg", WORK, 1920)
    w = im.width / 3840
    im = im.crop(tuple(round(v * w) for v in (440, 620, 3560, 1980)))
    im = im.resize((round(1560 * k), round(680 * k)), Image.LANCZOS)
    page = Image.new("RGB", b.im.size, "white")
    page.paste(im, (round(left - 38 * k), round(top - 35 * k)))
    dark = tl.mix(p["m"], p["s"], .5)
    out = Image.fromarray(tl.clean(tl.poster(tl.soft(tl.lum(page), 17 * u), (.235, .36), (p["m"], dark, p["s"])), odd(15)))
    d = ImageDraw.Draw(out)
    d.polygon(at([(1180, 590), (1260, 590), (1260, 670), (1180, 670)]), fill=dark)   # the far foot, brought down to the floor
    d.polygon(at([(108, 138), (60, 130), (40, 135), (50, 160), (90, 185), (160, 207), (260, 217), (400, 223), (1000, 228), (1480, 228), (1512, 226),
                  (1516, 212), (1500, 192), (1446, 200), (1000, 200), (270, 185)]), fill=p["s"])          # the front of the rim, one tone
    d.polygon(at(INSIDE), fill=p["m"])
    level = Image.new("L", out.size, 0)
    ImageDraw.Draw(level).polygon(at(INSIDE), fill=255)
    ImageDraw.Draw(level).rectangle([0, 0, out.width, round((160 - 35) * k + top)], fill=0)
    out.paste(Image.new("RGB", out.size, p["y"]), (0, 0), level)
    m = Image.new("L", out.size, 0)
    ImageDraw.Draw(m).polygon(at(BATH), fill=255)
    b.im.paste(out, (0, 0), m)
    b.d = ImageDraw.Draw(b.im)
    floor = y0 + (661 - 35) * k / S
    if shape == "square":
        b.box(4.5, floor, 55, 1.3)
        b.box(30, 24.1, 4, floor + 3 - 24.1); b.box(29.2, floor + 2.6, 5.6, 1.5)
        for r, n in enumerate((1, 2, 3, 8)):
            for i in range(n):
                coin(b, 32 + (i - (n - 1) / 2) * 6.3, floor + 7.8 + r * 6.1, 2.7)
    else:
        b.box(x0, floor, across, 1.1)
        pipe = x0 + (32 - 4.5) * u                                  # the drain, turned towards the money
        head = y0 + (24.1 - 6) * u
        b.box(pipe - 1.25, head, 2.5, 32.4 - head)
        b.box(pipe - 1.25, 29.9, 40.3 - pipe + 1.25, 2.5)
        b.box(39.7, 29.2, 1.3, 3.9)
        for c, n in enumerate((1, 2, 3, 8)):
            for i in range(n):
                coin(b, 44.4 + c * 5.4, 31.4 - i * 3.9, 1.75)
    return b.image()
