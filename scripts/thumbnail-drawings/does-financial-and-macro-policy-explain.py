"""Does financial and macro policy explain household investment in gold? (24 January 2022).

Shows   A household's safe, standing open. It holds five gold bars and three share certificates.
Yellow  The gold: five things in eight, or 62.5 per cent.
Finding "The global minimum variance portfolio which only includes gold and NIFTY suggests a 63% weight to gold for
        target annual return of about 13%." Gold was a sensible thing for an Indian household to hold.
Note    The 63 per cent is for a mix of gold and Indian shares only. With shares of the S&P 500 added the article gives
        46.5 per cent. 63 is rounded here to five in eight.
Illustrative  The safe, its size, and the small price charts on the certificates, which are not data. Most families
        hold jewellery, not bars.
Wide    The five bars stand in one row, where the square has them in two.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/01/does-financial-and-macro-policy-explain"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "An open safe with three share certificates on its shelf and five yellow gold bars below them."

S = tl.U * tl.SS


def bar(b, x, y, w, h):
    """A gold bar seen from its end, with its stamp."""
    b.poly([(x + 1.5, y), (x + w - 1.5, y), (x + w, y + h), (x, y + h)], "y")
    b.box(x + w / 2 - 1.5, y + h / 2 - .35, 3, .8, "m")


def share(b, x, y, k, w=9, h=10.5):
    """A share certificate: a paper with a small price chart."""
    b.box(x, y, w, h, "g")
    b.box(x + 1.2, y + 1.3, w - 2.4, 1, "m")
    for i, (t, n) in enumerate((((4.6, 3), (3.8, 2.6), (5, 2.2), (3.5, 3.4)), ((3.6, 3), (4.8, 2.4), (4.2, 3.2), (5.2, 2.6)),
                                ((5, 2.6), (4.2, 3), (3.6, 2.4), (4.4, 3)))[k]):
        cx = x + 1.75 + i * 1.83
        b.box(cx - .15, y + t - .8, .3, n + 1.6, "m"); b.box(cx - .6, y + t, 1.2, n, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    square = shape == "square"
    x, y, w, h = (20, 9, 37.5, 43) if square else (15.5, 3.9, 46, 27.5)
    foot = 3 if square else 2.2
    b.box(x + 3, y + h, 5, foot, "m"); b.box(x + w - 8, y + h, 5, foot, "m")
    b.box(x, y, w, h, "m")
    b.box(x + 2.4, y + 2.4, w - 4.8, h - 4.8, "s")
    mid, floor = x + w / 2, y + h - 2.4
    shelf = y + 17.4 if square else y + 14
    b.box(x + 2.4, shelf, w - 4.8, 1.4, "m")
    if square:
        for i in range(3):
            share(b, mid - 15 + i * 10.5, shelf - 10.5, i)
        for i in range(3):
            bar(b, mid - 15.2 + i * 10.5, floor - 7.2, 9.4, 7.2)
        for i in range(2):
            bar(b, mid - 9.95 + i * 10.5, floor - 15, 9.4, 7.2)
        # the door, swung open to the left
        b.poly([(x - .6, y), (x - .6, y + h), (7, y + h + 4), (7, y - 3.4)], "m")
        b.poly([(x - 2.4, y + 3), (x - 2.4, y + h - 2.6), (9, y + h + .6), (9, y + .2)], "q")
        dx, cy = 13.2, y + h / 2
    else:
        for i in range(3):
            share(b, mid - 4.5 + (i - 1) * 13.4, shelf - 10.5, i)
        for i in range(5):
            bar(b, mid - 3.75 + (i - 2) * 8.1, floor - 6, 7.5, 6)
        b.poly([(x - .6, y), (x - .6, y + h), (2.5, y + h + 2.9), (2.5, y - 2.3)], "m")
        b.poly([(x - 2.4, y + 2.9), (x - 2.4, y + h - 2.5), (4.5, y + h), (4.5, y + .6)], "q")
        dx, cy = 8.7, y + h / 2 + .9
    b.d.ellipse([(dx - 1.9) * S, (cy - 9.2) * S, (dx + 1.9) * S, (cy - 4.2) * S], fill=b.p["m"])      # the dial and the handle
    b.box(dx - .9, cy - .6, 1.8, 7, "m")
    return b.image()
