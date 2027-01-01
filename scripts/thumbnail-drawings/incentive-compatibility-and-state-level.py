"""Thumbnail for "Incentive compatibility and state-level regulation in Indian drug quality" (1 June 2021).

Shows: one large capsule with part of what should be inside it missing: four pieces of medicine are there and
five are only dotted outlines.

Yellow: the medicine that is really there. The article: "3.16% of drugs at retail pharmacies and 10.02% of
the drugs at government pharmacies are not of standard quality."

Illustrative: the share missing is not from the article, which gives no figure for how much medicine a bad
capsule lacks. Four of nine is not a number to read. The picture says bad medicine, not the argument about
the states.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/06/incentive-compatibility-and-state-level"
PAPER = "blush"
KIND = "object"
CREDIT = ""
ALT = "A large capsule in which only part of the medicine is there, in yellow, and the rest is dotted outlines."

# the capsule's middle, its tilt in degrees, its size
LAYOUT = {"square": ((32, 32), -45, 1), "wide": ((32, 18), -22, .88)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    (cx, cy), tilt, z = LAYOUT[shape]
    t = math.radians(tilt)
    q = lambda d, o=0: (cx + z * (d * math.cos(t) - o * math.sin(t)), cy + z * (d * math.sin(t) + o * math.cos(t)))
    b.line([q(-16), q(16)], 23 * z, "m")
    b.line([q(2), q(16)], 20.4 * z, "g")
    b.poly([q(-16, -11.5), q(0, -11.5), q(0, 11.5), q(-16, 11.5)], "m")
    b.line([q(-17, -6.4), q(-4.5, -6.4)], 1.5 * z, "g")
    spots = [(3.8, -6.6), (3.8, 0), (3.8, 6.6), (10.2, -6.6), (10.2, 0), (10.2, 6.6), (16.6, -6.4), (16.6, 0), (16.6, 6.4)]
    for i, (d, o) in enumerate(spots):
        x, y = q(d, o)
        if i < 4:
            b.dot(x, y, 2.6 * z, "y")
        else:
            for j in range(12):
                u = 2 * math.pi * j / 12
                b.dot(x + 2.2 * z * math.cos(u), y + 2.2 * z * math.sin(u), .33 * z, "m")
    return b.image()
