"""Registration of security interest: A peculiar Indian problem (16 August 2025).

Shows   A mortgage deed of 1613, for a house in Blackfriars, London. Its wax seal hangs from it three
        times, and each time goes into another register box.
Yellow  The same seal three times: one security, registered under three laws.
Finding "three different registrations are necessary under three different laws for the same security."
Picture Detail of the Blackfriars mortgage deed, 11 March 1613, by William Shakespeare and others to
        Henry Walker. British Library, Egerton MS 1787. CC0, Wikimedia Commons:
        File:Signature of William Shakespeare - Blackfriars mortgage-deed (1613) - BL Egerton MS 1787.jpg
Checked The date, the parties, the house and the shelfmark, against the British Library's description on
        Wikimedia Commons (which spells the lender "Harry" Walker).
Stands for  The deed is English and is not in the article; it is a well-known example of a security.
Changed in the picture  The photograph shows one seal on one tag. The tag and seal are cut out along
        outlines read off by hand and repeated three times, and the deed is cut at its lower fold. The
        signature, on the upper part of the tag, is hidden behind the deed.
Illustrative  The three register boxes.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image, ImageDraw
import thumblib

FOLDER = "2025/08/registration-of-security-interest"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Mortgage deed for a house in Blackfriars, London, 11 March 1613, signed by William Shakespeare and others (detail; the seal is repeated). British Library, Egerton MS 1787, CC0, via Wikimedia Commons."
ALT = "A handwritten mortgage deed of 1613 from which the same wax seal, in yellow, hangs three times, each time going into a separate black register box."
WORK = thumblib.CACHE / "registration-of-security-interest"
DEED = "File:Signature of William Shakespeare - Blackfriars mortgage-deed (1613) - BL Egerton MS 1787.jpg"

# Places on the photograph are in units of 1/1182 of its width.
FOLD = 372                                                # where the deed is cut
TAG = [(365, 378), (828, 378), (814, 720), (806, 885), (745, 965), (725, 1100), (700, 1300), (650, 1385), (667, 1640), (622, 2200),
       (560, 2273), (275, 2273), (215, 2195), (235, 1800), (268, 1600), (385, 1350), (385, 1100), (420, 1010), (358, 915), (356, 720)]
SEAL = [(358, 1100), (372, 1058), (430, 1025), (520, 1006), (600, 1004), (665, 1018), (712, 1052), (738, 1100), (752, 1170), (751, 1250),
        (738, 1310), (700, 1350), (655, 1383), (540, 1382), (440, 1375), (398, 1345), (375, 1290), (360, 1200)]
# start   where on the photograph the deed begins      z   size of the tag and seal
# hang    height of the point 520 on the tag, in cells   box  top, half width and height of a register, then its label
LAYOUT = {"square": (0, 1.7, 20, (53, 8, 11), (4, 4, 3), (11.5, 32, 52.5)),
          "wide": (205, 1.4, 3.45, (29.5, 8, 6.5), (2, 4, 2.5), (11.5, 32, 52.5))}


def few(im, p, tones=14):
    """Cut a picture with smooth tones to a few fixed colours of its paper, so that the file stays small."""
    mix = thumblib.mix
    cols = [mix(p["m"], p["s"], i / 6) for i in range(6)] + [mix(p["s"], p["g"], i / (tones - 1)) for i in range(tones)]
    cols += [p["q"], p["y"]] + [mix(p["y"], p["m"], i / 6) for i in range(1, 6)]
    pal = Image.new("P", (1, 1))
    pal.putpalette((sum(map(list, cols), []) + list(p["g"]) * 256)[:768])
    return im.quantize(palette=pal, dither=Image.NONE).convert("RGB")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    start, z, hang, (top, half, high), (down, lab, lab_h), places = LAYOUT[shape]
    im = thumblib.commons(DEED, WORK)
    k = im.size[0] / 1182
    g = thumblib.lum(im)
    paper = Image.fromarray(thumblib.ramp(g, ((.2, p["m"]), (.48, p["s"]), (.68, p["q"]), (.84, p["g"]))))
    dark = thumblib.mix(p["y"], p["m"], .88)
    wax = Image.fromarray(thumblib.ramp(np.clip(thumblib.soft(g, 3 * k) - thumblib.soft(g, 26 * k) + .5, 0, 1),
                                        ((.39, dark), (.435, p["y"]))))

    def cut(src, poly):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in poly], fill=255)
        size = (round(im.size[0] * z / k), round(im.size[1] * z / k))
        return src.resize(size, Image.LANCZOS), m.resize(size, Image.LANCZOS)

    W, H = b.im.size
    s = W / 1182
    deep = FOLD - start
    deed = paper.crop((0, round(start * k), im.size[0], round(FOLD * k))).resize((W, round(deep * s)), Image.LANCZOS)
    b.ground(Image.new("RGB", (W, H), p["s"]))
    tag, tm = cut(paper, TAG)
    seal, sm = cut(wax, SEAL)
    for cx in places:
        at = (round(cx * 50 - 556 * z), round(hang * 50 - 520 * z))
        b.im.paste(tag, at, tm)
        b.im.paste(seal, at, sm)
        b.box(cx - 11, top, 22, high, "s")                # the end of the tag is inside the register
        b.box(cx - half, top, 2 * half, high, "m")
        b.box(cx - lab, top + down, 2 * lab, lab_h, "g")
    b.im.paste(deed, (0, 0))
    b.box(0, deep * s / 50, b.cols, .5, "m")
    return few(b.image(), p)
