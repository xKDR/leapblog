"""Reassessment after the Finance Act, 2021.

Shows: a real page of the Indian Income-tax Act, 1922, with section 34, "Income
escaping assessment", the older form of the power to reopen that the article
studies in sections 147 to 153 of the 1961 Act. With it, ten squares.
Yellow: section 34, and eight of the ten squares: the reassessments that the
tribunal quashed in 2025, 80.64 per cent, rounded to eight in ten.

The finding, from the article's outcome table: "Quashed 72.79 80.64" (per cent of
136 assessment years in 2019 and of 217 in 2025).

Picture from: Wikimedia Commons, File:The Acts of the Indian Legislature and of
the Governor General for the year 1922.pdf, page 113 of the file (page 23 of the
Act), public domain. Fetched at 1920 pixels wide: thumblib.commons(..., page=113)
gives the same page but only 960 wide, so page() asks for the larger size itself.

Not in the article: it does not mention the 1922 Act. That section 34 is the
forerunner of section 147 is general knowledge, supported by the section's own
words, "has escaped assessment" and "may proceed to assess or re-assess".
The wide picture leaves out the page's side notes.
The section's last word, "accordingly", is on the page's next line and is left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/08/reassessment-after-finance-act-2021"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Section 34 of the Indian Income-tax Act, 1922, from The Acts of the Indian Legislature for the year 1922, "
          "Government of British India, 1923, public domain, via Wikimedia Commons.")
ALT = ("A page of the Indian Income-tax Act of 1922 with the section on income escaping assessment in yellow, "
       "and ten squares, eight of them yellow.")

WORK = thumblib.CACHE / "reassessment-after-finance-act-2021"
FILE = "File:The Acts of the Indian Legislature and of the Governor General for the year 1922.pdf"
LEFT, TOP, RIGHT, END = 500, 1789, 1455, 2266                     # section 34 on the page, in its pixels


def page():
    f = WORK / "sources" / "acts-1922-page-113.jpg"
    if not f.exists():
        url = thumblib.commons_info(FILE, 1920, page=113)["get"].replace("page113-960px-", "page113-1920px-")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(thumblib._get(url))
    im = Image.open(f).convert("L")
    assert im.width == 1920, "the positions below are for the page at 1920 pixels wide"
    return im


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, wide = b.p, shape == "wide"
    w, h = b.im.size
    cell = thumblib.U * thumblib.SS
    if wide:                                                      # section 34 is 47 cells wide, its foot 3 from the edge
        k = 47 / (RIGHT - LEFT)
        ox, oy = LEFT - 3 / k, END - 33 / k
    else:
        k = 64 / 1200
        ox, oy = 400, 1264
    at = lambda x, y: ((x - ox) * k, (y - oy) * k)
    cut = page().transform((w, h), Image.AFFINE, (1 / k / cell, 0, ox, 0, 1 / k / cell, oy), Image.BICUBIC) if wide else \
        page().crop((400, 1264, 1600, 2464)).resize((w, h), Image.LANCZOS)
    ink = thumblib.soft(1 - np.asarray(cut, np.float32) / 255, 3 if not wide else 2.2)
    ink = np.clip((ink - 0.25) / 0.4, 0, 1)
    (x0, top), (x1, end) = at(LEFT, TOP), at(RIGHT, END)
    ink[:, :int(at(460, 0)[0] * cell)] = 0                        # the scan's margin holds only specks
    ink[int(end * cell):] = 0                                     # the catchword and page number below
    if wide:
        ink[:, int(at(1449, 0)[0] * cell):] = 0                   # the squares stand where the side notes were
        ink[:int(at(0, 1645)[1] * cell)] = 0                      # start at a paragraph, not at half a line
    base = np.zeros(ink.shape + (3,), np.float32)
    base[:] = p["g"]
    tone = np.zeros_like(base)
    tone[:] = p["s"]
    sel = np.s_[int(top * cell):int(end * cell), int(x0 * cell):int(x1 * cell)]
    base[sel] = p["y"]
    tone[sel] = p["m"]
    b.ground((base * (1 - ink[..., None]) + tone * ink[..., None]).astype(np.uint8))
    if wide:                                                      # two columns of five, as tall as the section
        gap = 1
        s = (end - top - 4 * gap) / 5
        for i in range(10):
            b.box(61 - 2 * s - gap + i % 2 * (s + gap), top + i // 2 * (s + gap), s, s, "y" if i < 8 else "m")
    else:
        for i in range(10):
            b.box(x0 + i * (x1 - x0 - 4) / 9, 57, 4, 4, "y" if i < 8 else "m")
    return b.image()
