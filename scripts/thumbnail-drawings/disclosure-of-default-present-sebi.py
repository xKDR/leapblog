"""Thumbnail for "Disclosure of default: The present SEBI disclosure regulation is adequate" (2018-01-11).

Shows: a real city fire alarm bell of 1860, hung from a beam with its rope untouched. The dotted arcs
at its sides are the sound that is missing.

Yellow: the rope and its handle, which nobody has pulled. The article: "This is not a failure of
regulations ... This is a failure on the executive side. The materiality thresholds under LODR are
being pervasively ignored, and SEBI has not punished violators." The rule is there, like the bell;
what is missing is someone to act on it.

The real picture: the City Fire Alarm Bell made by Naylor Vickers & Co., 1860, on display in
Nashua, New Hampshire, United States. Photograph by Daderot, 2017, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:City_Fire_Alarm_Bell,_made_by_Naylor_Vickers_%26_Co.,_No,_1665,_1860_-_Nashua,_New_Hampshire_-_DSC07375.jpg

Illustrative: the bell stands for an alarm that is not raised and is not in the article. The beam, the
rope and the arcs are drawn; the real bell stands in a frame on the ground, and the photograph shows no
rope. The number of dots means nothing. "Vickers & Co 1860" can be read on the bell itself.
"""
import math
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/01/disclosure-of-default-present-sebi"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("City fire alarm bell by Naylor Vickers & Co., 1860, Nashua, New Hampshire. Photograph by Daderot, 2017, CC0, "
          "via Wikimedia Commons, changed.")
ALT = "An old fire alarm bell hanging from a beam, with a yellow rope below it that nobody has pulled."

WORK = tl.CACHE / "disclosure-of-default-present-sebi"
S = tl.U * tl.SS

# the bell and its yoke, traced on the copy 1280 pixels wide
YOKE = [(308, 500), (320, 420), (350, 350), (395, 290), (455, 245), (522, 215), (522, 168), (560, 168), (560, 212), (580, 205), (600, 196),
        (680, 196), (705, 205), (720, 212), (722, 168), (760, 168), (760, 216), (830, 245), (890, 290), (935, 350), (962, 420), (972, 500),
        (970, 600), (966, 670), (960, 688), (885, 688), (878, 670), (886, 600), (884, 520), (870, 440), (840, 385), (800, 345), (750, 325),
        (708, 318), (712, 385), (582, 385), (582, 318), (540, 325), (490, 345), (450, 385), (418, 440), (402, 520), (398, 600), (400, 670),
        (392, 688), (318, 688), (314, 670), (310, 600)]
CAST = [(580, 374), (712, 374), (770, 382), (812, 405), (824, 440), (828, 520), (838, 640), (860, 730), (900, 810), (950, 860), (975, 900),
        (978, 940), (940, 975), (860, 1002), (760, 1018), (640, 1022), (520, 1016), (420, 1000), (345, 975), (314, 940), (316, 900),
        (340, 862), (395, 800), (430, 730), (452, 640), (462, 520), (464, 430), (480, 402), (520, 382)]


def bell(p, k):
    """The yoke and the bell in flat tones, k drawing pixels to a pixel of the photograph, each with its mask."""
    im = tl.commons("File:City Fire Alarm Bell, made by Naylor Vickers & Co., No, 1665, 1860 - Nashua, New Hampshire - DSC07375.jpg", WORK, 1280)
    if im.width != 1280:
        im = im.resize((1280, 1633), Image.LANCZOS)
    size = (round(1280 * k), round(1060 * k))
    g = tl.lum(im.crop((0, 0, 1280, 1060)).resize(size, Image.LANCZOS))
    dark = tl.mix(p["m"], p["s"], .5)
    out = []
    for part, r, cuts in ((YOKE, 7, (.56, .8)), (CAST, 8, (.43, .53))):  # the yoke is kept darker than the bell
        art = Image.fromarray(tl.clean(tl.poster(tl.soft(g, r * k), cuts, (p["m"], dark, p["s"])), 13 if k > 2 else 7))
        m = Image.new("L", size, 0)
        ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in part], fill=255)
        out.append((art, m.filter(ImageFilter.GaussianBlur(7 * k)).point(lambda v: 255 * (v > 127))))
    return out


# scale of the bell; top of the yoke; beam (x, y, w, h); block under it (x, y, w, h); size of the rope and its handle;
# length of the rope; the arcs: radii, middle, distance between dots
LAYOUT = {"square": (2.1, 6.6, (11, 5, 42, 2.4), (26.8, 7, 10.4, 1.8), 1, 9, (21.5, 25), 33, 3.1),
          "wide": (1.18, 4.2, (5, 3, 54, 1.9), (29.1, 4.8, 5.8, 1), .72, 3.4, (17, 22), 18, 3)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    k, top, beam, block, t, length, radii, mid, gap = LAYOUT[shape]
    x0, y0 = 1600 - round(643 * k), round(top * S) - round(168 * k)
    rope = (1000 * k + y0) / S
    b.box(32 - .6 * t, rope, 1.2 * t, length + t, "y")
    for dx, dy, h in ((1.6, 0, 1.4), (2.2, 1.9, 5), (1.6, 7.4, 1.2)):    # the handle
        b.box(32 - dx * t, rope + length + dy * t, 2 * dx * t, h * t, "y")
    for art, m in bell(b.p, k):
        b.im.paste(art, (x0, y0), m)
    b.box(*beam); b.box(*block)                                          # the beam it hangs from
    for r in radii:
        for s in (-1, 1):
            for i in range(-3, 4):
                a = i * gap / r
                b.box(32 + s * r * math.cos(a) - .5, mid + r * math.sin(a) - .5, 1, 1, "s")
    return b.image()
