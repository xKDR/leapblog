"""Envisioning the INR as a floating exchange rate (2026-09-04)

Shows: a pendulum hanging from a beam. The width of its swing is how much the rupee moved against the
dollar: the narrow black wedge is the peg (1.43 per cent), the middle one is now (4.98), and the
widest is the float of June 2009 to October 2011 (7.4). A dotted ring marks the other end of that swing.
Yellow: the weight at the end of the widest swing, the float.
Finding: "At present, it is running at 4.98 percent. During the period of the USD-peg, it had fallen
to 1.43 percent. We see that under the float, it was 7.4 percent."

The three angles are in true proportion within each picture: 4.4 degrees each way for each point of
volatility in the square, 8.5 in the wide one, which has more room at the sides. Illustrative: the
pendulum itself. A pendulum swings regularly, and the article found no predictable pattern in the
floating rupee.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/09/envisioning-inr-as-floating-exchange"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = ("A pendulum hanging from a beam, with a narrow, a wider and a widest swing marked behind it, and a yellow weight "
       "at the end of the widest.")

PEG, NOW, FLOAT = 1.43, 4.98, 7.4         # USD/INR volatility, per cent


def draw(shape):
    a = thumblib.drawing_tools().Scene(shape, PAPER)
    if shape == "square":                 # pivot, rod, fan, degrees a point, bob, ring dots, rod width, beam, block
        py, rod, fan, deg, bob, dot, wide = 260, 1170, 1000, 4.4, 125, 13, 26
        beam, block = (12, 6, 40, 4), (29, 10, 6, 2)
    else:
        py, rod, fan, deg, bob, dot, wide = 185, 732, 590, 8.5, 105, 11, 24
        beam, block = (12, 4, 40, 3), (29, 7, 6, 2)
    px = 800

    def at(angle, length=rod):
        r = math.radians(angle)
        return px + length * math.sin(r), py + length * math.cos(r)

    def swing(vol, k, n=80):
        full = vol * deg
        a.poly([(px, py)] + [at(-full + 2 * full * i / n, fan) for i in range(n + 1)], k)

    swing(FLOAT, "q"); swing(NOW, "s")
    a.line([(px, py), at(FLOAT * deg)], wide, "m")
    swing(PEG, "m", 30)
    x, y = at(FLOAT * deg)
    a.dot(x, y, bob + 17, "g"); a.dot(x, y, bob, "y")
    x, y = at(-FLOAT * deg)
    for i in range(16):
        q = 2 * math.pi * i / 16
        a.dot(x + (bob - 10) * math.cos(q), y + (bob - 10) * math.sin(q), dot, "m")
    a.box(*beam); a.box(*block)
    return a.image()
