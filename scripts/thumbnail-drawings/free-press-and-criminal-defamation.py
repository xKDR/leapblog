"""Thumbnail for "Free press and criminal defamation: Inspiration from Africa" (2018-05-24).

Shows: an old newspaper hand press, from an engraving, with a chain that has broken open across it.

Yellow: the broken chain, the law that courts in Africa struck down. The article: "judges in African
countries have taken progressive steps to weed out a vicious colonial legacy to institutionalise free press".

The real picture: Payne and Sons' Albion hand press, engraving in the Encyclopaedia Britannica, 11th
edition, 1911, volume 22, page 352; artist not named. Public domain, Wikimedia Commons.
https://commons.wikimedia.org/wiki/File:EB1911_Printing_-_Payne_%26_Sons%27_Albion_Hand-press_(cropped).jpg

Illustrative: the press is British and stands for newspapers in general. The picture shows the release, and
not that India still treats defamation as a crime. The chain, the number of its links and where it breaks
are drawn and count nothing. A few stray shadow strokes of the engraving are painted out.
"""
import pathlib
import sys
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/05/free-press-and-criminal-defamation"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Payne and Sons' Albion hand press, engraving in the Encyclopaedia Britannica, 11th edition, 1911, artist not named, public domain, via Wikimedia Commons, changed."
ALT = 'An old printing press with a broken yellow chain hanging open on both sides of it.'

WORK = tl.CACHE / "free-press-and-criminal-defamation"
S = tl.U * tl.SS


def chain(b, pts, scale=1.0, pitch=4.5, half=2.1, w=1.5):
    """A yellow chain along a curve: links seen from the front and from the side in turn, with a pale edge. The last one is broken open."""
    pitch, half, w = pitch * scale, half * scale, w * scale
    P = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = int(d[-1] // pitch)
    n -= 1 - n % 2                                               # end on a link seen from the front
    at = lambda t: np.array([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])])
    front, side = [], []
    for i in range(n):
        p, q = at(i * pitch), at((i + 1) * pitch)
        u = (q - p) / np.hypot(*(q - p)); v = np.array([-u[1], u[0]])
        if i % 2:
            side.append([tuple(p - u * .5 * scale), tuple(q + u * .5 * scale)])
            continue
        p, q = p - u * 1.3 * scale, q + u * 1.3 * scale
        a, z = p + u * half, q - u * half
        th = np.radians(np.linspace(-90, 90, 40))
        end = [z + half * (math.cos(t) * u + math.sin(t) * v) for t in th]
        top = [a + half * (-math.cos(t) * u - math.sin(t) * v) for t in th]
        if i == n - 1:                                           # broken: its far end is open
            front.append([tuple(z + half * v)] + [tuple(r) for r in top] + [tuple(z - half * v + u * .3 * scale)])
        else:
            front.append([tuple(r) for r in end + top] + [tuple(end[0])])
    halo, ink = (Image.new("L", b.im.size, 0) for _ in range(2))

    def stroke(im, pts, w, v):
        q = ImageDraw.Draw(im)
        q.line([(x * S, y * S) for x, y in pts], fill=v, width=round(w * S), joint="curve")
        for x, y in pts:
            q.ellipse([(x - w / 2) * S, (y - w / 2) * S, (x + w / 2) * S, (y + w / 2) * S], fill=v)
    for l in front:
        stroke(ink, l, w, 255)
    for l in side:
        stroke(ink, l, w + .9 * scale, 0); stroke(ink, l, w, 255)
    for l in front + side:
        stroke(halo, l, w + 1.3 * scale, 255)
    for l in front:
        ImageDraw.Draw(halo).polygon([(x * S, y * S) for x, y in l], fill=255)
    b.im.paste(b.p["g"], (0, 0), halo); b.im.paste(b.p["y"], (0, 0), ink)
    b.d = ImageDraw.Draw(b.im)


def bez(p0, p1, p2):
    return [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)) for t in np.linspace(0, 1, 200)]


def draw(shape):
    b = tl.Board(shape, PAPER)
    im = tl.commons("File:EB1911 Printing - Payne & Sons' Albion Hand-press (cropped).jpg", WORK, None).convert("L")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 600, 92, 786], fill=255); d.rectangle([370, 740, 525, 786], fill=255)
    d.rectangle([525, 778, 786, 786], fill=255); d.rectangle([0, 0, 800, 8], fill=255)   # stray shadow strokes
    d.rectangle([310, 655, 430, 690], fill=255)
    im = im.crop((70, 0, 720, 786))
    h, top, blur = (2860, 170, 3) if shape == "square" else (1680, 70, 1.9)            # drawing pixels
    im = im.resize((round(im.width * h / im.height), h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
    ink = np.clip((.56 - np.asarray(im, np.float32) / 255) / .12 + .5, 0, 1)
    m = Image.fromarray((ink * 255).astype(np.uint8))
    b.im.paste(b.p["m"], (round(b.im.width / 2 - im.width / 2), top), m)
    b.d = ImageDraw.Draw(b.im)
    if shape == "square":
        chain(b, bez((-3, 20), (14, 31), (26, 44)))
        chain(b, bez((67, 20), (50, 31), (38, 44)))
    else:   # the same two halves, reaching out to the sides of the wider frame
        k = h / 2860
        join = 1.4 + (44 - 3.4) * k
        chain(b, bez((-3, 5), (12, 14), (32 - 6 * k, join)), .8)
        chain(b, bez((67, 5), (52, 14), (32 + 6 * k - 2.5, join)), .8)
    return b.image()
