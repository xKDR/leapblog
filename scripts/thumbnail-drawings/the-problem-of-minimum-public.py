"""Thumbnail for "The problem of minimum public shareholding in public sector enterprises" (2020-11-18).

Shows: a real share certificate of 1853 with its last quarter cut off. That quarter is the public's. The
government's seal is on the large piece, and on most of the quarter too.

Yellow: the strip that is left for the real public. The sizes are those of the article's own example,
National Fertilizers Ltd.: "a public shareholding of 25.29%", of which 15.53 per cent is held by other
firms the government owns, so that "Public shareholding of National Fertilizers at 9.76% does not meet
the MPS threshold." The quarter is drawn as 25 per cent of the certificate and is divided 15.53 to 9.76.
The article's finding: "13 out of the 22 CPSEs failed to meet the MPS requirement as of March 2019."

The real picture: share certificate of the Oriental Bank Corporation, 1853, public domain, Wikimedia
Commons. Recoloured.
https://commons.wikimedia.org/wiki/File:Share_certificate_of_Oriental_Bank_Corporation.jpg

Illustrative: the certificate is a private bank's, not a state company's. The two seals are drawn, and
so is the domed building on them, which stands for the government and is no real one. The certificate's
own seal and an archive's pencil number are taken out, and the new seals cover some of the words.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/11/the-problem-of-minimum-public"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Share certificate of the Oriental Bank Corporation, 1853, public domain, via Wikimedia Commons, changed."
ALT = ("An old share certificate with its last quarter cut off, where a government seal covers most of that quarter too "
       "and only a yellow strip is left.")

WORK = tl.CACHE / "the-problem-of-minimum-public"
S = tl.U * tl.SS
PUBLIC, STATE = 25.29, 15.53                                   # per cent of National Fertilizers: called public, and the part other state firms hold


def building(b, cx, base, s, k, hole):
    """The sign for the government: a dome with a flag on a long building. s is its width."""
    u = s / 16
    b.box(cx - 8 * u, base - 1.4 * u, 16 * u, 1.4 * u, k)
    b.box(cx - 7 * u, base - 5.6 * u, 14 * u, 4.6 * u, k)
    b.box(cx - 3.6 * u, base - 7.4 * u, 7.2 * u, 2.2 * u, k)
    b.poly([(cx + 3 * u * math.cos(a), base - 7.3 * u - 3.4 * u * math.sin(a)) for a in [math.pi * i / 40 for i in range(41)]], k)
    b.box(cx - .35 * u, base - 14.4 * u, .7 * u, 4.4 * u, k)
    b.box(cx, base - 14.4 * u, 3.2 * u, 2 * u, k)
    for i in (-5.6, -3.2, 3.2, 5.6):
        b.box(cx + i * u - .55 * u, base - 4.4 * u, 1.1 * u, 2 * u, hole)
    b.box(cx - .9 * u, base - 4.4 * u, 1.8 * u, 3 * u, hole)


def seal(b, cx, cy, r):
    """A paper seal with the sign for the government."""
    n = 28
    b.poly([(cx + (r if i % 2 else r * .93) * math.cos(math.pi * i / n), cy + (r if i % 2 else r * .93) * math.sin(math.pi * i / n))
            for i in range(2 * n)], "m")
    b.dot(cx, cy, r * .8, "q")
    b.dot(cx, cy, r * .74)
    building(b, cx - r * .02, cy + r * .4, r * 1.06, "q", "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    im = tl.commons("File:Share certificate of Oriental Bank Corporation.jpg", WORK, 1280).crop((8, 20, 1280, 1082))
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    g[(a[..., 2] - a[..., 0] > .12)] = .8                      # its own blue seal goes
    yy, xx = np.mgrid[:g.shape[0], :g.shape[1]]
    g[(xx - 1052) ** 2 + (yy - 762) ** 2 < 164 ** 2] = .8
    g[:30, 1080:] = .8                                         # an archive's pencil number
    # its width, and how far the quarter is moved: a little, or further out to the right
    W, right, down = (51, 2.6, 2.6) if shape == "square" else (36.8, 13, 1.6)
    H = W * im.size[1] / im.size[0]
    big = Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).resize((round(W * S), round(H * S)), Image.LANCZOS)
    ink = np.clip((.66 - np.asarray(big, np.float32) / 255) / .2, 0, 1)[..., None]
    x0, y0 = (b.cols - W - right) / 2, (b.rows - H - down - 1) / 2

    def piece(u0, v0, u1, v1, dx, dy, k):                      # a part of it, in shares of its width and height
        c = np.asarray(b.p[k], np.float32) * (1 - ink) + np.asarray(b.p["m"], np.float32) * ink
        px = lambda u, n: round(u * n)
        part = c[px(v0, ink.shape[0]):px(v1, ink.shape[0]), px(u0, ink.shape[1]):px(u1, ink.shape[1])]
        b.im.paste(Image.fromarray(part.astype(np.uint8)), (round((x0 + u0 * W + dx) * S), round((y0 + v0 * H + dy) * S)))
    cut = .5 + .5 * STATE / PUBLIC
    piece(0, 0, 1, .5, 0, 0, "q")
    piece(0, .5, .5, 1, 0, 0, "q")
    piece(.5, .5, 1, cut, right, down, "q")
    piece(.5, cut, 1, 1, right, down + 1, "y")
    t = W / 51
    seal(b, x0 + .29 * W, y0 + .75 * H, 8.2 * t)
    seal(b, x0 + .75 * W + right, y0 + (.5 + cut) / 2 * H + down, 5.9 * t)
    return b.image()
