"""Thumbnail for "Online dispute resolution in India: Looking beyond the window of opportunity" (2021-04-14).

Shows: a desktop computer of the 1980s with the scales of justice on its screen. In the wide picture what is
on the screen is drawn a second time, large, beside the machine.

Yellow: the scales on the screen, disputes settled online. The article: "a broader policy push towards
mandatory ODR could end up disenfranchising several sections of the population." The picture shows the
subject and not this warning.

The real picture: "IBM PC XT (transparent)", a composite photograph by Hidalgo944, made from photographs by
Hidalgo944, Fried Dough and FA2010. Public domain, Wikimedia Commons, where it has no date. Recoloured, with
the maker's three badges painted out and the screen redrawn.
https://commons.wikimedia.org/wiki/File:IBM_PC_XT_(transparent).png

Illustrative: the computer is far older than online dispute resolution in India, is not in the article, and
is only a sign for it. The scales are drawn.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/online-dispute-resolution-in-india"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("An IBM Personal Computer XT. Composite photograph by Hidalgo944, from photographs by Hidalgo944, Fried Dough and FA2010, "
          "CC0 and public domain, via Wikimedia Commons, changed.")
ALT = "A desktop computer of the 1980s with the scales of justice in yellow on its black screen."

WORK = tl.CACHE / "online-dispute-resolution-in-india"
S = tl.U * tl.SS


def scales(b, at):
    """Yellow scales; at(u, v) is a place on the screen behind them, 0 to 1 across and 0 to 1 down."""
    shape = lambda pts, c="y": b.poly([at(u, v) for u, v in pts], c)
    box = lambda u0, v0, u1, v1: shape([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    box(.473, .12, .527, .86); box(.35, .81, .65, .89); box(.13, .2, .87, .265)
    shape([(.5 + .055 * math.cos(t), .155 + .06 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)])
    for cx in (.21, .79):
        for q in (-1, 1):
            shape([(cx - .013, .24), (cx + .013, .24), (cx + q * .125 + .014, .58), (cx + q * .125 - .014, .58)])
        shape([(cx + .165 * math.cos(t), .57 + .14 * math.sin(t)) for t in np.linspace(0, math.pi, 40)])


def computer(b, cx, cy, cells, blur, size, rim):
    """The machine in flat tones, `cells` wide about cx, cy, with the scales on its screen."""
    p = b.p
    tl.commons("File:IBM PC XT (transparent).png", WORK, 1920)
    im = Image.open(WORK / "sources" / "commons-ibm-pc-xt-transparent.png").convert("RGBA")       # with its clear ground
    w = round(cells * S)
    k = w / 1000                                         # points below were read on a copy 1000 wide
    im = im.resize((w, round(w * im.size[1] / im.size[0])), Image.LANCZOS)
    solid = tl.soft(np.asarray(im)[..., 3] / 255, 3) > .5
    flat = Image.new("RGB", im.size, (190, 190, 190))
    flat.paste(im, (0, 0), im)
    d = ImageDraw.Draw(flat)
    for quad, tone in ((((646, 174), (688, 176), (686, 224), (645, 220)), 142), (((238, 483), (272, 487), (273, 530), (239, 526)), 145),
                       (((186, 622), (216, 588), (250, 600), (224, 634)), 190)):
        d.polygon([(x * k, y * k) for x, y in quad], fill=(tone,) * 3)           # the maker's three badges go
    g = tl.soft(tl.lum(flat), blur)
    out = tl.clean(tl.poster(g, (.27, .47, .63, .74), (p["m"], tl.mix(p["m"], p["s"], .62), p["s"], p["q"], p["g"])), size)
    left, top = round(cx * S - w / 2), round(cy * S - im.size[1] / 2)
    edge = Image.fromarray((solid * 255).astype(np.uint8))
    ring = Image.new("L", b.im.size, 0)
    ring.paste(edge, (left, top))
    ring = tl.soft(np.asarray(ring) / 255, rim)
    ring = Image.fromarray((np.clip((ring - .025) / .05, 0, 1) * 255).astype(np.uint8))      # a thin even outline
    b.im.paste(Image.new("RGB", b.im.size, p["m"]), (0, 0), ring)
    b.im.paste(Image.fromarray(out), (left, top), edge)
    b.d = ImageDraw.Draw(b.im)
    a, e, f, h = ((329, 122), (621, 153), (615, 415), (342, 358))                # the corners of the screen

    def at(u, v):
        x = (1 - v) * ((1 - u) * a[0] + u * e[0]) + v * ((1 - u) * h[0] + u * f[0])
        y = (1 - v) * ((1 - u) * a[1] + u * e[1]) + v * ((1 - u) * h[1] + u * f[1])
        return (left + x * k) / S, (top + y * k) / S
    b.poly([at(u, v) for u, v in ((.025, .03), (.5, .005), (.975, .03), (.985, .5), (.975, .965), (.5, .985), (.025, .965), (.01, .5))], "m")
    scales(b, at)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        computer(b, 32, 32, 52.5, 3.5, 7, 9)
    else:
        computer(b, 17.3, 18, 29, 2, 5, 7)
        b.d.rounded_rectangle([round(34.6 * S), 6 * S, round(61.4 * S), 30 * S], round(1.6 * S), fill=b.p["m"])
        scales(b, lambda u, v: (36.5 + 23 * u, 7 + 22 * v))
    return b.image()
