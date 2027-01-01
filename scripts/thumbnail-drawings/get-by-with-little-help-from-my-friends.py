"""Thumbnail for "Get by with a little help from my friends (and shopkeepers): Household borrowing in
response to Covid 19" (2020-11-16).

Shows: a neighbourhood shop, open, with its account book on the counter, and next to it a bank with its
shutter down. The squares below count twenty households with loans: eleven owe a shop, four owe a bank.

Yellow: the open shop, and the eleven households that owe it money. The article: "In difficult times, it
was not banks, money lenders, and employers that mattered. It was friends and family, and the
neighbourhood shops."

The counts: the article gives rural and urban shares for May to August 2020, 57.6 and 49.8 per cent for
shops and 21.9 and 15.3 for banks, and the number of borrowing households, 99.6 and 42.0 million.
Together that is 55 per cent for shops and 20 for banks, our sum and not the article's, or 11.1 and 4.0
of every twenty. A household may borrow from more than one source.

Illustrative: no bank shut its doors in the article. The shutter stands for fewer households borrowing
from banks, 26.6 to 21.9 per cent in villages and 25.6 to 15.3 in cities. Friends and family, 23 per
cent, are not drawn.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/11/get-by-with-little-help-from-my-friends"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = "An open neighbourhood shop, lit yellow with eleven yellow squares below it, beside a shuttered bank with four black squares."


def jar(b, x, base, w, h, k="m"):
    b.box(x, base - h + 1.5, w, h - 1.5, k)
    b.box(x + .4, base - h, w - .8, 1, k)


def book(b, x, c):
    """The open account book, 12.4 wide, standing on the counter at height c."""
    b.poly([(x, c), (x + 1.8, c - 4), (x + 6.2, c - 3), (x + 10.6, c - 4), (x + 12.4, c), (x + 6.2, c)], "m")
    b.poly([(x + 1.6, c - .9), (x + 2.5, c - 3), (x + 5.8, c - 2.2), (x + 5.8, c - .9)], "g")
    b.poly([(x + 10.8, c - .9), (x + 9.9, c - 3), (x + 6.6, c - 2.2), (x + 6.6, c - .9)], "g")


def padlock(b, px, py):
    b.box(px - 4, py - 5.6, 8, 12.4, "g")
    b.frame(px - 2.1, py - 4.6, 4.2, 5, "m", 1)
    b.box(px - 3, py - .8, 6, 6.6)
    b.box(px - .6, py + 1, 1.2, 2.8, "g")


def draw(shape):
    b = tl.Board(shape, PAPER)
    sq = shape == "square"
    # the shop, open. Heights are counted from its top: awning, shelf, counter.
    if sq:
        base, x, w, top = 51, 5.5, 31, 16
        awning, shelf, c, crate = 7.2, 17.2, 26.6, 3.6
        goods = ((4.4, 3, 5), (8.7, 3, 5), (13, 4, 3.6), (18.3, 3, 5), (22.6, 3, 5))
        tins, tall, open_book, step = (4.6, 8.9), 5.4, 15, 4.2
    else:                                                  # lower and broader
        base, x, w, top = 30, 4, 35, 4.2
        awning, shelf, c, crate = 4.9, 13.2, 19.6, 2.8
        goods = ((4.9, 3, 4.2), (10.2, 3, 4.2), (15.5, 4, 3.2), (21.8, 3, 4.2), (27.1, 3, 4.2))
        tins, tall, open_book, step = (4.9, 10.2), 4.4, 17.9, 4.86
    b.box(x + 1, top, w - 2, base - top)
    b.box(x + 3, top + awning + .8, w - 6, c - awning - .8, "y")
    n = 9
    a = w / n
    for i in range(n):
        k = "m" if i % 2 == 0 else "q"
        b.box(x + i * a, top - .2, a, awning, k)
        b.dot(x + (i + .5) * a, top + awning - .2, a / 2, k)
    b.box(x, top - 1.8, w, 1.8)
    b.box(x + 3, top + shelf, w - 6, .8)
    for dx, jw, jh in goods:
        jar(b, x + dx, top + shelf, jw, jh)
    for dx in tins:
        jar(b, x + dx, top + c, 3, tall)
    book(b, x + open_book, top + c)
    b.box(x - .2, top + c, w + .4, 1.6)
    for i in range(6):
        b.box(x + 3.4 + i * step, top + c + (3.2 if sq else 2.9), step - 1, crate, "s")
    # the bank, shut
    if sq:
        x, w, top, note, down, lock = 41, 17.5, 11, 6.6, 13.4, 27
    else:
        x, w, top, note, down, lock = 43.4, 16.2, 2.4, 5.6, 10.4, 18.6
    b.box(x, top, w, base - top)
    b.box(x - .8, top - (1.4 if sq else .9), w + 1.6, 1.8)
    i = 3.4 if sq else 3
    b.box(x + 2.6, top + i, w - 5.2, note, "g")            # a banknote for its sign
    b.box(x + 3.4, top + i + .8, w - 6.8, note - 1.6)
    b.dot(x + w / 2, top + i + note / 2, 1.7 if sq else 1.5, "g")
    b.box(x + 2.6, top + down, w - 5.2, base - top - down, "s")
    y = top + down + 1.6
    while y < base - 1:
        b.box(x + 2.6, y, w - 5.2, .55)
        y += 2.1
    padlock(b, x + w / 2, top + lock)
    # the ground, and the twenty households
    if sq:
        b.box(4, base, 56, 1)
        row, pitch, left, far = base + 3.4, 2.84, 5.9, 44.4
    else:
        b.box(3, base, 58, 1)
        row, pitch, left, far = base + 2.8, 3.2, 4.6, 45.8
    for i in range(11):
        b.box(left + i * pitch, row, 1.8, 1.8, "y")
    for i in range(4):
        b.box(far + i * pitch, row, 1.8, 1.8, "m")
    return b.image()
