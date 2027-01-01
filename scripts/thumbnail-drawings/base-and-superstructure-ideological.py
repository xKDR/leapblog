"""Thumbnail for "Base and superstructure: Ideological constraints affecting India's land markets" (2020-02-27).

Shows: a plot of farmland cut out like a block, with crops on it, taped off on all four sides.

Yellow: the tape, the rules on who may own, lease or sell the plot. The article describes a legal
framework that gives the state extensive control over who may own, use, lease and transfer land, and
says "these outcomes are rooted in the ideological basis on which Indian markets for land rest on."

A drawn idea. The plot is no real place, and the number of plants and stones means nothing. The wide
picture shows the same plot from a lower angle, so that it is broader.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/02/base-and-superstructure-ideological"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A block of farmland with crops, closed off on all four sides by yellow and black tape."

WORK = tl.CACHE / "base-and-superstructure-ideological"
T = tl.drawing_tools()


def rect(a, x, y, w, h, k="m"):
    a.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], k)

# the plot's middle, half its width and half its depth on the page, the height of the soil, and how tall things stand
LAYOUT = {"square": (800, 815, 625, 340, 190, 1), "wide": (800, 462, 690, 240, 155, .86)}


def draw(shape):
    a = T.Scene(shape, PAPER)
    cx, cy, hw, hh, deep, up = LAYOUT[shape]      # up: the posts, the tape and the plants, against the square's
    iso = lambda u, v, z=0: (cx + (u - v) * hw, cy + (u + v - 1) * hh - z)     # u, v from 0 to 1 over the plot
    a.poly([iso(0, 1), iso(1, 1), iso(1, 1, -deep), iso(0, 1, -deep)])
    a.poly([iso(1, 0), iso(1, 1), iso(1, 1, -deep), iso(1, 0, -deep)], ("m", "s", .35))
    a.poly([iso(0, 0), iso(1, 0), iso(1, 1), iso(0, 1)], "s")
    rows, cols = 3, 3                                    # furrows, each with its row of plants
    for i in range(rows):
        v0 = .13 + i * .74 / rows
        a.poly([iso(.12, v0), iso(.88, v0), iso(.88, v0 + .18), iso(.12, v0 + .18)], "q")
    for i in range(rows):
        for j in range(cols):
            x, y = iso(.2 + j * .26, .13 + i * .74 / rows + .07)
            rect(a, x - 11, y - 112 * up, 22, 112 * up)
            for d in (0, 42):
                rect(a, x - 39, y - (70 + d) * up, 28, 28 * up); rect(a, x + 11, y - (88 + d) * up, 28, 28 * up)
    for u, z in ((.16, 70), (.4, 120), (.62, 60), (.84, 115)):     # stones in the soil
        for side in (0, 1):
            x, y = iso(u, 1, -z * deep / 190) if side == 0 else iso(1, 1 - u, -z * deep / 190)
            rect(a, x - 11, y - 11, 22, 22, "s")
    def tape(p, q, z):
        (x0, y0), (x1, y1) = iso(*p, z), iso(*q, z)
        t, m = 52 * up, 9
        at = lambda f, d: (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + d)
        a.poly([at(0, 0), at(1, 0), at(1, t), at(0, t)], "y")
        for i in range(m):
            f = (i + .32) / m
            a.poly([at(f + .03, 0), at(f + .068, 0), at(f + .038, t), at(f, t)])
    def post(u, v):
        x, y = iso(u, v)
        rect(a, x - 19, y - 225 * up, 38, 225 * up + 12)
    e = .035
    c = [(e, e), (1 - e, e), (1 - e, 1 - e), (e, 1 - e)]
    for p, q in ((c[0], c[1]), (c[0], c[3])):
        tape(p, q, 180 * up)
    for p in (c[0], c[1], c[3]):
        post(*p)
    for p, q in ((c[3], c[2]), (c[1], c[2])):
        tape(p, q, 180 * up)
    for p in c[1:]:
        post(*p)
    return a.image()
