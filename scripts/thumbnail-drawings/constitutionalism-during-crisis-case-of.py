"""Thumbnail for "Constitutionalism during a crisis: The case of Aarogya Setu" (2020-05-25).

Shows: a phone with a location pin stands on a slab that needs four supports. Three are solid. The
first is only a dotted outline. The four stand for the four parts of the test that a limit on privacy
must pass.

Yellow: the support that is not there, the law. The article: the government must show its compliance
"with the four prongs of (a) legality: existence of a law", and "The first prong of legality demands
that any restriction on the right to privacy must be prescribed by a publicly available law." It argues
that no such law stands behind the app.

Illustrative: the three solid supports do not mean that the app passes the other three parts; the
article does not say so. The phone is a general one, with no logo.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/05/constitutionalism-during-crisis-case-of"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A phone with a location pin stands on a slab held by three solid supports, and the fourth is a yellow dotted outline."


def phone(b, x, y, w, h, screen, edge):
    """A phone seen from the front, its corners cut by one pixel."""
    b.box(x + edge, y, w - 2 * edge, h, "m"); b.box(x, y + edge, w, h - 2 * edge, "m")
    b.box(x + edge, y + 2.2 * edge, w - 2 * edge, h - 5 * edge, screen)
    b.box(x + w / 2 - 1.1 * edge, y + h - 1.9 * edge, 2.2 * edge, edge, screen)
    b.box(x + w / 2 - 1.1 * edge, y + .85 * edge, 2.2 * edge, .5 * edge, "s")


def pin(b, cx, top, k, c, hole):
    """A location pin, 8k wide and 12k tall."""
    b.dot(cx, top + 4 * k, 4 * k, c)
    b.poly([(cx - 3.66 * k, top + 5.6 * k), (cx + 3.66 * k, top + 5.6 * k), (cx, top + 12 * k)], c)
    b.dot(cx, top + 4 * k, 1.6 * k, hole)


# phone; pin: top and size; slab; base; supports: first left, span, width, top, height, block step and
# block height; the dotted support: size of a dot, number down and number across
LAYOUT = {"square": ((24.5, 5, 15, 25.5, 1.2), (10.7, .95), (7, 31.4, 50, 3.4), (5, 57, 54, 2),
                     (9, 46, 8.4, 35.6, 20.6, 5.25, 4.45), (1.9, 7, 3)),
          "wide": ((25.5, 1.2, 13, 19, 1.05), (5.4, .72), (4, 21, 56, 2.8), (3, 33.4, 58, 1.4),
                   (6, 52, 10, 24.5, 8.3, 2.2, 1.7), (1.5, 4, 5))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    (px, py, pw, ph, edge), (pt, pk), slab, base, (x0, span, w, top, h, step, block), (t, n, across) = LAYOUT[shape]
    phone(b, px, py, pw, ph, "s", edge)
    pin(b, 32, pt, pk, "m", "s")
    b.box(*slab, "m")
    b.box(*base, "m")
    xs = [x0 + i * (span - w) / 3 for i in range(4)]
    for x in xs[1:]:
        for j in range(4):
            b.box(x, top + j * step, w, block, "m")
    x = xs[0]
    for j in range(n):
        y = top + j * (h - t) / (n - 1)
        for i in range(across) if j in (0, n - 1) else (0, across - 1):
            xx = x + i * (w - t) / (across - 1)
            b.box(xx, y, t, t, "y")
    return b.image()
