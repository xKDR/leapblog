"""Improving legal transparency at the RBI: three central banks, each over what it makes public.

Shows     Two banks, the US Federal Reserve and the European Central Bank, stand over a full page. Under the third, the
          Reserve Bank of India, there is a short slip, and the rest of the page is only a dotted outline.
Yellow    The slip: the RBI's press release, the only part that is public.
Finding   The RBI "does not release its orders in the public domain. The RBI discloses only the sanctions and their
          revocation on regulated entities through press releases (PRs) on its website". The Fed "releases consent
          orders on its website", and the ECB "issues a publication with some additional details".
Illustrative: the size of the slip and the lines on the pages. The banks are signs, not their real buildings, and
          nothing in the picture names them.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/04/improving-legal-transparency-at-rbi"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Three identical central banks: under two of them is a full black page of text, and under the third only a short "
       "yellow slip with the rest of the page dotted in.")


def bank(b, cx, y, v=1.0):
    """A columned building, 14 wide and 17 high before its height is scaled by v."""
    x = cx - 7
    for j, half in enumerate((2, 5, 7)):
        b.box(cx - half, y + j * v, 2 * half, v)
    b.box(x, y + 3.5 * v, 14, 1.5 * v)
    cw = 12 / 7
    for i in range(4):
        b.box(x + 1 + 2 * i * cw, y + 6 * v, cw, 7.5 * v)
    b.box(x, y + 14 * v, 14, 1.5 * v)
    b.box(x - 1, y + 15.5 * v, 16, 1.5 * v)


def page(b, x, y, v=1.0):
    """A full page, 16 wide and 25 high before scaling, with a stepped corner, a heading and six lines."""
    b.box(x, y, 16, 25 * v)
    for i in range(4):
        b.box(x + 12 + i, y + i, 4 - i, 1, "g")
    b.box(x + 2.5, y + 4 * v, 6, 1.5 * v, "g")
    for j, n in enumerate((11, 11, 8, 11, 11, 6)):
        b.box(x + 2.5, y + (8 + j * 2.5) * v, n, v, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    sq = shape == "square"
    top, sheet, v, u = (8, 31, 1, 1) if sq else (2, 17, .74, .68)
    for i, cx in enumerate((12, 32, 52) if sq else (11, 32, 53)):
        bank(b, cx, top, v)
        x = cx - 8
        if i < 2:
            page(b, x, sheet, u)
        elif sq:
            b.path([(x, 40), (x, 55), (x + 15, 55), (x + 15, 40)], "m", 1, 2)
        else:
            for j in range(9):
                b.box(x + 15 * j / 8, 33)
            for j in range(4):
                b.box(x, 25 + 2 * j); b.box(x + 15, 25 + 2 * j)
        if i == 2:
            h = 8 if sq else 6
            b.box(x, sheet, 16, h, "y")
            b.box(x + 2.5, sheet + h / 4, 11, 1.2 if sq else 1)
            b.box(x + 2.5, sheet + h * .6, 7, 1.2 if sq else 1)
    return b.image()
