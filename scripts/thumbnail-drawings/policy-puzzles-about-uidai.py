"""Policy puzzles about UIDAI (23 March 2017).

Shows   A fingerprint cut into a jigsaw of nine pieces, for the nine questions that the article lists about
        UIDAI, the authority that gives every resident of India a number tied to fingerprints and eyes. One
        piece has come out and its place is a dotted hole.
Yellow  The loose piece: a question that is still open.
Finding Nine policy questions about UIDAI have been worked on, and the debate is not over. The article: "A
        great debate is taking place about UIDAI. We have worked on many aspects of the policy puzzles about
        UIDAI."
Count   The nine questions are the nine points marked with a dash in the article.
The real picture: "Fingerprint (PSF)", an ink drawing of a fingerprint from the archives of Pearson Scott
        Foresman, given to the Wikimedia Foundation, public domain, Wikimedia Commons. Its upper part is used
        and recoloured. https://commons.wikimedia.org/wiki/File:Fingerprint_(PSF).png
Illustrative: one loose piece of nine is a picture of an open question, not a count of them.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/03/policy-puzzles-about-uidai"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A drawing of a fingerprint, from the archives of Pearson Scott Foresman, public domain, "
          "via Wikimedia Commons, changed.")
ALT = "A fingerprint cut into a jigsaw of nine pieces. One piece, in yellow, has come out and left a dotted hole."

WORK = tl.CACHE / "policy-puzzles-about-uidai"
S = tl.U * tl.SS
DOWN = ((1, -1, 1), (-1, 1, -1))                                         # tabs on the level cuts: 1 points down, -1 up
ACROSS = ((1, -1), (-1, 1), (1, -1))                                     # tabs on the upright cuts: 1 points right, -1 left


def shape_of(row, col, n, pad):
    """The mask of one piece with sides of n pixels and room of `pad` all round for its tabs."""
    m = Image.new("L", (n + 2 * pad,) * 2, 0)
    d = ImageDraw.Draw(m)
    d.rectangle([pad, pad, pad + n, pad + n], fill=255)
    r, out = .185 * n, .125 * n

    def knob(cx, cy, dx, dy, way, mine):
        """The tab of a cut: `way` is where it points, `mine` is 1 if the piece lies on the side it points from."""
        x, y = cx + dx * out * way, cy + dy * out * way
        d.ellipse([x - r, y - r, x + r, y + r], fill=255 if way == mine else 0)

    half = pad + n / 2
    if row > 0:
        knob(half, pad, 0, 1, DOWN[row - 1][col], -1)
    if row < 2:
        knob(half, pad + n, 0, 1, DOWN[row][col], 1)
    if col > 0:
        knob(pad, half, 1, 0, ACROSS[row][col - 1], -1)
    if col < 2:
        knob(pad + n, half, 1, 0, ACROSS[row][col], 1)
    return m


def inside(m, by):
    """A mask drawn in by about `by` pixels, with its corners rounded."""
    return m.filter(ImageFilter.GaussianBlur(by * 1.3)).point(lambda v: 255 if v > 214 else 0)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        x0, y0, side, loose, at, turn = 4.5, 4.5, 46, (2, 2), (51.2, 51.2), -14
    else:
        x0, y0, side, loose, at, turn = 9, 3, 30, (2, 2), (49.6, 19.4), -14
    n = round(side * S / 3)
    pad = round(n * .36)
    im = tl.commons("File:Fingerprint (PSF).png", WORK, 1280)
    w = im.size[0]
    im = im.crop((round(-.03 * w), round(-.03 * w), round(1.02 * w), round(1.02 * w)))           # its upper, fuller part
    a = np.asarray(im).copy()
    lo = hi = round(.03 * w)                              # the crop runs past the picture: make that paper
    a[:hi] = 255; a[:, :lo] = 255; a[:, lo + w:] = 255
    g = tl.soft(tl.lum(Image.fromarray(a).resize((3 * n, 3 * n), Image.LANCZOS)), 5)
    ink = np.pad(g < .5, pad)
    for row in range(3):
        for col in range(3):
            y, x = row * n, col * n
            part = ink[y:y + n + 2 * pad, x:x + n + 2 * pad]
            away = (row, col) == loose
            tile = np.where(part[..., None], np.array(b.p["m"], np.uint8), np.array(b.p["y" if away else "q"], np.uint8)).astype(np.uint8)
            m = shape_of(row, col, n, pad)
            px, py = round(x0 * S) + x - pad, round(y0 * S) + y - pad
            if not away:
                b.im.paste(Image.fromarray(tile), (px, py), inside(m, .012 * n))
                continue
            edge = Image.new("L", m.size, 0)                             # the hole: dots along the outline of the piece
            e = np.asarray(inside(m, .025 * n))
            rim = np.argwhere((e > 0) & (np.asarray(Image.fromarray(e).filter(ImageFilter.MinFilter(3))) == 0))
            order, left = [rim[0]], rim[1:]
            while len(left):                                             # walk round the outline
                k = ((left - order[-1]) ** 2).sum(1).argmin()
                if ((left[k] - order[-1]) ** 2).sum() > 200:
                    break
                order.append(left[k]); left = np.delete(left, k, 0)
            dots, t = round(len(order) / (.1 * n)), .0235 * n
            d = ImageDraw.Draw(edge)
            for i in range(dots):
                v, u = order[int(i * len(order) / dots)]
                d.rectangle([u - t, v - t, u + t, v + t], fill=255)
            b.im.paste(b.p["m"], (px, py), edge)
            keep = (Image.fromarray(tile), inside(m, .012 * n))
    art, m = keep
    if shape == "wide":
        k = 1.3
        art, m = art.resize([round(v * k) for v in art.size], Image.LANCZOS), m.resize([round(v * k) for v in m.size], Image.LANCZOS)
    art, m = art.rotate(turn, Image.BICUBIC, fillcolor=b.p["y"]), m.rotate(turn, Image.BICUBIC)
    spot = (round(at[0] * S - art.size[0] / 2), round(at[1] * S - art.size[1] / 2))
    halo = m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: 255 if v > 40 else 0)
    b.im.paste(b.p["g"], spot, halo)
    b.im.paste(art, spot, m)
    return b.image()
