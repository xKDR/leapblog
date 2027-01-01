"""A pragmatic approach to data protection (9 February 2018).

Shows   Three real floppy disks: large, middle and small. Only the small one has a lock on its label. Protect
        data, and start small.
Yellow  The small disk: the narrow first job for the regulator, which is informed consent.
Finding "We should begin with a law that gives a narrow mandate to the regulator, allow the regulator to build
        capacity to deliver on that mandate, and then expand its mandate." And: "Entrusting a new regulator with
        an expansive mandate on day one could be a recipe for failure."
Picture Floppy disks of 8, 5.25 and 3.5 inches, photograph by George Chernilevsky, 7 June 2009.
        Public domain, Wikimedia Commons: File:Floppy disk 2009 G1.jpg
Checked The sizes of the disks, the author, the date and the licence, against Wikimedia Commons.
Stands for  Disks stand for data. They are old, and the law is about data today. The small disk is the newest
        kind and not the one that holds the least, so only its size carries the idea.
Changed in the picture  Each disk is turned to face us and put in flat tones, the small one in yellow. The makers'
        names are painted out and the lock is drawn.
Illustrative  The sizes: the disks are drawn 38, 29 and 22 wide, closer together than 8, 5.25 and 3.5 inches.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import thumblib

FOLDER = "2018/02/a-pragmatic-approach-to-data-protection"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Three floppy disks. Photograph by George Chernilevsky, 2009, public domain, via Wikimedia Commons, changed."
ALT = "Three floppy disks, large, middle and small, with a lock on the label of the small yellow one."
WORK = thumblib.CACHE / "a-pragmatic-approach-to-data-protection"

# The four corners of each disk on the photograph (1920 wide): top left, top right, bottom right, bottom left
LARGE = ((123, 167), (860, 58), (1113, 629), (117, 852))
MIDDLE = ((734, 391), (1198, 245), (1530, 628), (1001, 867))
SMALL = ((1275, 489), (1570, 376), (1836, 672), (1527, 820))
SIDES = (38, 29, 22)
# the scale, then the left and top of each disk, in cells
LAYOUT = {"square": (1, (5, 5), (22, 22), (37, 37)), "wide": (.8, (3.6, 2.8), (26.8, 10), (42.8, 15.6))}


def facing(im, corners, n):
    """The disk with these corners, seen straight on, n pixels square."""
    rows, rhs = [], []
    for (x, y), (u, v) in zip(((0, 0), (n, 0), (n, n), (0, n)), corners):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        rhs += [u, v]
    return im.transform((n, n), Image.PERSPECTIVE, np.linalg.solve(np.array(rows, float), np.array(rhs, float)), Image.BICUBIC)


def lock(b, cx, base, s):
    """A padlock, its body s wide and resting on base, with a yellow keyhole."""
    bh, t, r, u = s * .78, s * .15, s * .33, thumblib.U * thumblib.SS
    top = base - bh
    b.d.arc([(cx - r) * u, (top - s * .16 - r) * u, (cx + r) * u, (top - s * .16 + r) * u], 180, 360, fill=b.col("m"), width=round(t * u))
    for x in (cx - r, cx + r - t):
        b.box(x, top - s * .17, t, s * .2)
    b.box(cx - s / 2, top, s, bh)
    b.dot(cx, top + bh * .4, s * .1, "y"); b.box(cx - s * .045, top + bh * .4, s * .09, bh * .32, "y")


def draw(shape):
    b, s = thumblib.Board(shape, PAPER), thumblib.U * thumblib.SS
    p = b.p
    im = thumblib.commons("File:Floppy disk 2009 G1.jpg", WORK, 1920)
    f, large, middle, small = LAYOUT[shape]

    def disk(corners, at, side, cuts, cols):
        x, y, w = *at, side * f
        g = thumblib.soft(thumblib.lum(facing(im, corners, round(w * s))), 5 * f)
        b.box(x - .8, y - .8, w + 1.6, w + 1.6, "g")
        b.im.paste(Image.fromarray(thumblib.clean(thumblib.poster(g, cuts, cols), 9)), (round(x * s), round(y * s)))

    def patch(at, x, y, w, h, k="m"):                                  # over a maker's name or a mark
        b.box(at[0] + x * f, at[1] + y * f, w * f, h * f, k)
    disk(LARGE, large, SIDES[0], (.13, .5), (p["m"], thumblib.mix(p["m"], p["s"], .5), p["g"]))
    patch(large, 0, 0, 9.1, 9.1); patch(large, .8, .8, 8, 8, "g")
    patch(large, 24.5, 19, 13.5, 19)                                   # where the middle disk lies on it in the photograph
    disk(MIDDLE, middle, SIDES[1], (.28, .68), (p["m"], p["s"], p["g"]))
    patch(middle, 1, .7, 10, 1.7); patch(middle, 2.4, 3.1, 7.4, 2.7, "g")
    disk(SMALL, small, SIDES[2], (.17, .6), (p["m"], p["y"], p["g"]))
    patch(small, 17.9, 1.2, 2.8, 2.4, "y"); patch(small, 12.2, 9.2, 7.5, 2.15, "y")
    lock(b, small[0] + 11.2 * f, small[1] + 20.5 * f, 6.8 * f)
    return b.image()
