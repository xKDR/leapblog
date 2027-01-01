"""Thumbnail for "Executive discretion in regulating private schools in India: Evidence from Delhi" (2020-02-19).

Shows: a school, and under it a ruler that bends.

Yellow: the ruler, the measure used on schools, which changes with the person who holds it. The article:
"The inspection proforma, however, is populated with measures and constructs that cannot be measured
objectively." and "the interpretation of these terms and the recorded answers vary across inspectors and
schools".

A drawn idea. The school is no real building, and the shape of the wave measures nothing.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/02/executive-discretion-in-regulating"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A school with a flag above a yellow ruler that bends like a wave."

WORK = tl.CACHE / "executive-discretion-in-regulating"
T = tl.drawing_tools()


def rect(a, x, y, w, h, k="m"):
    a.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], k)


def school(a, cx, base, s, wall="m", hole="g", flag="m"):
    """A school with a pediment, a clock and a flag, 1000 units wide at s = 1, standing on `base`."""
    R = lambda x, y, w, h, k: rect(a, cx + x * s, base - y * s, w * s, h * s, k)
    R(-500, 330, 1000, 330, wall)
    R(-530, 360, 1060, 40, wall)
    R(-170, 470, 340, 470, wall)
    a.poly([(cx - 215 * s, base - 465 * s), (cx, base - 610 * s), (cx + 215 * s, base - 465 * s)], wall)
    R(-9, 770, 18, 170, wall)
    a.poly([(cx + 9 * s, base - 770 * s), (cx + 145 * s, base - 720 * s), (cx + 9 * s, base - 670 * s)], flag)
    a.dot(cx, base - 400 * s, 52 * s, hole)
    a.line([(cx, base - 432 * s), (cx, base - 400 * s), (cx + 24 * s, base - 400 * s)], 12 * s, wall)
    R(-62, 210, 124, 210, hole)
    R(-7, 210, 14, 210, wall)
    for side in (-1, 1):
        for i in range(3):
            R(side * (245 + i * 92) - 30, 255, 60, 70, hole)
            R(side * (245 + i * 92) - 30, 130, 60, 70, hole)

# the school's foot and size; the ruler's middle, the height of its wave and half its width
LAYOUT = {"square": (1010, 1.06, 1245, 60, 82), "wide": (575, .66, 740, 40, 62)}


def draw(shape):
    a = T.Scene(shape, PAPER)
    base, size, mid, amp, half = LAYOUT[shape]
    school(a, 800, base, size)
    rect(a, 180, base, 1240, 26)
    # the ruler: a band that follows a wave, its marks square to the wave
    x0, x1 = 180, 1420
    f = lambda x: mid + amp * math.sin((x - x0) / (x1 - x0) * 4 * math.pi)
    def at(x, d):
        t = math.atan(amp * 4 * math.pi / (x1 - x0) * math.cos((x - x0) / (x1 - x0) * 4 * math.pi))
        return x - d * math.sin(t), f(x) + d * math.cos(t)
    xs = [x0 + 34 + i * (x1 - x0 - 68) / 300 for i in range(301)]
    a.poly([at(x, -half) for x in xs] + [at(x, half) for x in reversed(xs)], "y")
    n = 24
    for i in range(1, n):
        x = xs[0] + (xs[-1] - xs[0]) * i / n
        a.d.line([tuple(v * 2 for v in at(x, -half)), tuple(v * 2 for v in at(x, -half + (88 if i % 4 == 0 else 48) * half / 82))], fill=a.col("m"), width=round(26 * max(half / 82, .85)))
    return a.image()
