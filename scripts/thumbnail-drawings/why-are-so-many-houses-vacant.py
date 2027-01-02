"""Why are so many houses vacant? (3 May 2017).

Shows   Three new blocks of flats at night. They have 48 windows between them and two are lit.
Yellow  The two lit windows, the only homes with someone in them.
Finding Indian cities are short of housing and yet have millions of empty homes. The article: "out of the 90
        million residential census units, 11 million units are vacant; that is about 12% of the total urban
        housing stock". The share drawn here is the article's most extreme case, in its table of centrally
        sponsored housing: in Delhi 26,228 of the 27,344 homes built, 95.9 per cent, stood empty in May 2016.
        Two lit windows in 48 are 4.2 per cent, against 4.1 per cent of homes lived in.
Illustrative: the buildings are invented. The picture does not show the national share, which is about one
home in eight. All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/05/why-are-so-many-houses-vacant"
PAPER = "black"
KIND = "drawn scene"
CREDIT = ""
ALT = "Three blocks of flats at night. All their windows are dark except two, which are lit in yellow."

# each block: x, columns, rows, window side, gap, wall, the lit window (column, row)
LAYOUT = {"square": dict(base=57, ground=(3, 58), blocks=(
              (5.4, 2, 5, 3.9, 1.9, "q", None), (45.1, 2, 5, 3.9, 1.9, "q", (1, 2)), (20.1, 4, 7, 4, 1.56, "s", (1, 2)))),
          "wide": dict(base=32.4, ground=(2.6, 58.8), blocks=(
              (4.1, 3, 4, 2.6, 1.2, "q", None), (47.3, 3, 4, 2.6, 1.2, "q", (1, 2)), (17.5, 6, 4, 3.2, 1.4, "s", (2, 1))))}


def block(b, x, base, cols, rows, n, gap, wall, lit, door):
    """A block of flats: windows n cells wide, each in two panes over a balcony, and a door."""
    sill = .55
    w, step = cols * n + (cols + 1) * gap, n * .92 + gap + sill
    h = rows * step + gap + door
    y = base - h
    b.box(x, y, w, h, wall)
    b.box(x + w / 2 - 2.6, y - 1.4, 5.2, 1.5, wall)
    b.box(x + w / 2 + 1.4, y - 3.9, .5, 2.6, wall)
    for r in range(rows):
        for c in range(cols):
            u, v = x + gap + c * (n + gap), y + gap + r * step
            b.box(u, v, n, n * .92, "y" if (c, r) == lit else "g")
            b.box(u + n / 2 - .17, v, .34, n * .92, wall)
            b.box(u - .4, v + n * .92, n + .8, sill, "s" if wall == "q" else "g")
    b.box(x + w / 2 - 1.5, base - door * .84, 3, door * .84, "g")


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    for x, cols, rows, n, gap, wall, lit in at["blocks"]:
        block(b, x, at["base"], cols, rows, n, gap, wall, lit, 4.6 if shape == "square" else 3.2)
    b.box(at["ground"][0], at["base"], at["ground"][1], .9 if shape == "square" else .7, "m")
    return b.image()
