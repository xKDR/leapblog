"""Resolving municipal distress in India (24 October 2021).

Shows   A city bond torn in two. A city hall is on one half, and what the city owes, with four coupons, is on the
        other. The wide picture pulls the two halves further apart.
Yellow  The half that the lenders hold.
Finding "the lack of clarity about municipal creditors' rights in the event of a default by a borrowing municipal
        body", the problem the article sets out.
Illustrative  The bond is drawn and copies no real one. The city hall stands for any city. The article does not
        say that any city has defaulted.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/10/resolving-municipal-distress-in-india"
PAPER = "blush"
KIND = "object"
CREDIT = ""
ALT = "A drawn city bond torn in two, with a city hall on one half and the lenders' half in yellow."
WORK = tl.CACHE / "resolving-municipal-distress-in-india"
S = tl.U * tl.SS


HALL = ["........mm........",
        ".......mmmm.......",
        "......mmmmmm......",
        "......mmggmm......",
        "......mgmggm......",
        "......mgmmgm......",
        "......mmggmm......",
        "......mmmmmm......",
        "mm....mmmmmm....mm",
        "mmmmmmmmmmmmmmmmmm",
        "mmmmmmmmmmmmmmmmmm",
        "mmggmmggmmggmmggmm",
        "mmggmmggmmggmmggmm",
        "mmmmmmmmmmmmmmmmmm",
        "mmggmmmmggmmmmggmm",
        "mmggmmmmggmmmmggmm",
        "mmmmmmmmggmmmmmmmm"]


def draw(shape):
    b = tl.Board(shape, PAPER)
    W, H = 46, 36                                                # the bond, in its own cells
    p = b.p
    # drawing pixels to a cell of the bond; where each half's sheet is centred, in the board's cells
    S, left, right = {"square": (50, (30.2, 33), (33.8, 31)), "wide": (40, (27, 18.6), (37, 17.4))}[shape]

    def sheet(paper):
        im = Image.new("RGB", (W * S, H * S), p["m"])
        d = ImageDraw.Draw(im)

        def box(x, y, w, h, k):
            d.rectangle([round(x * S), round(y * S), round((x + w) * S) - 1, round((y + h) * S) - 1], fill=p[k])
        box(1, 1, W - 2, H - 2, paper)
        box(2.2, 2.2, W - 4.4, H - 4.4, "m"); box(2.8, 2.8, W - 5.6, H - 5.6, paper)
        u = .95
        for j, row in enumerate(HALL):                           # the city, on its own half
            for i, ch in enumerate(row):
                if ch != ".":
                    box(4.6 + i * u, 5.9 + j * u, u + .02, u + .02, "m" if ch == "m" else paper)
        box(4.6, 25.2, 15, 1.1, "m"); box(4.6, 28.4, 11, 1.1, "m")
        box(28.5, 6, 13, 3.2, "m")                               # what it owes, and the coupons, on the other
        for y, w in ((11.6, 13), (14.4, 13), (17.2, 9)):
            box(41.5 - 13, y, w, 1.1, "m")
        for i in range(2):
            for j in range(2):
                x, y = 28.5 + i * 6.9, 21 + j * 5.2
                box(x, y, 6.1, 4.3, "m"); box(x + .7, y + .7, 4.7, 2.9, paper); box(x + 1.8, y + 1.75, 2.5, .8, "m")
        return im

    tear = [(26.5, -1), (24.6, 3.2), (26.4, 7), (24, 11), (26, 15), (23.4, 19), (25.4, 23), (22.8, 27), (24.6, 31), (22.6, 37)]
    for side, paper, turn, at in (("left", "q", 4, left), ("right", "y", -4, right)):
        m = Image.new("L", (W * S, H * S), 0)
        edge = tear + ([(-1, 37), (-1, -1)] if side == "left" else [(W + 1, 37), (W + 1, -1)])
        ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in edge], fill=255)
        im = sheet(paper)
        im.putalpha(m)
        im = im.rotate(turn, Image.BICUBIC, expand=True)
        b.im.paste(im, (round(at[0] * tl.U * tl.SS - im.width / 2), round(at[1] * tl.U * tl.SS - im.height / 2)), im)
    return b.image()
