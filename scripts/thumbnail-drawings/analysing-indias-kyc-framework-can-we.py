"""Thumbnail for "Analysing India's KYC framework: Can we do things better?" (2021-04-13).

Shows: a bank's vault from an old engraving, and three papers with a house on each: the three proofs of
address asked for before a customer gets in. They stand below the vault in the square and beside it in
the wide picture.

Yellow: the three houses. The article: "Indian regulators require customers to provide proof of multiple
addresses at the KYC stage - current, permanent, and residence."

The real picture: "Ocean National Bank vault door", an engraving by an unknown artist of the vault of the
Ocean National Bank in New York, from George W. Walling, Recollections of a New York Chief of Police, 1887.
Public domain, Wikimedia Commons. Cut out from its floor and caption and recoloured.
https://commons.wikimedia.org/wiki/File:Ocean_National_Bank_vault_door.png

Illustrative: the vault is in New York, where it was robbed in 1869; it is not in the article and stands for a
bank in general. The papers
are drawn and copy no real document.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/04/analysing-indias-kyc-framework-can-we"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The vault of the Ocean National Bank, New York. Engraving by an unknown artist, from George W. Walling, Recollections of a "
          "New York Chief of Police, 1887, public domain, via Wikimedia Commons, changed.")
ALT = "An old engraving of an open bank vault, with three papers in front of it, each bearing a yellow house."

WORK = tl.CACHE / "analysing-indias-kyc-framework-can-we"
S = tl.U * tl.SS
# the outline of the vault in the engraving, in 700ths of its width
VAULT = [(203, 24), (250, 24), (345, 8), (452, 72), (450, 165), (512, 186), (510, 208), (664, 198), (664, 438), (678, 440), (678, 462), (664, 464),
         (662, 702), (512, 664), (512, 700), (152, 756), (112, 750), (112, 680), (76, 678), (76, 236), (110, 236), (108, 142), (160, 122),
         (205, 82)]


def house(b, x, y, u):
    """A pixel house 11 units wide and 11 high, in units of u cells."""
    for i, w in enumerate((3, 5, 7, 9, 11)):
        b.box(x + (11 - w) / 2 * u, y + i * u, w * u, u * 1.01, "y")
    b.box(x + u, y + 5 * u, 9 * u, 6 * u, "y")
    b.box(x + 4 * u, y + 7 * u, 3 * u, 4 * u, "m")


def vault(b, cx, top, height):
    """The engraving of the bank's vault in two tones, without its floor and its caption."""
    im = tl.commons("File:Ocean National Bank vault door.png", WORK, 1280).convert("L")
    u = im.width / 700
    keep = Image.new("L", im.size, 0)
    ImageDraw.Draw(keep).polygon([(x * u, y * u) for x, y in VAULT], fill=255)
    im = Image.composite(im, Image.new("L", im.size, 255), keep).crop((round(74 * u), round(6 * u), round(680 * u), round(758 * u)))
    h = round(height * S); w = round(h * im.width / im.height)
    im = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(h / im.height * .8))
    ink = np.clip((.60 - np.asarray(im, np.float32) / 255) / .2, 0, 1)[..., None]
    x0, y0 = round(cx * S - w / 2), round(top * S)
    arr = np.asarray(b.im).copy()
    part = arr[y0:y0 + h, x0:x0 + w]
    part[:] = (part * (1 - ink) + np.array(b.p["m"]) * ink).astype(np.uint8)
    b.ground(arr)


def paper(b, x, y, w, h, u):
    """A sheet with a yellow house on it: one proof of address."""
    b.box(x, y, w, h)
    b.box(x + .8, y + .8, w - 1.6, h - 1.6, "g")
    house(b, x + (w - 11 * u) / 2, y + (h - 11 * u) / 2, u)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        vault(b, 32, 4.5, 40)
        for i in range(3):
            paper(b, 11.5 + i * 15, 47.5, 11, 12, .75)
    else:                                            # the vault at the end of the row, its open door toward the papers
        vault(b, 15, 2.5, 31)
        for i in range(3):
            paper(b, 29.6 + i * 11.1, 12.55, 10, 10.9, .68)
    return b.image()
