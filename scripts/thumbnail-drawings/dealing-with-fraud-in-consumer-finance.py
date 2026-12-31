"""Dealing with fraud in consumer finance: three who could bear the loss, and the coins stand on the customer.

Shows     The customer (a wallet), the payment company (a card machine) and the seller (a shop with its shutter
          down). The stack of coins stands on the wallet. Over the other two its place is only a dotted outline.
Yellow    The loss, which sits on the customer.
Finding   "We have three choices - leave it to the customer, hold the firm committing fraud to account, or place
          liability on" the intermediary, and "The Falcon case suggests that we are operating under the Option 1
          scenario", in which the loss is the customer's.
Illustrative: the number of coins (eight). Falcon was an online platform for bill discounting; the shop stands for
          any seller.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/08/dealing-with-fraud-in-consumer-finance"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A wallet, a card payment machine and a shuttered shop stand in a row: a tall stack of yellow coins rests on "
       "the wallet, and only empty dotted outlines stand over the other two.")


def coins(b, cx, base, n, w, h, gap, notch, k="y"):
    """A stack of n coins standing on `base`."""
    for i in range(n):
        y = base - h - i * (h + gap)
        b.box(cx - w / 2 + 1, y, w - 2, h, k)
        b.box(cx - w / 2, y + notch, w, h - 2 * notch, k)


def dotted(b, x, y, w, h, t=0.75, k="m"):
    """A dotted outline: something absent."""
    nx, ny = round(w / (2 * t)), round(h / (2 * t))
    for i in range(nx + 1):
        for yy in (y, y + h - t):
            b.box(x + (w - t) * i / nx, yy, t, t, k)
    for i in range(1, ny):
        for xx in (x, x + w - t):
            b.box(xx, y + (h - t) * i / ny, t, t, k)


def wallet(b, x, y, w, h):
    """A closed wallet: rounded pixel corners, a flap line and a clasp."""
    b.box(x + 1, y, w - 2, h); b.box(x, y + 1, w, h - 2)
    b.box(x + 1, y + h * .22, w - 1, max(.6, h * .06), "g")
    ch = h * .32
    b.box(x + w * .66, y + h * .45, w * .34 + .01, ch, "g")
    b.box(x + w * .72, y + h * .45 + ch * .28, ch * .44, ch * .44)


def terminal(b, x, y, u=1.0, v=1.0):
    """A card payment machine, 14 x 17 cells before scaling by u and v, with a slip of paper at its top."""
    box = lambda p, q, w, h, k="m": b.box(x + p * u, y + q * v, w * u, h * v, k)
    box(3, 0, 8, 3, "s")
    box(1, 2.5, 12, 14.5); box(0, 3.5, 14, 12.5)
    box(2, 5, 10, 3.5, "g")
    for r in range(3):
        for c in range(3):
            box(2.5 + c * 3.5, 10 + r * 2, 2, 1, "g")


def shop(b, x, y, w, h):
    """A shop front with its shutter down."""
    aw = w / 9
    b.box(x, y, w, h * .10)
    for i in range(9):
        b.box(x + i * aw, y + h * .10, aw, h * .16, "m" if i % 2 == 0 else "q")
    b.box(x + w * .04, y + h * .26, w * .07, h * .74)
    b.box(x + w * .89, y + h * .26, w * .07, h * .74)
    top, foot = y + h * .30, y + h
    b.box(x + w * .04, y + h * .26, w * .92, h * .05)
    m = max(4, round((foot - top) / (h * .11)))
    s = (foot - top) / m
    for i in range(m):
        b.box(x + w * .11, top + i * s, w * .78, s * .74, "s")


def draw(shape):
    b = tl.Board(shape, PAPER)
    xs = (12, 32, 52)
    if shape == "square":
        base = 55
        wallet(b, xs[0] - 8, base - 14, 16, 14)
        terminal(b, xs[1] - 7, base - 17)
        shop(b, xs[2] - 8, base - 16, 16, 16)
        b.box(3, base, 58, 1)
        coins(b, xs[0], base - 15.5, 8, 14, 3, .75, 1)
        for x in xs[1:]:
            dotted(b, x - 7, base - 15.5 - 29.25, 14, 26)
    else:                                       # the same row, lower and wider
        base = 33
        wallet(b, xs[0] - 8.5, base - 11, 17, 11)
        terminal(b, xs[1] - 7, base - 13, 1, 13 / 17)
        shop(b, xs[2] - 8.5, base - 12, 17, 12)
        b.box(2, base, 60, 1)
        coins(b, xs[0], base - 11.7, 8, 15, 1.96, .54, .48)
        for x in xs[1:]:
            dotted(b, x - 7.5, base - 11.7 - 19.46, 15, 17)
    return b.image()
