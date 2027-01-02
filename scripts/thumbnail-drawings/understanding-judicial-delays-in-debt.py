"""Understanding judicial delays in debt tribunals (1 May 2017).

Shows   An old hourglass lying on its side, so that no sand runs. Under it is a row of twelve hearings.
Yellow  The sand that has stopped, and seven of the twelve squares: the hearings at which nothing moved.
Finding More than half of the hearings in cases to recover bank debts fail. The article: "Of the 474 hearings, 274
        hearings (about 58%) were hearing failures." Seven squares in twelve are 58 per cent.
The real picture: an hourglass photographed by the Wellcome Collection (image L0011323), CC BY 4.0, Wikimedia
        Commons, called Georgian there with a question mark. Turned on its side, its wood and glass filled in flat, the sand moved.
        https://commons.wikimedia.org/wiki/File:Georgian%3F_hourglass_Wellcome_L0011323.jpg
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/05/understanding-judicial-delays-in-debt"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("An old hourglass, perhaps Georgian. Photograph by the Wellcome Collection, CC BY 4.0, via Wikimedia Commons, changed.")
ALT = "An old hourglass lying on its side, its yellow sand no longer running. Below it is a row of twelve squares, seven of them yellow."

WORK = tl.CACHE / "understanding-judicial-delays-in-debt"
NAME = "File:Georgian? hourglass Wellcome L0011323.jpg"
# on a copy 776 wide and 1100 high: the hourglass, its wood, and the two glass bulbs
PART = (186, 110, 594, 966)
WOOD = [[(192, 136), (192, 178), (230, 200), (310, 208), (400, 210), (500, 206), (560, 196), (587, 182), (587, 146), (560, 128), (480, 116), (389, 112), (290, 116), (220, 126)],
        [(204, 866), (206, 890), (240, 925), (310, 952), (384, 962), (470, 952), (540, 922), (563, 890), (565, 868), (550, 876), (440, 905), (330, 905), (222, 876)],
        [(214, 200), (258, 200), (262, 885), (222, 875)], [(398, 205), (434, 205), (399, 935), (362, 935)], [(498, 200), (553, 200), (555, 885), (511, 885)],
        [(484, 430), (502, 430), (502, 700), (466, 650)], [(332, 545), (345, 528), (440, 526), (462, 545), (458, 575), (440, 586), (350, 586), (334, 570)]]
FACE = (202, 120, 577, 184)                                     # the top of the upper disc
BULBS = [[(270, 240), (290, 212), (350, 208), (495, 212), (500, 240), (500, 400), (470, 440), (430, 522), (370, 524), (330, 440), (285, 370), (267, 300)],
         [(365, 586), (425, 586), (460, 620), (500, 690), (513, 760), (508, 830), (480, 880), (420, 897), (340, 893), (290, 860), (271, 800), (275, 730), (300, 680), (340, 620)]]
LEVEL = 398                                                     # the sand, once the glass lies down, comes up to here

# glass: left, top and length of the hourglass; row: left, top, side and step of the squares
LAYOUT = {"square": dict(glass=(6, 11.5, 52), row=(6.1, 45.6, 3.7, 4.37)), "wide": dict(glass=(9.5, 3.2, 45), row=(9.6, 28.6, 3.2, 3.78))}


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, s = b.p, tl.U * tl.SS
    x, y, w = at["glass"]
    im = tl.commons(NAME, WORK, 960)
    f = im.size[0] / 776
    k = w * s / (PART[3] - PART[1])
    size = (round((PART[2] - PART[0]) * k), round(w * s))
    im = im.crop([round(v * f) for v in PART]).resize(size, Image.LANCZOS)

    def area(*shapes):
        m = Image.new("L", size, 0)
        for pts in shapes:
            ImageDraw.Draw(m).polygon([((u - PART[0]) * k, (v - PART[1]) * k) for u, v in pts], fill=255)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(14))) > 127      # rounds the corners
    bulbs = area(*BULBS)
    out = np.zeros(size[::-1] + (3,), np.uint8)
    out[:] = p["g"]
    wood = area(*WOOD)
    rim = np.asarray(Image.fromarray((bulbs * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(21))) > 127
    out[rim] = p["m"]
    out[bulbs] = p["q"]
    out[bulbs & (np.arange(size[0]) < (LEVEL - PART[0]) * k)[None, :]] = p["y"]
    out[wood] = p["m"]
    face = Image.new("L", size, 0)
    ImageDraw.Draw(face).ellipse([(v - PART[n % 2]) * k for n, v in enumerate(FACE)], fill=255)
    out[np.asarray(face) > 127] = p["s"]
    out = tl.clean(out, 15)
    b.im.paste(Image.fromarray(out).rotate(90, expand=True), (round(x * s), round(y * s)))
    rx, ry, side, step = at["row"]
    for i in range(12):
        b.box(rx + i * step, ry, side, side)
        b.box(rx + i * step + .4, ry + .4, side - .8, side - .8, "y" if i < 7 else "g")
    return b.image()
