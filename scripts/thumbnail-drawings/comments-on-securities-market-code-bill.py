"""Comments on the Securities Market Code Bill, 2025.

Shows the plan of a building, from above, with one door. It should have four rooms, one for each power:
define the offence (a document), investigate it (a magnifying glass), judge it (a court) and punish it (a
lock). The walls between them are only dotted. Yellow: the floor, one room because the walls are missing.

Finding: the Bill leaves four powers with one regulator, SEBI. "The same regulator is empowered to define
the scope of violations and offences, investigate them, enforce them, adjudicate upon them, and impose
sanctions for their violations, all under regulations of its own design."

Counted: four is how the authors' abstract puts it (define, investigate, judge, set the sanction). The
sentence above also lists enforcing, and the article groups the powers into three functions:
legislative, executive and adjudicatory. Illustrative: the building is not SEBI's office, and the
sizes and the number of dots mean nothing. Drawn throughout; no picture was used.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/04/comments-on-securities-market-code-bill"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("The plan of a building whose four rooms, marked with a document, a magnifying glass, a court and a lock, "
       "are one yellow floor because the walls between them are only dotted.")

ICONS = {
    "rule": ("XXXXXXXXX...", "XXXXXXXXXX..", "XX.....XXXX.", "XX......XXX.", "XX.XXXX..XX.", "XX.......XX.",
             "XX.XXXXX.XX.", "XX.......XX.", "XX.XXXXX.XX.", "XX.......XX.", "XXXXXXXXXXX.", "XXXXXXXXXXX."),
    "search": ("..XXXXX.....", ".XXXXXXX....", "XXX...XXX...", "XX.....XX...", "XX.....XX...", "XX.....XX...",
               "XXX...XXX...", ".XXXXXXXX...", "..XXXXXXXX..", ".......XXXX.", "........XXXX", ".........XX."),
    "judge": (".....XX.....", "...XXXXXX...", ".XXXXXXXXXX.", "XXXXXXXXXXXX", "............", ".XX..XX..XX.",
              ".XX..XX..XX.", ".XX..XX..XX.", ".XX..XX..XX.", "............", "XXXXXXXXXXXX", "XXXXXXXXXXXX"),
    "lock": ("...XXXXXX...", "..XXXXXXXX..", "..XX....XX..", "..XX....XX..", "..XX....XX..", ".XXXXXXXXXX.",
             ".XXXXXXXXXX.", ".XXXX..XXXX.", ".XXXX..XXXX.", ".XXXXXXXXXX.", ".XXXXXXXXXX.", ".XXXXXXXXXX."),
}


def icon(b, name, x, y, u=1):
    for j, row in enumerate(ICONS[name]):
        for i, ch in enumerate(row):
            if ch == "X":
                b.box(x + i * u, y + j * u, u, u)


def square(b):
    b.box(5, 5, 54, 54)
    b.box(8, 8, 48, 48, "y")
    b.box(28, 56, 8, 3, "g")                              # the one door
    for i in range(11):                                   # walls that are missing
        t = 11 + i * 4
        b.box(31, t, 2, 2); b.box(t, 31, 2, 2)
    for name, x, y in (("rule", 13.5, 13.5), ("search", 38.5, 13.5), ("lock", 13.5, 38.5), ("judge", 38.5, 38.5)):
        icon(b, name, x, y)


def wide(b):
    """The four rooms in a row, so three missing walls."""
    b.box(2, 3, 60, 30)
    b.box(5, 6, 54, 24, "y")
    b.box(28, 30, 8, 3, "g")
    for x in (17, 31, 45):
        for i in range(5):
            b.box(x, 9 + i * 4, 2, 2)
    for name, mid in (("rule", 11.4), ("search", 25), ("judge", 39), ("lock", 53)):
        icon(b, name, mid - 4.56, 13.44, .76)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (square if shape == "square" else wide)(b)
    return b.image()
