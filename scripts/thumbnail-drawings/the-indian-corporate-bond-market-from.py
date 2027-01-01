"""Thumbnail for "The Indian corporate bond market: From the IL&FS default to the pandemic" (2020-08-07).

Shows: the article's own graph (Figure 2), April 2018 to June 2020. The upper line is the extra yield
over government bonds that private finance companies pay on 5 year paper, and the lower line is what
public sector firms pay. Both have the top rating. The two dotted lines are the IL&FS default and the start of the
Covid lockdown.

Yellow: the gap between the two lines from the default on. The article: "The large gap in spreads for
bonds of the same ratings is worth noting."

Numbers: both lines were read off Figure 2 at 57 even steps, and checked again, point by point, against the
lines in the figure on 2 January 2027; all lie on them. Moves between two steps are lost. The
figure's third line, for other private firms, is left out.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/08/the-indian-corporate-bond-market-from"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A graph of two lines that run close together until a dotted line, after which a wide yellow gap opens between them."

# basis points
NBFC = [43, 53, 56, 50, 50, 59, 68, 60, 68, 65, 64, 69, 69, 91, 110, 112, 131, 135, 134, 130, 119, 117, 139, 152, 150, 139, 128, 114, 106,
        126, 134, 141, 134, 148, 149, 143, 142, 134, 130, 134, 140, 143, 124, 96, 93, 95, 79, 74, 89, 89, 121, 104, 145, 176, 135, 148, 132]
PSU = [23, 40, 47, 47, 52, 48, 53, 48, 57, 52, 53, 60, 53, 61, 85, 83, 94, 95, 102, 96, 79, 77, 98, 107, 95, 71, 62, 56, 61, 74, 58, 85, 82,
       77, 71, 68, 60, 58, 58, 66, 62, 56, 51, 39, 37, 26, 25, 20, 16, 25, 37, 17, 60, 54, 31, 36, 36]
DEFAULT, LOCKDOWN = 12, 51                                   # the steps at which the two dotted lines stand


def draw(shape):
    b = tl.Board(shape, PAPER)
    n = len(NBFC)
    # u: one step; x0, y0: the corner of the axes; top: the height of 180 basis points
    u, x0, y0, top, long = (.9, 6, 32, 4.8, 54.5) if shape == "wide" else (.8, 8.7, 55, 8, 49.6)
    x = lambda i: x0 + 1 + i * u
    Y = lambda v: y0 - 1.5 - round(v / 180 * (y0 - 1.5 - top) / u) * u
    for i in range(DEFAULT, n):
        b.box(x(i), Y(NBFC[i]), u, Y(PSU[i]) - Y(NBFC[i]), "y")
    for i in (DEFAULT, LOCKDOWN):
        b.path([(x(i), top - 1), (x(i), y0 - 1)], "m", u, 2 * u)
    for v in (PSU, NBFC):
        prev = None
        for i, q in enumerate(v):
            y = Y(q)
            a, z = (y, y) if prev is None else (min(y, prev), max(y, prev))
            b.box(x(i), a - u / 2, u, z - a + u)
            prev = y
    b.box(x0 - 1, top - 2, 1, y0 - top + 3)
    b.box(x0 - 1, y0, long, 1)
    return b.image()
