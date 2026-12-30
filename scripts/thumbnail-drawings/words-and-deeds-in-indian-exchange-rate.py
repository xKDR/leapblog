"""Words and deeds in the Indian exchange rate (2026-05-19): a drawn idea.

Shows   Six counter windows, one for each exchange rate regime since 2000, in date order, all under
        the same notice. Each shutter is open as far as the rupee was free to move in that regime.
Yellow  The fifth shutter, almost closed: September 2023 to December 2024, when the rupee was all but
        fixed to the dollar without an announcement.
Finding "the Indian economy experienced six different exchange rate regimes without any changes in
        official statements, announcements, or rationale."

The openings are in proportion to the annualised volatility of the rupee against the dollar that the
article gives for each regime: 2.2, 4.1, 8.7, 5, 1.5 and 5 per cent, rounded to whole pixels (two
to the point in the square, three in the wide one). The counter and its notice are our image, not
something in the article; the notice stands for the official statements.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2026/05/words-and-deeds-in-indian-exchange-rate"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Six counter windows under identical notices, their shutters open by different amounts; "
       "the fifth shutter is yellow and almost closed.")

VOL = [2.2, 4.1, 8.7, 5.0, 1.5, 5.0]            # per cent a year, regimes 1 to 6


def window(a, x, y, w, tall, gap, notice, k):
    """A notice, and under it a window `tall` cells high whose shutter leaves `gap` cells open."""
    a.box(x, y, w, 5)
    for row, length in zip((1, 3), notice):
        a.box(x + (w - notice[0]) // 2, y + row, length, 1, "g")
    a.box(x, y + 6, w, tall)
    a.box(x + 1, y + 6, w - 2, tall - gap, k)
    for r in range(y + 8, y + 6 + tall - gap - 1, 3):
        a.box(x + 1, r, w - 2, 1, "g")
    a.box(x - 1, y + 7 + tall, w + 2, 1)


def draw(shape):
    mt = tl.drawing_tools()
    a = (mt.Pixel if shape == "square" else mt.Fine)(shape, PAPER)
    for i, vol in enumerate(VOL):
        k = "y" if i == 4 else "s"
        if shape == "square":                  # two rows of three
            window(a, 4 + (i % 3) * 20, 3 + (i // 3) * 30, 16, 18, round(vol * 2), (12, 8), k)
        else:                                  # one row of six, taller
            window(a, 3 + i * 13, 5, 9, 27, round(vol * 3), (7, 5), k)
    return a.image()
