"""The size of personal bank credit in India (7 March 2017).

Shows   Fifty bank loans as fifty coins, drawn so that their faces are to scale. One huge coin with a factory
        on it is what banks lend to firms and others. It rests in a heap of 49 small coins (in the wide
        picture it stands beside them), each with a house on it, which are the loans to households.
Yellow  The 49 small coins: the households.
Finding Household loans are 98% of all bank loan accounts and a little under half of the money lent. The
        article: "In September, 2016, credit to the HH sector was Rs. 32.2 trillion, 44.3% of the total credit
        given by banks. In terms of number of loan accounts, HH sector accounts were 98% of the total
        accounts of the banking system."
To scale: 49 coins of 50 are 98% of the accounts. The faces of the 49 together are 44.3% of all the yellow
        and black area, and the huge coin is the other 55.7%. All households' coins are drawn at the average
        size, as is the other. The household sector here includes proprietors, partnerships and self-help
        groups, as the Reserve Bank counts it. All is drawn here, and no picture was fetched.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/03/the-size-of-personal-bank-credit-in"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("One huge black coin with a factory on it and a heap of forty-nine small yellow coins, each with a house on it.")

SHARE, COUNT = .443, 49                                                  # households: part of the money, loans out of 50


def factory(b, cx, cy, k, c):
    """A factory with a saw-tooth roof and a chimney, 20 k wide."""
    b.box(cx - 10 * k, cy + 1 * k, 20 * k, 7 * k, c)
    for i in range(3):
        x = cx + (-4 + i * 4.67) * k
        b.poly([(x, cy + 1.2 * k), (x, cy - 3.6 * k), (x + 4.67 * k, cy + 1.2 * k)], c)
    b.box(cx - 9 * k, cy - 8 * k, 3.6 * k, 10 * k, c)


def house(b, cx, cy, k):
    b.poly([(cx - k, cy - .1 * k), (cx, cy - k), (cx + k, cy - .1 * k)])
    b.box(cx - .7 * k, cy - .15 * k, 1.4 * k, .95 * k)


def heap(big, R, r, floor, left, right, lean):
    """Places for the small coins: rows from the floor up, clear of the big coin. With lean, the heap climbs to the right."""
    step, rise = r * 2.14, r * 1.9
    spots = []
    for j in range(16):
        x, y = right - r - (j % 2) * step / 2, floor - r - j * rise
        while x - r >= left - .01:
            if math.hypot(x - big[0], y - big[1]) >= R + r + .5:
                spots.append((j * rise - lean * x if lean else 1000 * j + abs(x - (left + right) / 2), x, y))
            x -= step
    return [(x, y) for _, x, y in sorted(spots)[:COUNT]]


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        R, floor, left, right, lean = 18, 57.4, 5, 59, .33
        big = (left + R, 7.4 + R)
    else:
        R, floor, left, right, lean = 13.2, 31.4, 31.3, 60, 0
        big = (4 + R, floor - R)
    r = R * (SHARE / (1 - SHARE) / COUNT) ** .5
    for x, y in heap(big, R, r, floor, left, right, lean):
        b.dot(x, y, r, "y")
        house(b, x, y + .06 * r, r * .6)
    b.dot(*big, R)
    b.dot(*big, R * .89, "g"); b.dot(*big, R * .845)
    factory(b, big[0], big[1], R * .052, "g")
    b.box(big[0] - R - 1, floor, right - big[0] + R + 2, .9)
    return b.image()
