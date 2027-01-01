"""Thumbnail for "Elements of the low Indian labour force participation rate: The elderly" (2019-10-31).

Shows: an old rocking chair with a briefcase set down beside it, and eight squares for people aged 65 and
over, of whom one is in the labour force.

Yellow: the briefcase, which is the work left behind, and the one square in eight. The article's table of
India, the US and Japan gives India a labour force participation rate of 12.1 per cent at 65 and above,
and the text says that although few have a pension "we see a sharp drop at age 60".

The real picture: a rocking chair made in the United States, 1820 to 1850, The Metropolitan Museum of
Art, CC0, Wikimedia Commons. Its grey ground is cut away.
https://commons.wikimedia.org/wiki/File:Rocking_Chair_MET_DP263983.jpg

Illustrative: the chair is not Indian and stands for old age in general; one in eight is 12.5 per cent,
rounded from 12.1; a briefcase is an office sign, and most older Indian workers are not in offices."""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/10/elements-of-low-indian-labour-force"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Rocking chair, made in the United States, 1820 to 1850. The Metropolitan Museum of Art, CC0, via Wikimedia Commons, changed."
ALT = "An old rocking chair with a yellow briefcase beside it, under eight squares of which one is yellow."

WORK = tl.CACHE / "elements-of-low-indian-labour-force"

def briefcase(b, x, y, w, h, k="y", line="m"):
    b.frame(x + w * .33, y - h * .2, w * .34, h * .3, line, 1.3)
    b.box(x, y, w, h, line)
    b.box(x + 1, y + 1, w - 2, h - 2, k)
    b.box(x + 1, y + h * .46, w - 2, 1, line)
    b.box(x + w / 2 - 1.8, y + h * .46 - 1.2, 3.6, 3.6, line)

def chair(p, tall):
    """The rocking chair `tall` cells high in flat tones, and the mask that cuts it out of its grey ground."""
    im = tl.commons("File:Rocking Chair MET DP263983.jpg", WORK, 1280)
    w, h = im.size
    im = im.crop((round(w * .25), round(h * .13), round(w * .81), round(h * .885)))
    k = tall * 50 / im.height
    im = im.resize((round(im.width * k), round(tall * 50)), Image.LANCZOS)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    wood = a[..., 0] - a[..., 2]                              # the ground is grey: only the chair is warm
    m = Image.fromarray(((wood > .135) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))
    g = tl.soft(tl.lum(im), 4)
    art = tl.clean(tl.poster(g, (.47, .68), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"])), 9)
    box = m.getbbox()
    return Image.fromarray(art).crop(box), m.crop(box)

# chair height and left edge, floor, briefcase, then the squares' left, top, size and step
LAYOUT = {"square": (48, 6.5, 56, (35, 39, 23, 17), 35, 10, 4.7, 6.1),
          "wide": (31.5, 8.5, 33, (33.5, 20, 21.7, 13), 33.5, 3, 4.6, 5.7)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    tall, cx, floor, case, sx, sy, side, step = LAYOUT[shape]
    art, m = chair(b.p, tall)
    b.im.paste(art, (round(cx * 50), round(floor * 50) - art.height), m)
    b.box(4, floor, 56, 1.2, "m")
    briefcase(b, *case)
    for i in range(8):                                    # past 65, one in eight is in the labour force
        b.box(sx + i % 4 * step, sy + i // 4 * step, side, side, "y" if i == 7 else "s")
    return b.image()
