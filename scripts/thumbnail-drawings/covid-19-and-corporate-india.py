"""Covid-19 and corporate India (1 July 2020).

Shows   An old office telephone, from a photograph. What is said on the call is the virus. Beside it the share price
        falls, step by step.
Yellow  The mention of the virus, and the big fall that followed.
Finding Firms that "mentioned Covid-19 in their call reports early on in 2020" did worse when the lockdown was
        announced: "On average, returns of the \"treated\" firms are roughly 3.5 percentage points lower."
Picture An old rotary telephone. Photograph by Amitbalani, CC0, Wikimedia Commons, File:Antique Rotary Phone.jpg
Illustrative  The price chart is a sign, not data, and its last fall is not to scale. The telephone is far older than
        2020. The firms that said nothing are not shown.
"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/07/covid-19-and-corporate-india"
PAPER = "beige"
KIND = "real picture"
CREDIT = "An old rotary telephone. Photograph by Amitbalani, 2024, CC0, via Wikimedia Commons, changed."
ALT = "An old telephone under a yellow speech bubble holding a virus, beside a falling share price whose last drop is yellow."
WORK = tl.CACHE / "covid-19-and-corporate-india"
S = tl.U * tl.SS
PHONE = "File:Antique Rotary Phone.jpg"
# the telephone, part by part, on a copy 633 wide
PARTS = [
    [(0, 168), (6, 140), (24, 122), (56, 110), (110, 106), (196, 92), (300, 88), (420, 92), (500, 100), (560, 106), (600, 120), (618, 142), (622, 168),
     (614, 204), (614, 232), (600, 262), (566, 282), (530, 286), (498, 274), (470, 246), (466, 214), (474, 186), (450, 172), (450, 250), (478, 360), (516, 594),
     (512, 612), (96, 608), (98, 580), (130, 440), (160, 340), (167, 284), (130, 300), (76, 298), (40, 284), (14, 254), (8, 222), (16, 212)],
    [(150, 60), (156, 54), (176, 55), (188, 66), (200, 96), (160, 104)], [(426, 94), (438, 66), (450, 56), (470, 57), (476, 64), (470, 104), (430, 104)],
]
# telephone: left, top, width in cells. Bubble: left, top, size. Candles: left of the first, top, size
LAYOUT = {"square": ((5, 25.5, 37), (7, 5.5, 1), (33.5, 5.5, 1)),
          "wide": ((21.2, 10.4, 24), (3, 6, .8), (46.8, 3, .565))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    (px, py, wide), (bx, by, bk), (cx0, cy0, ck) = LAYOUT[shape]
    f = wide / 37
    im = tl.commons(PHONE, WORK, 1280).resize((1266, 1400), Image.LANCZOS)
    m = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(m)
    for q in PARTS:
        d.polygon([(x * 2, y * 2) for x, y in q], fill=255)
    k = wide * S / 1248
    box = (0, 106, 1248, 1226)
    size = (round(1248 * k), round(1120 * k))
    im, m = im.crop(box).resize(size, Image.LANCZOS), m.crop(box).resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(7 * f))
    m = m.point(lambda v: 255 if v > 127 else 0)
    g = tl.soft(tl.lum(im), 4 * f)
    out = tl.clean(tl.poster(g, (.27, .42, .56, .8), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"], p["g"])), 9 if f > .8 else 7)
    b.im.paste(Image.fromarray(out), (round(px * S), round(py * S)), m)

    # the speech bubble, 22 by 15, with a pixel tail
    B = lambda u, v, w, h, c: b.box(bx + u * bk, by + v * bk, w * bk, h * bk, c)
    B(1, 0, 20, 15, "y"); B(0, 1, 22, 13, "y")
    for i, t in enumerate((3, 2, 1)):
        B(11 - t / 2, 15 + i, t, 1, "y")
    # the virus: a ball with eight knobbed spikes
    vx, vy, r = bx + 11 * bk, by + 7.5 * bk, 3.3 * bk
    for i in range(8):
        a = math.pi * i / 4
        x, y = vx + r * 1.62 * math.cos(a), vy + r * 1.62 * math.sin(a)
        b.line([(vx, vy), (x, y)], r * .24, "m")
        b.dot(x, y, r * .27, "m")
    b.dot(vx, vy, r, "m")
    for u, v, q in ((-.35, -.3, .2), (.35, -.1, .2), (-.1, .42, .2)):
        b.dot(vx + u * r, vy + v * r, q * r, "y")

    # the share price, placed from the square's cells
    C = lambda u, v, w, h, c: b.box(cx0 + (u - 33.5) * ck, cy0 + (v - 5.5) * ck, w * ck, h * ck, c)
    for x, hi, lo, a, z, col in ((33.5, 5.5, 18, 8, 15, "m"), (40.7, 9.5, 23, 12.5, 20, "m"), (47.9, 14, 35, 18, 31, "m"),
                                 (55, 26, 58.7, 30, 55, "y")):
        C(x + 1.6, hi, .8, lo - hi, col)
        C(x, a, 4, z - a, col)
    return b.image()
