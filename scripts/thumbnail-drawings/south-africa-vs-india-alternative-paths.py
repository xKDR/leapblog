"""Thumbnail for "South Africa vs. India: alternative paths to financial reforms" (2017-01-13).

Shows: a river from above, crossed in two ways. Above is one long bridge that stops short of the far
bank: South Africa wrote one complete law, and "almost a decade later, they are yet to adopt a final
law." Below is a line of stepping stones: India drew up a complete plan and carries it out "through
numerous small steps."

Yellow: seven stones, the seven steps that India had taken by then, as the article lists them: task
forces for new agencies, inflation targeting, the resolution corporation bill, the debt management cell, the
appointments committee, the merger of two regulators, and control of capital flows.

Illustrative: how much of the bridge is missing, and the two dotted stones that stand for steps still to
come. All is drawn here, and no picture was used.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/south-africa-vs-india-alternative-paths"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A river from above. A long black bridge stops before the far bank, and below it seven yellow stepping stones "
       "lead across, with two more only dotted.")

# banks: where the water begins and ends; bridge: top, height, where it stops; stones: middle, size, sway
LAYOUT = {"square": dict(banks=(9.5, 54.5), bridge=(12.5, 11.5, 41.6), stones=(45.4, 2.6, 2.9), flow=(17, 22.5, 28, 34, 39.5, 45.5)),
          "wide": dict(banks=(9.5, 54.5), bridge=(4.4, 8, 43.6), stones=(24.4, 2.45, 2.7), flow=(16, 22, 28, 34, 40, 46))}
STONE = [(1, 0), (.86, .55), (.35, .92), (-.3, .96), (-.88, .6), (-1, .02), (-.8, -.6), (-.25, -.95), (.45, -.9), (.9, -.5)]


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    smooth = tl.drawing_tools().smooth
    x0, x1 = L["banks"]
    wave = lambda x, a, f: [(x + a * math.sin(y * .17 + f) + .4 * a * math.sin(y * .41 + f), y) for y in range(-1, b.rows + 2)]
    b.box(0, 0, b.cols, b.rows, "s")
    left, right = wave(x0, .6, .4), wave(x1, .6, 2.2)
    for grow, c in ((1.0, "m"), (0, "g")):                               # the water between its banks
        b.poly([(x - grow, y) for x, y in left] + [(x + grow, y) for x, y in right[::-1]], c)
    for i, x in enumerate(L["flow"]):                                    # the current
        line = wave(x, .9, i * .9)
        for j in range(len(line) - 1):
            if (j + i * 5) % 11 < 7:
                b.line(line[j:j + 2], .42, "q")

    y, h, stop = L["bridge"]
    start, end = x0 - 4.5, x1 + 4.5
    b.box(start, y, stop - start, h)
    for v in (y + 1.1, y + h - 1.7):                                     # its railings
        b.box(start, v, stop - start, .6, "g")
    for i in range(1, int((stop - start) / 3.1) + 1):                    # its planks
        b.box(start + i * 3.1, y + 2.5, .35, h - 5, "s")
    t = .8
    n = round((end - stop) / 1.7)
    for i in range(1, n + 1):                                            # the part that is missing
        for v in (y, y + h - t):
            b.box(stop + (end - stop) * i / n - t, v, t, t)
    for i in range(1, round(h / 1.7)):
        b.box(end - t, y + (h - t) * i / round(h / 1.7), t, t)

    cy, r, sway = L["stones"]
    pitch = (x1 - x0 - 4.6) / 9
    for i in range(9):
        cx, sy = x0 + 2.3 + pitch * (i + .5), cy + sway * (-1) ** (i + 1)
        turn = i * 1.3
        c, s = math.cos(turn), math.sin(turn)
        edge = [(cx + r * 1.12 * (u * c - v * s), sy + r * (u * s + v * c)) for u, v in STONE]
        edge = smooth(edge + edge[:1], 8)
        if i < 7:
            b.line(list(edge), 1.1, "m")
            b.poly(list(edge), "y")
        else:
            b.ring(cx, sy, r, 11, .4, "m")
    return b.image()
