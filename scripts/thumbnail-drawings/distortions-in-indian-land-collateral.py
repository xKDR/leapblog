"""Thumbnail for "Distortions in the Indian land collateral market" (2017-02-01).

Shows: two slabs of land cut out of the ground. On one is a field, and its padlock is open. On the other is a
block of flats, and its padlock is shut.

Yellow: the two padlocks, one open and one shut, for the same right of the same bank.

Finding: in 2016 the Supreme Court answered the same question in two ways, so a bank cannot know which land it
may sell when a loan is not repaid. The article: "Effectively, this means that while banks can, under SARFAESI,
sell tribal land governed by State laws without Court intervention, they cannot sell tenanted premises
governed under State laws without Court intervention."

Drawn here; no picture was fetched. Illustrative: the field stands for land held by tribal people and the block
of flats for homes with protected tenants. The rows of the crop and the windows count nothing.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/02/distortions-in-indian-land-collateral"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Two slabs of land cut out of the ground. Beside the one with a field is an open yellow padlock, and beside the one "
       "with a block of flats is a shut one.")


def slab(b, cx, cy, w, d, h):
    """A slab of ground: a diamond top 2w wide and 2d deep, h thick, with stones in its cut sides."""
    shade = tl.mix(b.p["m"], b.p["s"], .35)
    b.poly([(cx - w, cy), (cx, cy + d), (cx, cy + d + h), (cx - w, cy + h)], "m")
    b.poly([(cx + w, cy), (cx, cy + d), (cx, cy + d + h), (cx + w, cy + h)], shade)
    b.poly([(cx - w, cy), (cx, cy - d), (cx + w, cy), (cx, cy + d)], "s")
    for i, (t, e) in enumerate(((.12, .45), (.3, .7), (.46, .35), (.64, .62), (.82, .4))):
        for s, k in ((-1, "s"), (1, "m")):
            b.box(cx + s * w * (1 - t) - .3, cy + d * t + h * e - .3, .6, .6, k)


def at(cx, cy, w, d, u, v):
    """A point on the slab's top, u and v from 0 to 1 along its two front edges."""
    return cx + (u - v) * w, cy + (u + v - 1) * d


def field(b, cx, cy, w, d, n=6):
    """Rows of a young crop, each plant two leaves on a stem."""
    z = w / 17
    for i in range(n):
        for j in range(n):
            x, y = at(cx, cy, w, d, .09 + .82 * i / (n - 1), .09 + .82 * j / (n - 1))
            b.box(x - .22 * z, y - 1.9 * z, .44 * z, 2.2 * z)
            for s in (-1, 1):
                b.poly([(x, y - .8 * z), (x + s * 1.25 * z, y - 2.3 * z), (x + s * .35 * z, y - 2.2 * z)])


def house(b, cx, cy, w, d, h):
    (lx, ly), (fx, fy), (rx, ry), (kx, ky) = [at(cx, cy, w, d, u, v) for u, v in ((.2, .8), (.8, .8), (.8, .2), (.2, .2))]
    b.poly([(lx, ly), (fx, fy), (fx, fy - h), (lx, ly - h)], "m")
    b.poly([(fx, fy), (rx, ry), (rx, ry - h), (fx, fy - h)], tl.mix(b.p["m"], b.p["s"], .35))
    b.poly([(lx, ly - h), (fx, fy - h), (rx, ry - h), (kx, ky - h)], "q")
    row = h / 3.3
    for (ax, ay), (zx, zy) in (((lx, ly), (fx, fy)), ((fx, fy), (rx, ry))):
        for r in range(3):
            for c in range(3):
                t0, t1, y0 = .13 + c * .28, .13 + c * .28 + .18, h - row * .32 - r * row
                p = lambda t, e: (ax + (zx - ax) * t, ay + (zy - ay) * t - e)
                b.poly([p(t0, y0), p(t1, y0), p(t1, y0 - row * .62), p(t0, y0 - row * .62)], "g")


def lock(b, x, y, w, shut):
    """A padlock w cells wide, with the corner of its body at x, y."""
    h, t, s = w * .78, w * .15, w * .62
    left, top = x + (w - s) / 2, y - w * .26 - (0 if shut else w * .2)
    b.dot(left + s / 2, top, s / 2); b.dot(left + s / 2, top, s / 2 - t, "g")
    b.box(left, top, s, s, "g")
    b.box(left, top, t, y - top + .2)
    b.box(left + s - t, top, t, (y - top + .2) if shut else w * .16)
    b.box(x, y, w, h, "y")
    b.dot(x + w / 2, y + h * .4, w * .1); b.box(x + w / 2 - w * .045, y + h * .4, w * .09, h * .32)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        slab(b, 23, 18.5, 17, 8, 3.2); field(b, 23, 18.5, 17, 8); lock(b, 44.5, 15.5, 13.5, False)
        slab(b, 23, 47, 17, 8, 3.2); house(b, 23, 47, 17, 8, 9.5); lock(b, 44.5, 43, 13.5, True)
    else:
        for x, shut in ((3.8, False), (33.2, True)):
            slab(b, x + 9.4, 20.5, 9.4, 4.6, 2.3)
            (house(b, x + 9.4, 20.5, 9.4, 4.6, 7) if shut else field(b, x + 9.4, 20.5, 9.4, 4.6, 5))
            lock(b, x + 20, 17, 7, shut)
    return b.image()
