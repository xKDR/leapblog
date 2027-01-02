"""Thumbnail for "How would demonetisation have shaped up under an improved RBI board?" (2017-01-25).

Shows: a board table seen from above with its 21 chairs, and a banknote crossed out in the middle of it.
Eleven chairs are only dotted: those seats were vacant. Four are yellow, four are black, and two are in
the middle shade: those two members were appointed but did not attend.

Yellow: the four members who could vote when the board recommended the end of the old notes on
8 November 2016. The article: "out of the maximum sanctioned strength of 21, 11 seats were vacant ...
Out of the 10 appointed members, 8 members attended the meetings, and only 4 of them could vote."

Illustrative: who sits where, and the shape of the table. The note is invented and copies no real one.
All is drawn here, and no picture was fetched.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/how-would-demonetisation-have-shaped-up"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A board table from above with a crossed-out banknote on it and 21 chairs around it: eleven are only dotted "
       "outlines, four are yellow and the others are dark or grey.")

# clockwise from the head of the table: y could vote, m attended without a vote, s appointed but away, . vacant
SEATS = "y.m..y.s.m..y.m.s.y.m"[:21]
assert [SEATS.count(c) for c in "yms."] == [4, 4, 2, 11]

LAYOUT = {"square": dict(c=(32, 32), table=(18.6, 18.6), seat=(24.6, 24.6), k=1.0, note=(22.4, 11.8)),
          "wide": dict(c=(32, 18), table=(21, 8.3), seat=(25.6, 12.9), k=.75, note=(16.4, 8.6))}


def ellipse(cx, cy, rx, ry, n=240):
    return [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in (2 * math.pi * i / n for i in range(n))]


def round_box(x0, y0, x1, y1, r, n=8):
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        pts += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return pts


def chair(b, x, y, turn, k, kind):
    """One chair from above, its back away from the table. turn is the way out from the table."""
    c, s = math.cos(turn), math.sin(turn)
    at = lambda u, v: (x + k * (u * c - v * s), y + k * (u * s + v * c))       # u outward, v along the edge
    seat, back = round_box(-2.3, -2.3, 1.7, 2.3, .8), round_box(2.3, -2.7, 3.7, 2.7, .6)
    if kind == ".":
        ring = [(-2.1, -2.3), (3.5, -2.3), (3.5, 2.3), (-2.1, 2.3), (-2.1, -2.3)]
        for (a0, b0), (a1, b1) in zip(ring, ring[1:]):
            n = round(math.hypot(a1 - a0, b1 - b0) / 1.15)
            for i in range(n):
                u, v = a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * i / n
                b.poly([at(u + p, v + q) for p, q in ((-.27, -.27), (.27, -.27), (.27, .27), (-.27, .27))])
        return
    b.poly([at(*p) for p in seat], kind)
    b.poly([at(*p) for p in back], kind)


def even(rx, ry, n):
    """n angles that stand equally far apart along an oval, from its top."""
    pts = [(rx * math.sin(2 * math.pi * i / 3600), -ry * math.cos(2 * math.pi * i / 3600)) for i in range(3601)]
    run = [0]
    for p, q in zip(pts, pts[1:]):
        run.append(run[-1] + math.dist(p, q))
    out, j = [], 0
    for i in range(n):
        while run[j] < run[-1] * i / n:
            j += 1
        out.append(pts[j])
    return out


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    (cx, cy), (tx, ty), (sx, sy), k = L["c"], L["table"], L["seat"], L["k"]
    b.poly(ellipse(cx, cy, tx, ty), "m")
    for (px, py), kind in zip(even(sx, sy, 21), SEATS):
        turn = math.atan2(py / sy ** 2, px / sx ** 2)                          # square to the edge
        chair(b, cx + px, cy + py, turn, k, kind)
    w, h = L["note"]
    x, y = cx - w / 2, cy - h / 2
    b.box(x, y, w, h, "g")
    b.frame(x + .8, y + .8, w - 1.6, h - 1.6, "m", .5)
    b.dot(cx, cy, h * .22, "m")
    for s in (-1, 1):
        b.box(cx + s * w * .33 - .7, cy - .7, 1.4, 1.4)
    for wide, k in ((2.2, "m"), (1.05, "s")):                                  # the cross that ends the note
        for x0, x1 in ((x + .2, x + w - .2), (x + w - .2, x + .2)):
            b.line([(x0, y - .6), (x1, y + h + .6)], wide, k)
    return b.image()
