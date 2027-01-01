"""Consumer grievance redress in Indian financial markets (14 May 2022).

Shows   A real old telephone. One complaint is spoken into it, and beside or below it stand 60 small
        bubbles, the complaints that nobody hears.
Yellow  The one complaint that reaches the system.
Finding "for every complaint on banking and payments that makes it to the regulatory system, there are 60
        grievances that do not get reported." For insurance the number is 88. The 60 are drawn one by one:
        10 rows of 6 in the square, 6 rows of 10 in the wide picture.
Illustrative: the telephone stands for making a complaint and is not in the article. The yellow bubble is
drawn larger than the others so that it can be seen.

The real picture: a Western Electric candlestick telephone. Photograph by Nuberger13, 2008, public domain,
Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Candlestick_phone.JPG . It was cut out by hand
from its desk and wall and put into flat tones.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/05/consumer-grievance-redress-in-indian"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Western Electric candlestick telephone. Photograph by Nuberger13, 2008, public domain, via Wikimedia Commons, changed."
ALT = "An old candlestick telephone with one large yellow speech bubble, and sixty small grey ones below the bubble."

WORK = tl.CACHE / "consumer-grievance-redress-in-indian"
S = tl.U * tl.SS

# phone   left, top, height
# bubble  left, top, width, height; lines: their widths; first line's distance from the top
# small   left, top, columns, rows, distance across and down
LAYOUT = {"square": dict(phone=(7, 6, 52), bubble=(34.5, 6, 22, 14), lines=(16, 10), first=4, small=(34.5, 24.6, 6, 10, 3.88, 3.45)),
          "wide": dict(phone=(4.5, 2, 32), bubble=(23.5, 2.4, 36.5, 10.4), lines=(30, 19), first=2.3, small=(23.5, 15.2, 10, 6, 3.766, 3.3))}


def telephone(p):
    """The telephone in flat tones, and the mask that cuts it out. Points are on the copy 960 pixels wide."""
    im = tl.commons("File:Candlestick phone.JPG", WORK, 960)
    if im.width != 960:
        im = im.resize((960, 1771), Image.LANCZOS)
    m = Image.new("L", (im.size[0] * 2, im.size[1] * 2), 0)
    d = ImageDraw.Draw(m)
    oval = lambda x0, y0, x1, y1, v=255: d.ellipse([x0 * 2, y0 * 2, x1 * 2, y1 * 2], fill=v)
    poly = lambda *q: d.polygon([(x * 2, y * 2) for x, y in q], fill=255)
    oval(437, 13, 928, 497)
    poly((645, 490), (725, 490), (745, 548), (777, 590), (775, 612), (585, 612), (585, 590), (625, 550))
    poly((600, 605), (757, 605), (748, 850), (722, 1300), (583, 1300), (592, 850))
    poly((322, 628), (345, 613), (378, 604), (435, 604), (475, 612), (497, 637), (497, 668), (602, 674), (602, 720), (497, 718), (480, 735),
         (478, 850), (484, 950), (500, 1030), (520, 1068), (555, 1095), (564, 1140), (562, 1180), (545, 1215), (500, 1240), (440, 1256),
         (390, 1256), (320, 1235), (275, 1205), (255, 1170), (252, 1130), (262, 1110), (295, 1080), (318, 1020), (326, 950), (330, 850),
         (328, 735), (300, 740), (300, 650))
    oval(231, 647, 325, 753)
    oval(258, 671, 317, 731, 0)
    foot = [(298, 1480), (318, 1390), (375, 1318), (470, 1268), (590, 1250), (730, 1265), (800, 1300), (868, 1355), (915, 1420), (936, 1490),
            (925, 1560), (880, 1620), (800, 1665), (690, 1690), (570, 1690), (450, 1660), (360, 1605), (312, 1545), (298, 1480)]
    d.polygon([(x * 2, y * 2) for x, y in tl.drawing_tools().smooth(foot)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(7)).point(lambda q: 255 if q > 127 else 0).filter(ImageFilter.GaussianBlur(1))
    g = tl.soft(tl.lum(im.resize(m.size, Image.LANCZOS)), 7)
    art = tl.clean(tl.poster(g, (.23, .38, .62), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["g"])), 17)
    box = m.getbbox()
    return Image.fromarray(art).crop(box), m.crop(box)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    art, m = telephone(b.p)
    x, y, h = at["phone"]
    size = (round(h * art.size[0] / art.size[1] * S), round(h * S))
    b.im.paste(art.resize(size, Image.LANCZOS), (round(x * S), round(y * S)), m.resize(size, Image.LANCZOS))
    x, y, w, h = at["bubble"]                                     # the complaint that is heard
    b.box(x + 1, y, w - 2, h, "y"); b.box(x, y + 1, w, h - 2, "y")
    for i in range(4):                                             # its tail points to the mouthpiece
        b.box(x - 1 - i, y + 4 + i, 1.02, 5 - i, "y")
    for i, n in enumerate(at["lines"]):
        b.box(x + 3, y + at["first"] + i * 4, n, 2)
    x0, y0, cols, rows, dx, dy = at["small"]                       # the sixty that are not
    for j in range(rows):
        for i in range(cols):
            x, y = x0 + i * dx, y0 + j * dy
            b.box(x, y, 2.6, 1.7, "s"); b.box(x + .5, y + 1.7, .7, .6, "s")
    return b.image()
