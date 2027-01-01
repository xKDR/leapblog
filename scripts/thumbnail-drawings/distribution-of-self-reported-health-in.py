"""Distribution of self-reported health in India: the role of income and geography (30 September 2021).

Shows   A drawn stethoscope laid on part of the article's own map of ill health, in central and eastern India.
        Darker regions have more people unwell. The wide picture shows a little more country east and west.
Yellow  The regions around eastern Uttar Pradesh, among the highest on the map, and the chest piece on them.
        The wide picture also shows, at its right edge, part of the high regions of West Bengal.
Finding "Ill health and poverty are positively correlated in only half of the country." The map is of where ill
        health is likely for a typical person, not of its tie to income.
Picture 01-pred-hr-model3-2018-19.png, the figure in this article, by its authors. Redrawn in four steps of tone.
        No outer border of India is in either window.
Illustrative  The stethoscope is drawn. Income is not shown.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/09/distribution-of-self-reported-health-in"
PAPER = "blush"
KIND = "real picture"
CREDIT = "Map: redrawn from the figure in this article by Ila Patnaik, Renuka Sane, Ajay Shah and S. V. Subramaniam, changed."
ALT = "A stethoscope on a map of regions of central and eastern India, with the regions around eastern Uttar Pradesh in yellow."
WORK = tl.CACHE / "distribution-of-self-reported-health-in"
S = tl.U * tl.SS
MAP = tl.ROOT / "posts/2021/09/distribution-of-self-reported-health-in/01-pred-hr-model3-2018-19.png"


def regions(x0, y0, wide, high, out):
    """A window of the article's own map, redrawn large: for every point its region's colour in the article,
    from 0 (few people unwell) to 1 (most), and where the borders run."""
    pad = 6
    im = Image.open(MAP).convert("RGB").crop((x0 - pad, y0 - pad, x0 + wide + pad, y0 + high + pad))
    a = np.asarray(im, np.int32)
    code = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    sure = np.ones(code.shape, bool)                             # a fill is flat all round; a border or its soft edge is not
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            sure &= np.roll(code, (dy, dx), (0, 1)) == code
    vals, counts = np.unique(code[sure], return_counts=True)
    lab = np.where(sure & np.isin(code, vals[counts > 40]), code, -1)
    while (lab < 0).any():                                       # let the fills grow over the borders
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            near = np.roll(lab, (dy, dx), (0, 1))
            lab = np.where(lab < 0, near, lab)
    W, H = out
    best, who = np.full((H, W), -1.0, np.float32), np.zeros((H, W), np.int32)
    k = W / wide
    for v in np.unique(lab):
        m = Image.fromarray((lab == v).astype(np.float32) * 255).resize((round(lab.shape[1] * k), round(lab.shape[0] * k)), Image.BICUBIC)
        m = np.asarray(Image.fromarray(np.clip(np.asarray(m), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k * .9)), np.float32)
        o = round(pad * k)
        m = m[o:o + H, o:o + W]
        win = m > best
        best[win], who[win] = m[win], v
    edge = np.zeros(who.shape, bool)
    edge[:, 1:] |= who[:, 1:] != who[:, :-1]
    edge[1:] |= who[1:] != who[:-1]
    edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 127
    green = (who // 256) % 256                                   # the darker the red, the less green in it
    return 1 - green / 255, edge


def curve(pts, n=60):
    """A smooth line through points."""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n):
            out.append(tuple(.5 * (2 * b[i] + (c[i] - a[i]) * t + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * t * t
                                   + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * t ** 3) for i in (0, 1)))
    return out


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    # a window of the article's map, well inside the country; the stethoscope's scale and corner in cells
    window, k, ox, oy = {"square": ((388, 537, 360, 360), 1, 0, 0), "wide": ((340, 555, 480, 270), .6, 15.2, -1.3)}[shape]
    v, edge = regions(*window, b.im.size)
    out = tl.poster(v, (.2, .4, .78), (p["g"], p["q"], p["s"], p["y"]))
    out[edge] = tl.mix(p["s"], p["m"], .3)
    b.ground(out)
    stethoscope(b, k, ox, oy)
    return b.image()


def stethoscope(b, k, ox, oy):
    """Ear pieces, two tubes that meet, and one tube that runs round to the chest piece on the yellow region.
    Drawn in the square's cells, then scaled by k and moved to (ox, oy)."""
    at = lambda x, y: (ox + x * k, oy + y * k)
    left = curve([(10.5, 9.5), (9, 15.5), (9.5, 24.5), (13, 32.5), (20, 38.5)])
    right = [(40 - x, y) for x, y in left]
    tube = curve([(20, 38.5), (20.3, 47), (24.5, 54.3), (33, 57.2), (42, 54.5), (46.6, 46), (47.8, 36), (48, 25)])
    for grow, c in ((1.0, "g"), (0, "m")):
        for pts in (left, right, tube):
            for x, y in pts:
                b.dot(*at(x, y), (1.15 + grow) * k, c)
        for x, t in ((12, 1), (28, -1)):
            b.line([at(x - 1.5 * t, 9.5), at(x + .4 * t, 6.7)], (2.9 + grow * 2) * k, c)
        b.box(*at(48 - 1.9 - grow, 20.9), (3.8 + 2 * grow) * k, 5.5 * k, c)
        b.dot(*at(48, 14), (8.2 + grow) * k, c)
    b.dot(*at(48, 14), 6.3 * k, "y")
