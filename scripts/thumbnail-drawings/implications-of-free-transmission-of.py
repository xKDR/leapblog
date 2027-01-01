"""Implications of free transmission of renewable energy (19 April 2022).

Shows   Two roads for power, each with a toll gate. For the sun the bar is up. For the coal power station the
        bar is down, and there is a stack of coins to pay.
Yellow  The sun's power, which goes through without paying.
Finding Renewable power uses the national grid without paying for the wires: "For renewable energy projects
        commissioned prior to 30 June 2025, for a period of 25 years, there will be no charge for
        transmission." The cost falls on others: "this comes with higher prices for fossil fuel generators."
Illustrative: a toll gate stands for the charge for using the wires. The article says that fossil fuel
generators pay more, not that they are stopped; they pass when they have paid. The three coins and the
squares in the arrow are not a count of anything. All is drawn here, and no picture was fetched.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2022/04/implications-of-free-transmission-of"
PAPER = "beige"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Two toll gates, one raised so that a yellow arrow from the sun passes, and one lowered in front of a coal power "
       "station beside a stack of coins.")

# roads   left, width, and the y of the two roads
# gate    x and scale of the toll gates
# sun     x, height above its road, radius; rays: distance and size
# arrow   first square, how many, distance, size, height above the road; x and half-height of the head
# coal    x, height above its road, scale
# coins   left, width, thickness, distance
LAYOUT = {"square": dict(roads=(5, 54, (29, 56)), gate=(27, 1), sun=(13, 9, 5), rays=(7.3, 1.2), arrow=(31.6, 10, 2.55, 1.5, 3.65), head=(56, 3.15, 3.4),
                         coal=(12.3, 4.8, 1.2), coins=(50, 9, 1.9, 2.6)),
          "wide": dict(roads=(4, 56, (18.9, 33)), gate=(24, .58), sun=(11.5, 8.4, 4.6), rays=(6.7, 1.1), arrow=(28.4, 11, 2.55, 1.5, 3.65), head=(56.4, 3.15, 3.4),
                       coal=(11, 4.2, 1.05), coins=(50, 10, 1.9, 2.6))}


def coal(b, cx, cy, u):
    """A coal power station: two cooling towers and a chimney."""
    for dx in (-3.4, 1.6):
        b.poly([(cx + (dx - 2.2) * u, cy + 4 * u), (cx + (dx - 1.3) * u, cy), (cx + (dx - 1.7) * u, cy - 3 * u), (cx + (dx + 1.7) * u, cy - 3 * u),
                (cx + (dx + 1.3) * u, cy), (cx + (dx + 2.2) * u, cy + 4 * u)])
    b.box(cx + 4.3 * u, cy - 6 * u, 1.5 * u, 10 * u)


def gate(b, x, base, up, u):
    """A toll gate: its post, and its bar raised or lowered."""
    px, py, t = x, base - 9 * u, 2.6 * u
    a = math.radians(-62 if up else 0)
    at = lambda d, n: (px + d * math.cos(a) - n * math.sin(a), py + d * math.sin(a) + n * math.cos(a))
    for i in range(7):
        p, q = i * 2.5 * u, (i * 2.5 + 2.52) * u
        b.poly([at(p, -t / 2), at(q, -t / 2), at(q, t / 2), at(p, t / 2)], "s" if i % 2 == 0 else "m")
    b.box(x - 2.2 * u, base - 11.4 * u, 4.4 * u, 11.4 * u); b.box(x - 3.4 * u, base - 1.4 * u, 6.8 * u, 1.4 * u)
    b.box(px - .9 * u, py - .9 * u, 1.8 * u, 1.8 * u, "g")


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    left, width, (one, two) = at["roads"]
    x, u = at["gate"]
    for base, up in ((one, True), (two, False)):
        b.box(left, base, width, 1.3)
        gate(b, x, base, up, u)
    x, up, r = at["sun"]
    d, s = at["rays"]
    b.dot(x, one - up, r, "y")
    for i in range(12):
        t = 2 * math.pi * i / 12
        b.box(x + d * math.cos(t) - s / 2, one - up + d * math.sin(t) - s / 2, s, s, "y")
    x, n, step, s, up = at["arrow"]
    for i in range(n):
        b.box(x + i * step, one - up - s / 2, s, s, "y")
    x, h, w = at["head"]
    b.poly([(x, one - up - h), (x + w, one - up), (x, one - up + h)], "y")
    x, up, u = at["coal"]
    coal(b, x, two - up, u)
    x, w, h, step = at["coins"]
    for i in range(3):                                             # what it pays to pass
        b.box(x, two - step - i * step, w, h)
    return b.image()
