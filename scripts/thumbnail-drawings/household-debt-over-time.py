"""Household debt over time (24 May 2019).

Shows: one house with three rising stacks of coins inside it, 4, 8 and 13 coins, for early 2016, 2017 and 2018.
Yellow: the coins, households that owe money.
Finding: "The percentage of households who have debt outstanding has increased from 12% of the population
in 2016 to 39% of the population in 2018." Table 1 gives 11.6, 23 and 38.8 per cent; at three points of a
hundred to a coin these round to 4, 8 and 13 coins.
Illustrative: a coin counts households, not money. The article has no figure for how much is owed.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/05/household-debt-over-time"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "A house holding three stacks of yellow coins that rise from four to eight to thirteen."
WORK = tl.CACHE / "household-debt-over-time"


# apex of the roof, half width at the eaves, eaves; body; inside (apex, left, right, eaves, floor); chimney;
# coins: width, gap, thickness, pitch
LAYOUT = {"square": (5, 28, 29, (9, 27, 46, 32), (11.6, 12, 52, 29.5, 56), (44, 9, 6, 16), (9.6, 2.8, 1.5, 2.05)),
          "wide": (1, 29, 14, (7, 12.8, 50, 22.2), (5.4, 10, 54, 15, 32.2), (46, 2.5, 5, 9), (10, 3, .98, 1.32))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    apex, half, eaves, body, inside, chimney, (w, gap, t, step) = LAYOUT[shape]
    top, L, R, T, B = inside
    b.box(*chimney, "m")
    b.poly([(32, apex), (32 + half, eaves), (32 - half, eaves)], "m")
    b.box(*body, "m")
    b.poly([(32, top), (R, T), (R, B), (L, B), (L, T)], "g")
    x0 = 32 - (3 * w + 2 * gap) / 2
    e = t / 1.5                                                        # the coin's edge and its dots follow its thickness
    for n, coins in enumerate((4, 8, 13)):
        for i in range(coins):
            x, y = x0 + n * (w + gap) + (.5 if i % 2 else 0) - .25, B - .6 * e - t - i * step
            b.box(x + .5, y, w - 1, t, "y"); b.box(x, y + .35 * e, w, t - .7 * e, "y")
            for k in range(3):
                b.box(x + w * (2 + k * 2.5) / 9.6, y + .45 * e, .7, t - .9 * e, "m")
    return b.image()
