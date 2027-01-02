"""From commercial wisdom to judicial discretion (December 2017).

Shows   A pile of ticked ballots that stops one short of the line it had to reach, and a gavel that comes down all the
        same.
Yellow  The votes cast for the plan: 8 of 12.
Finding A tribunal approved a rescue plan for a failed steel firm although too few of its creditors had voted
        for it: the plan "was supported by financial creditors who had 66.67% of the voting power", when the
        law asks for "not less than seventy five per cent".
Numbers Each ballot is a twelfth of the voting power. 8 of 12 is 66.67 per cent; the line stands at 9 of 12,
        which is 75 per cent. The ninth ballot, which was missing, is only dotted.
All is drawn here, and no picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/12/commercial-wisdom-to-judicial"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A pile of eight yellow ballots, each ticked, with a ninth only dotted, one short of a black line above it. Beside the "
       "pile a judge's gavel comes down on its block.")

# votes   left and foot of the pile, width and height of a ballot, gap
# gavel   centre of the head, size, turn in degrees; block: left, width, height
# line    left and right end of the line and of the floor
LAYOUT = {"square": dict(votes=(5.5, 57.6, 23, 4.2, 1), gavel=(41.6, 38, 1.14, -36), block=(39.2, 17, 3), line=(4, 60)),
          "wide": dict(votes=(7, 32.4, 22, 2.2, .7), gavel=(42.4, 19.2, .76, -36), block=(40.9, 11.4, 2), line=(4, 60))}


def gavel(b, cx, cy, k, turn):
    """Seen from the side: the head at cx, cy and the handle to the right."""
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))

    def part(pts, colour="m"):
        b.poly([(cx + k * (x * c - y * s), cy + k * (x * s + y * c)) for x, y in pts], colour)

    def bar(x, y, w, h, colour="m"):
        part([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], colour)

    part([(3, -.8), (8, -.8), (14, -1.3), (16.8, -1.3), (17.8, -.6), (17.8, .6), (16.8, 1.3), (14, 1.3), (8, .8), (3, .8)])
    bar(6.4, -1.3, 1.2, 2.6)
    for y in (-9.4, 6.2):
        bar(-4.6, y, 9.2, 3.2)
    part([(-4.1, -5.6), (4.1, -5.6), (4.6, -2), (4.6, 2), (4.1, 5.6), (-4.1, 5.6), (-4.6, 2), (-4.6, -2)])
    for y in (-3.4, 2.4):
        bar(-4.5, y, 9, 1, "s")


def draw(shape):
    b, l = thumblib.Board(shape, PAPER), LAYOUT[shape]
    x, foot, w, h, gap = l["votes"]
    x0, x1 = l["line"]
    for i in range(9):
        y = foot - gap - h - i * (h + gap)
        if i < 8:
            b.box(x, y, w, h, "y")
            b.box(x + h * .3, y + h * .2, h * .6, h * .6, "g")                # a ballot, ticked
            b.line([(x + h * .42, y + h * .5), (x + h * .55, y + h * .65), (x + h * .8, y + h * .32)], h * .1)
            b.box(x + h * 1.3, y + h * .42, w - h * 1.75, h * .16)
            continue
        t = .5
        for u in np.linspace(0, w - t, round(w / 1.25)):                     # the vote that was missing
            b.box(x + u, y, t, t); b.box(x + u, y + h - t, t, t)
        for v in np.linspace(0, h - t, max(3, round(h / 1.1)))[1:-1]:
            b.box(x, y + v, t, t); b.box(x + w - t, y + v, t, t)
    top = y - gap
    b.box(x0, top - .8, x1 - x0, .8)
    b.box(x0, foot, x1 - x0, .8)
    bx, bw, bh = l["block"]
    b.box(bx, foot - bh, bw, bh + .1); b.box(bx + 1.2, foot - bh - .9, bw - 2.4, 1)
    gavel(b, *l["gavel"])
    return b.image()
