"""Bank recapitalisation: The allocation challenge (30 January 2018).

Shows   An open safe from an old catalogue. It has room for 28 notes and holds 15. Each stands for Rs 0.1 trillion.
        The wide picture also shows the same safe closed, as the catalogue does on the facing page.
Yellow  The money promised: 15 of the 28 that are needed.
Finding "To reach a PCR of 70%, PSBs need to make additional provisions of Rs. 2.8 trillion. This is also the
        amount of additional capital they need." "Against this, the government is committing Rs. 1.53 trillion,
        over two years." And: "The recapitalisation funds committed are far less than what the banks need."
Picture Double-door fire-proof safe No. 160, open and closed, catalogue of the Schwab Safe and Lock Company of
        Lafayette, Indiana, and Chicago, 1907, pages 30 and 31; Indiana State Library. Public domain, Wikimedia
        Commons: File:The Schwab Safe & Lock Company catalog - DPLA - 9ced85ab1dac6f5d28629203361b8335 (page 17).jpg
Checked Both amounts, against the article. The maker, the year and the licence, against Wikimedia Commons.
Stands for  The safe is American and stands for the banks.
Changed in the picture  The safe is cut out along an outline read off by hand and put in flat tones. Its shelves are
        cleared, and the maker's name, the flowers and the small painting on the closed door are painted out.
Rounded Rs 1.53 trillion is drawn as 15 notes. The picture shows that the money is too little, not how it is shared.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw
import thumblib

FOLDER = "2018/01/bank-recapitalisation-allocation"
PAPER = "beige"
KIND = "real picture"
CREDIT = "An open safe, from the catalogue of the Schwab Safe and Lock Company, 1907, public domain, via Wikimedia Commons, changed."
ALT = "An open safe with room for 28 banknotes that holds only 15, in yellow."
WORK = thumblib.CACHE / "bank-recapitalisation-allocation"
FILE = "File:The Schwab Safe & Lock Company catalog - DPLA - 9ced85ab1dac6f5d28629203361b8335 (page 17).jpg"

NEED, HAVE = 28, 15
# The outlines, without the shadows, in pixels of two parts of the page (1920 wide): the open safe and the closed one
OPEN = [(284, 170), (732, 170), (734, 201), (896, 201), (890, 782), (727, 776), (725, 802), (718, 840), (712, 850),
        (715, 872), (708, 895), (690, 910), (665, 910), (645, 896), (635, 872), (637, 850), (600, 832), (567, 815), (567, 803),
        (438, 803), (430, 822), (400, 830), (362, 846), (366, 870), (358, 894), (338, 908), (315, 908), (295, 895),
        (285, 870), (290, 845), (286, 803), (279, 795), (279, 770), (308, 768), (90, 768), (72, 745), (80, 240), (112, 198), (284, 198)]
OPEN_BOX, OPEN_AT = (68, 166, 900, 914), (940, 210)
SHUT = [(33, 25), (40, 20), (440, 20), (450, 25), (453, 34), (470, 40), (478, 44), (475, 575), (466, 590), (460, 601), (472, 611), (477, 630), (474, 652),
        (462, 667), (450, 671), (444, 667), (441, 672), (436, 690), (440, 716), (432, 736), (414, 749), (392, 750), (370, 741), (356, 722),
        (354, 700), (362, 684), (350, 674), (318, 668), (300, 655), (293, 648), (172, 648), (160, 660), (142, 672), (110, 680), (114, 700), (112, 720),
        (100, 738), (80, 749), (58, 748), (38, 736), (29, 716), (30, 694), (36, 676), (31, 660), (31, 640), (27, 632)]
SHUT_BOX, SHUT_AT = (22, 14, 484, 756), (240, 330)

# In cells for one pixel, and where the open safe's point (484, 540) goes; then the closed safe's left and the wheels' foot
LAYOUT = {"square": (52 / 826, (32, 32.3), None), "wide": (.0428, (43.3, 17.9), 4)}


def dots(b, x, y, w, h, k, t, step):
    """A dotted outline whose corners always hold a square."""
    nx, ny = max(1, round((w - t) / step)), max(1, round((h - t) / step))
    for i in range(nx + 1):
        for yy in (y, y + h - t):
            b.box(x + (w - t) * i / nx, yy, t, t, k)
    for i in range(1, ny):
        for xx in (x, x + w - t):
            b.box(xx, y + (h - t) * i / ny, t, t, k)


def cut(im, at, box, edge, k, cuts, cols):
    """One safe in flat tones and its mask, k drawing pixels for one of the page."""
    size = round((box[2] - box[0]) * k), round((box[3] - box[1]) * k)
    full = tuple(v + at[i % 2] for i, v in enumerate(box))
    g = thumblib.soft(thumblib.lum(im.crop(full).resize(size, Image.LANCZOS)), 5 * k / (52 / 826 * 50))
    m = Image.new("L", (960, 960), 0)
    ImageDraw.Draw(m).polygon(edge, fill=255)
    return Image.fromarray(thumblib.clean(thumblib.poster(g, cuts, cols), 7)), m.crop(box).resize(size, Image.LANCZOS)


def draw(shape):
    b, s = thumblib.Board(shape, PAPER), thumblib.U * thumblib.SS
    p, (k, (cx, cy), shut) = b.p, LAYOUT[shape]
    im, half = thumblib.commons(FILE, WORK, 1920), thumblib.mix(b.p["m"], b.p["s"], .6)
    X, Y = lambda x: cx + (x - 484) * k, lambda y: cy + (y - 540) * k
    flat, m = cut(im, OPEN_AT, OPEN_BOX, OPEN, k * s, (.36, .6, .8), (p["m"], half, p["s"], p["g"]))
    b.im.paste(flat, (round(X(OPEN_BOX[0]) * s), round(Y(OPEN_BOX[1]) * s)), m)
    R = lambda x0, y0, x1, y1, c: b.box(X(x0), Y(y0), (x1 - x0) * k, (y1 - y0) * k, c)
    R(116, 296, 240, 650, half); R(753, 292, 817, 650, half)          # the maker's name and town, and the flowers
    R(322, 236, 672, 742, "m")                                        # the inside, cleared
    f = k / (52 / 826)
    cols, rows, w, h = 4, 7, 4.55 * f, 3.35 * f
    gx, gy = ((672 - 322) * k - cols * w) / (cols + 1), ((742 - 236) * k - rows * h) / (rows + 1)
    for i in range(NEED):
        r, c = divmod(i, cols)
        x, y = X(322) + gx + c * (w + gx), Y(742) - (r + 1) * (h + gy)
        if i < HAVE:
            b.box(x, y, w, h, "y"); b.dot(x + w / 2, y + h / 2, .72 * f, "m")
            b.box(x + .5 * f, y + h / 2 - .25 * f, .5 * f, .5 * f); b.box(x + w - f, y + h / 2 - .25 * f, .5 * f, .5 * f)
        else:
            dots(b, x, y, w, h, "s", .4 * f, .78 * f)
    if shut:                                                          # the same safe closed, in quiet tones
        flat, m = cut(im, SHUT_AT, SHUT_BOX, SHUT, k * s, (.5, .7), (half, p["s"], p["q"]))
        x0, y0 = shut, Y(910) - (750 - SHUT_BOX[1]) * k                # both safes stand on one line
        b.im.paste(flat, (round(x0 * s), round(y0 * s)), m)
        Q = lambda x0_, y0_, x1, y1, c: b.box(x0 + (x0_ - SHUT_BOX[0]) * k, y0 + (y0_ - SHUT_BOX[1]) * k, (x1 - x0_) * k, (y1 - y0_) * k, c)
        for part in ((84, 76, 392, 304), (84, 388, 392, 586), (84, 300, 150, 392), (190, 300, 280, 392), (370, 300, 392, 392)):
            Q(*part, half)                                            # all but the handles and the dial: the painting, the name, the flowers
    return b.image()
