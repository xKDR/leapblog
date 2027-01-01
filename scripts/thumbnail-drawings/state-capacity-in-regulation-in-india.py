"""State capacity in regulation in India, 2018 (1 January 2019).

Shows   A public office being built. A crane lowers the sixth floor onto five.
Yellow  The six floors, one for each dated step in the article.
Finding The article lists steps of 2018 towards better regulators by date: 29 January, 17 July, 18 September,
        30 September, 10 October and 22 October ("... IBBI released a regulation on the regulation-making process").
Limits  A drawn idea: the building and crane stand for capacity being built. Two of the six items are research and
        not acts of the state. The article also notes the year's privacy debate, which is not counted.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/01/state-capacity-in-regulation-in-india"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A crane lowers a sixth yellow floor onto a building of five floors."


def draw(shape):
    b = tl.Board(shape, PAPER)
    sq = shape == "square"
    # ground; building's left and width; floor height; tower's left; jib's height and ends; the lifted floor's top
    base, x, w, h, tx, jy, l, r, top = (57, 8, 30, 6, 46, 10, 6, 60, 19) if sq else (33, 11, 27, 3.6, 47, 3, 5, 61, 10.4)
    b.box(*((4, base, 56, 1.4) if sq else (3, base, 58, 1.2)), "m")
    wy, wh, ww = (1.2, 2.9, 3) if sq else (.7, 1.9, 2.7)

    def floor(y):
        b.box(x, y, w, h - .7, "y")
        for i in range(5):
            b.box(x + (w - 5 * ww - 4 * 2.5 * w / 30) / 2 + i * (ww + 2.5 * w / 30), y + wy, ww, wh, "m")
    for i in range(5):
        floor(base - h * (i + 1) + .7 - .7)
    door = (6, 5) if sq else (5.4, 3.1)
    b.box(x + w / 2 - door[0] / 2, base - door[1], *door, "m")
    b.box(tx, jy, .9, base - jy); b.box(tx + 5.1, jy, .9, base - jy)
    n = 10 if sq else 7
    st = (base - jy - 3) / n
    for i in range(n):
        y = jy + 3 + i * st
        b.box(tx, y, 6, .7)
        a, c = (tx + .5, tx + 5.5) if i % 2 else (tx + 5.5, tx + .5)
        b.line([(a, y + .35), (c, y + st + .35)], .6)
    b.box(tx - 2, base - 2, 10, 2)
    b.box(l, jy, r - l, .9); b.box(l, jy + 3.1, r - l, .9)
    n = 18
    for i in range(n):
        a, c = (jy + .5, jy + 3.5) if i % 2 else (jy + 3.5, jy + .5)
        b.line([(l + .3 + i * (r - l - .6) / n, a), (l + .3 + (i + 1) * (r - l - .6) / n, c)], .5)
    b.box(r - 5, jy + 4, 5, 5 if sq else 3.6)                # counterweight
    b.poly([(tx, jy), (tx + 3, jy - (5 if sq else 3)), (tx + 6, jy)])
    cx = x + w / 2
    b.box(cx - 2, jy + 4, 4, 1.2); b.box(cx - .3, jy + 5, .6, 2 if sq else .8)
    hook = jy + (6.4 if sq else 5)
    b.line([(cx, hook), (x + 2, top)], .5); b.line([(cx, hook), (x + w - 2, top)], .5)
    floor(top)
    return b.image()
