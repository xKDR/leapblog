"""Thumbnail for "Analysing the National Medical Commission Bill: Composition" (2018-01-29).

Shows: a real stethoscope with 25 blocks, one for each seat on the proposed National Medical
Commission. In the square the blocks stand in one row; in the wide one, in five rows of five.

Yellow: the 20 seats held by doctors. The article: "Conservatively, 20 out of 25 members of the NMC
will be doctors." Its table gives 20 professional members, three from the public and two from the
government, and adds that the number may vary if the Member Secretary is a doctor as well.

The real picture: "Stethoscope-2.png" on Wikimedia Commons, by Sonarpulse, 2008, who cut out the
background of a photograph by HujiStat, 2007. Public domain.
https://commons.wikimedia.org/wiki/File:Stethoscope-2.png

Illustrative: the stethoscope is a modern one and stands for doctors in general; it is not in the
article. The order of the seats means nothing.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/01/analysing-nmc-bill-1-composition-of-nmc"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Stethoscope. Photograph by HujiStat, 2007, background removed by Sonarpulse, 2008, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "A stethoscope with 25 blocks for the seats on the medical commission, 20 of them yellow for the seats held by doctors."

WORK = tl.CACHE / "analysing-nmc-bill-1-composition-of-nmc"
S = tl.U * tl.SS


def stethoscope(p, scale):
    """The stethoscope in flat tones, `scale` finished pixels to one of the photograph, and the mask that cuts it out."""
    tl.commons("File:Stethoscope-2.png", WORK, None)                     # fetches and records it, but drops the cut-out
    im = Image.open(WORK / "sources" / "commons-stethoscope-2-full.png").convert("RGBA")
    k, r = scale * tl.SS, scale / 2.22                                   # blurs keep their size on the object
    size = (round(im.width * k), round(im.height * k))
    al = np.asarray(im.getchannel("A").resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(12 * r)), np.float32) / 255
    flat = Image.new("RGB", im.size, p["m"])
    flat.paste(im.convert("RGB"), mask=im.getchannel("A"))
    g = np.asarray(flat.convert("L").resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(10 * r)), np.float32) / 255
    art = tl.clean(tl.poster(g, (.36, .56), (p["m"], p["s"], p["q"])), 9)
    m = Image.fromarray(((al > .5) * 255).astype(np.uint8))
    box = m.getbbox()
    return Image.fromarray(art).crop(box), m.crop(box)


def draw(shape):
    b = tl.Board(shape, PAPER)
    scale = 2.22 if shape == "square" else 1.6
    art, m = stethoscope(b.p, scale)
    left = (b.im.width - art.width) // 2 if shape == "square" else round(3.6 * S)
    top = round(6 * S) if shape == "square" else (b.im.height - art.height) // 2
    b.im.paste(art, (left, top), m)
    r = scale / 2.22
    b.dot(left / S + 21.45 * r, top / S + 29.2 * r, .75 * r)             # a pinhole between two tubes, closed
    if shape == "square":                                                # 25 seats in one row, a block each
        step, w = 2.1, 1.5
        x0 = (64 - (24 * step + w)) / 2
        for i in range(25):
            b.box(x0 + i * step, 52.4, w, 5.6, "y" if i < 20 else "m")
    else:                                                                # the same seats, five to a row
        for i in range(25):
            b.box(44.4 + i % 5 * 3.4, 3.6 + i // 5 * 5.9, 2.4, 5.2, "y" if i < 20 else "m")
    return b.image()
