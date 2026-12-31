"""An evaluation framework for public procurement processes (2024-07-17)

Shows: a highway seen from above with eight milestones beside it, one for each benchmark in the
framework, in the article's order: transparency, integrity, documentation, capacity; then timeliness,
negotiation, monitoring, dispute resolution. The framework was tried on the National Highways
Authority of India.
Yellow: the heads of three milestones, transparency, timeliness and monitoring.
Finding: the trial shows where the authority should improve. "This includes better estimation of
project timelines, improving the role of independent monitoring, and conducting performance
evaluations. It also highlights that procuring entities need to enhance transparency."

Our reading: the article does not score the eight benchmarks. We matched the areas it names to three
of them. The other five are not claimed to be perfect. On a real national highway every milestone has
a yellow head (general knowledge, not from the article); here only three do.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/07/an-evaluation-framework-for-public"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = "A black highway seen from above with eight milestones beside it, three of them with yellow heads."
NEEDS_WORK = (0, 4, 6)                       # transparency, timeliness, monitoring


def stone(b, x, y, k, s=1.0):
    """A highway milestone: a round-topped stone, its head painted; 14 x 13.2 cells at s = 1, foot included."""
    w, h, r = 12, 13, 6
    box = lambda u, v, p, q, c="m": b.box(x + u * s, y + v * s, p * s, q * s, c)
    b.dot(x + r * s, y + r * s, r * s); box(0, r, w, h - r)
    b.dot(x + r * s, y + r * s, (r - 1) * s, k); box(1, r, w - 2, 1, k)
    box(1, r + 1, w - 2, h - r - 2, "g")
    box(3, r + 2.6, w - 6, 1.2)
    box(-1, h - 1, w + 2, 1.2)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        b.box(22, 0, 20, 64); b.box(23.2, 0, .8, 64, "g"); b.box(40, 0, .8, 64, "g")
        for i in range(8):
            b.box(31.3, 1.5 + i * 8, 1.4, 5, "g")
        for n in range(8):
            stone(b, 5 if n < 4 else 47, 3.5 + n % 4 * 15, "y" if n in NEEDS_WORK else "s")
    else:                                    # the road runs across, four milestones on each side of it
        b.box(0, 14.2, 64, 7.6); b.box(0, 14.9, 64, .5, "g"); b.box(0, 20.6, 64, .5, "g")
        for i in range(8):
            b.box(1.5 + i * 8, 17.5, 5, 1, "g")
        s = .86
        for n in range(8):
            stone(b, 3.84 + n % 4 * 15.34, 1.5 if n < 4 else 23.2, "y" if n in NEEDS_WORK else "s", s)
    return b.image()
