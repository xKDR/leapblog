"""A market failure framework for evaluating public sector undertakings.

Shows: Henry Winstanley's lighthouse on the Eddystone rock, England, as finished
in 1699, from an old engraved elevation, standing in a flat sea.
Yellow: the lantern and its light, the public good: every ship can use it.

The finding, from the article: "Even classical public-good cases have been
addressed without state ownership. Coase's (1974) account of English lighthouses
is a canonical illustration: what was treated in classical economics as a pure
public good requiring state provision was, in fact, supplied for centuries by
Trinity House, a private body that collected dues from ships at port."

The link to this lighthouse: the article does not name Eddystone. The paper it
cites does (R. H. Coase, The Lighthouse in Economics, 1974, checked in the copy
the article links to). Coase says Winstanley made an agreement with Trinity House
in 1696, bore the whole cost, about 8,000 pounds against receipts of 4,000, and
finished the lighthouse in 1699; a storm swept it away in 1703. So this is a
lighthouse built by a private man under Trinity House, not by Trinity House
itself, and the choice of it as the example is ours, not the author's.

Picture from: Wikimedia Commons, File:Edystone Winstanley lighthouse Smeaton
1813.jpg, public domain (a photograph of the State Library of New South Wales's copy
of a plate in the second edition of John Smeaton's Narrative of the Building of the
Edystone Lighthouse, 1813). The plate's own title reads "South Elevation of
Winstanley's Lighthouse, upon the Edystone Rock, As it was finished in the Year
1699. Drawn Orthographically from a Perspective Print thereof, Published by
himself. Engraved by Hen. Roberts, 1762." The credit follows the plate. The
Commons page instead names Jaaziell Johnston as author and calls this the first
design, which does not agree with the plate.

Changed or drawn by us: the title, the flag, the boat and the landing chair are left
out, so the rock ends in a straight edge on the right; the sea is one flat band; the
lantern is painted over and the beams are ours. A few traces of the title's letters
remain beside the weather vane, as in the picture the editor picked.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2026/05/a-market-failure-framework-for"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Winstanley's Eddystone lighthouse, England, as finished in 1699. Engraved by Henry Roberts, 1762, "
          "from John Smeaton's book on the lighthouse, 1813 edition. Public domain, via Wikimedia Commons, changed.")
ALT = "An old engraving of the Eddystone lighthouse on its rock, with its lantern and beams of light in yellow."

WORK = thumblib.CACHE / "a-market-failure-framework-for"
AXIS, WATER = 302, 970                                            # the tower's centre line and the waterline
# what is kept of the engraving, in units of a thousandth of its height
KEEP = ([232, 0, 330, 60], [245, 60, 332, 160], [212, 145, 372, 240], [228, 236, 372, 335], [204, 330, 392, 402],
        [355, 325, 440, 396], [400, 392, 512, 400], [200, 398, 404, 560], [400, 392, 515, 540], [200, 555, 426, 800],
        [200, 790, 446, 822])
ROCK = [(200, 800), (415, 800), (415, 842), (440, 850), (447, 880), (440, 905), (436, 972), (90, 972), (95, 950), (200, 880)]
# scale (cells to a unit), top, then the beams: start, ends of the outer and the middle one, slope, half thickness
LAYOUT = {"square": (58 / 975, 3, 5.5, 20, 23, 7.5 / 20, 1.1),
          "wide": (32.4 / 975, 1, 3.6, 24.6, 26.4, 5.4 / 20, 0.9)}


def engraving():
    """The tower and its rock alone: 0 ink, 1 paper; and the height of the picture in pixels."""
    im = thumblib.commons("File:Edystone Winstanley lighthouse Smeaton 1813.jpg", WORK)
    w, h = im.size
    k = h / 1000
    paper = np.asarray(im.convert("L").resize((w // 8, h // 8)).filter(ImageFilter.MaxFilter(31))
                       .filter(ImageFilter.GaussianBlur(12)).resize((w, h)), np.float32) / 255
    t = np.clip((thumblib.lum(im) / paper - 0.30) / 0.52, 0, 1)
    keep = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(keep)
    for r in KEEP:
        d.rectangle([v * k for v in r], fill=255)
    d.polygon([(x * k, y * k) for x, y in ROCK], fill=255)
    t[np.asarray(keep.filter(ImageFilter.GaussianBlur(2))) < 128] = 1
    return t, w / k


def draw(shape):
    scale, top, start, outer, middle, slope, half = LAYOUT[shape]
    b = thumblib.Board(shape, PAPER)
    p, cell = b.p, thumblib.U * thumblib.SS
    cx = b.cols / 2
    t, units = engraving()
    big = np.ones((b.rows * cell, b.cols * cell), np.float32)
    w, h = round(units * scale * cell), round(1000 * scale * cell)
    tower = np.asarray(Image.fromarray(t.astype(np.float32), "F").resize((w, h), Image.LANCZOS))
    ox, oy = round((cx - AXIS * scale) * cell), round(top * cell)
    n = min(h, b.rows * cell - oy)
    big[oy:oy + n, ox:ox + w] = np.clip(tower[:n], 0, 1)
    b.ground(thumblib.ramp(big, [(0, p["m"]), (0.45, thumblib.mix(p["m"], p["s"], 0.6)), (0.8, p["q"]), (1, p["g"])]))
    at = lambda x, y: (cx + (x - AXIS) * scale, top + y * scale)
    y = at(0, WATER)[1]
    b.box(0, y, b.cols, b.rows - y, "s")                          # the sea
    (lx, ly), (rx, ry) = at(252, 190), at(329, 272)               # the lantern
    b.box(lx, ly, rx - lx, ry - ly, "y")
    bar = 0.12 if shape == "square" else 0.09
    for i in range(1, 4):
        b.box(lx + (rx - lx) * i / 4 - bar, ly, 2 * bar, ry - ly, "m")
    cy, mid = (ly + ry) / 2, cx - 0.7 * scale * 975 / 58          # three beams a side, each ending in one square pixel
    for side in (-1, 1):
        for m, stop in ((-slope, outer), (0, middle), (slope, outer)):
            for u0, u1 in ((start, stop), (stop + 1.4, stop + 1.4 + 2 * half)):
                a, c = m * (u0 - 2), m * (u1 - 2)
                b.poly([(mid + side * u0, cy + a - half), (mid + side * u1, cy + c - half),
                        (mid + side * u1, cy + c + half), (mid + side * u0, cy + a + half)], "y")
    return b.image()
