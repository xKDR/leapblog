"""Who is "innovative"? Unpacking the process of tax exemption grants to startups (2024-09-19)

Shows: two identical forms with the same four tests. The first, for registering as a startup, is
passed in full. On the second, for the tax exemption, one test is failed.
Yellow: the failed test. It is the second of the four in the article's Table 4, the date on which
the firm was incorporated.
Finding: the two bodies apply the same tests and reach different answers. "However, startups are
being granted recognition by the DPIIT but are being rejected for the tax exemption on the very same
criteria by the IMB." The date of incorporation is behind 366 of the 715 refusals, 51.2% (Table 5).

Illustrative: the forms are not copies of real ones. The board refused about a third of the
applications the article studies, not most of them.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/09/who-is-innovative-unpacking-process-of"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Two identical forms side by side, each with the same four tests: the first has four ticks, and on the second "
       "one test is crossed out in a yellow band.")

TICK = ("......#", ".....##", "#...##.", "##.##..", ".###...", "..#....")
CROSS = ("##...##", "###.###", ".#####.", "..###..", ".#####.", "###.###", "##...##")


def sprite(b, x, y, rows, k="m", u=1):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                b.box(x + i * u, y + j * u, u, u, k)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        for s, x in enumerate((4, 34)):
            y, w, h = 9, 26, 46
            b.box(x, y, w, h, "m")
            b.box(x + 1, y + 1, w - 2, h - 2, "q")
            b.box(x + 3, y + 3, 12, 3); b.box(x + 19, y + 3, 4, 4, "s")
            for i in range(4):
                v = y + 11 + i * 8.5
                bad = s and i == 1
                if bad:
                    b.box(x - 1.5, v - 1.5, w + 3, 9, "y")
                    sprite(b, x + 3, v - .5, CROSS)
                else:
                    sprite(b, x + 3, v, TICK)
                b.box(x + 12, v + 1, 11, 1.5, "m" if bad else "s"); b.box(x + 12, v + 3.75, 7, 1.5, "m" if bad else "s")
    else:
        u = 0.72                                              # the side of a pixel in the marks
        for s, x in enumerate((3.5, 33.5)):
            y, w, h = 2, 27, 32
            b.box(x, y, w, h, "m")
            b.box(x + .9, y + .9, w - 1.8, h - 1.8, "q")
            b.box(x + 3, y + 2.6, 13, 2.4); b.box(x + 21, y + 2.6, 3, 3, "s")
            for i in range(4):
                v = y + 8 + i * 5.8
                bad = s and i == 1
                if bad:
                    b.box(x - 1.5, v - .95, w + 3, 6.22, "y")
                    sprite(b, x + 3, v - u / 2, CROSS, "m", u)
                else:
                    sprite(b, x + 3, v, TICK, "m", u)
                b.box(x + 10.5, v + .5, 13.5, 1.2, "m" if bad else "s"); b.box(x + 10.5, v + 2.7, 8.5, 1.2, "m" if bad else "s")
    return b.image()
