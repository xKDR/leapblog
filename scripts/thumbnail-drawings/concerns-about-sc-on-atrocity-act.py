"""Thumbnail for "Concerns about the SC on the Atrocity Act" (2018-04-26).

Shows: an Indian shield of the 18th century. One piece has broken off it.

Yellow: the broken piece, the protection that the Court's directions took out of the law. The article:
"The Parliament consciously and deliberately, expressly excluded the grant of pre-arrest bail for alleged
offenders, in S. 18 of the Act." and "The Supreme Court recently has reversed this."

The real picture: a dhal (shield) of buffalo hide, brass and rock crystal, Rajasthan, 18th century, Royal
Ontario Museum, Toronto. Photograph by Daderot, 2013, CC0, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:Charma_dhal_(shield),_India,_Rajasthan,_Mughal_period,_18th_century,_buffalo_hide,_brass,_rock_crystal,_bronze,_enamel,_gold_paint,_lacquer_-_Royal_Ontario_Museum_-_DSC04545.JPG

Illustrative: the shield stands for protection only. The size and shape of the broken piece are drawn and
mean nothing. A painted sun with a face at the middle of the shield is covered with a plain disc.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/04/concerns-about-sc-on-atrocity-act"
PAPER = "beige"
KIND = "real picture"
CREDIT = 'Shield (dhal), Rajasthan, 18th century, Royal Ontario Museum. Photograph by Daderot, 2013, CC0, via Wikimedia Commons, changed.'
ALT = 'An old round Indian shield with one piece broken off it, in yellow.'

WORK = tl.CACHE / "concerns-about-sc-on-atrocity-act"
S = tl.U * tl.SS


PHOTO = ("File:Charma dhal (shield), India, Rajasthan, Mughal period, 18th century, buffalo hide, brass, rock crystal, "
         "bronze, enamel, gold paint, lacquer - Royal Ontario Museum - DSC04545.JPG")
N = 2460                                                      # 49 cells across


def shield():
    """The shield in flat tones, the same in gold and black for the broken piece, and the two masks."""
    p = tl.pal(PAPER)
    im = tl.commons(PHOTO, WORK, 1280)
    k, n = im.size[0] / 1280, N
    im = tl.crop(im, 640 * k, 656 * k, 600 * k).resize((n, n), Image.LANCZOS)
    g0 = tl.lum(im)
    g, near = tl.soft(g0, 7), tl.soft(g0, 200)                # even out the lamps: each part against its surroundings
    spread = np.sqrt(np.maximum(tl.soft((g0 - near) ** 2 * 8, 200) / 8, 1e-4))
    z = np.clip((g - near) / (spread * 4) + .5, 0, 1)
    a = np.asarray(im, np.float32)
    hide = tl.soft(np.clip(a[..., 0] / (a[..., 1] + 1) / 3, 0, 1), 9) > .50     # the plain red hide stays flat
    z[hide] = 0
    gilt = tl.soft(np.clip((a[..., 1] + 1) / (a[..., 0] + 1), 0, 1), 5) > .60    # gold paint, in light or in shade
    z = np.where(gilt & (tl.soft(g0, 5) > .17), np.maximum(z, .6), z)
    tones = tl.clean(tl.poster(z, (.45, .55, .75), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 13)
    gold = tl.clean(tl.poster(z, (.52,), (p["y"], p["m"])), 13)
    yy, xx = np.mgrid[:n, :n]
    away = np.hypot(xx - n / 2, yy - n / 2) / (n / 2)
    sun = np.hypot(xx - n * .5015, yy - n * .489) / (n / 2)   # the painted face at the centre is covered
    tones[sun < .155] = p["m"]
    tones[sun < .115] = p["s"]
    tones[away > .945] = p["m"]
    gold[away > .945] = p["m"]
    edge = [(1.4, -.30), (.86, -.20), (.66, -.05), (.48, -.09), (.20, .17), (.24, .36), (.06, .55), (.12, .74), (-.02, 1.4), (1.4, 1.4)]
    cut = Image.new("L", (n, n), 0)
    ImageDraw.Draw(cut).polygon([((1 + x) * n / 2, (1 + y) * n / 2) for x, y in edge], fill=255)
    piece = np.asarray(cut) > 127
    M = lambda m: Image.fromarray((m * 255).astype(np.uint8))
    return Image.fromarray(tones), Image.fromarray(gold), M((away < .995) & ~piece), M((away < .995) & piece)


# the shield's width in drawing pixels, its left top corner, and how far the piece has moved
LAYOUT = {"square": (N, (270, 270), (200, 200)), "wide": (1560, (660, 76), (250, 96))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    n, (x, y), (dx, dy) = LAYOUT[shape]
    tones, gold, rest, piece = shield()
    if n != N:
        tones, gold, rest, piece = (i.resize((n, n), Image.LANCZOS) for i in (tones, gold, rest, piece))
    b.im.paste(tones, (x, y), rest)
    b.im.paste(gold, (x + dx, y + dy), piece)
    return b.image()
