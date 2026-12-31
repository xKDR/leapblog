"""The local economic effects of the Maruti Suzuki plant at Hansalpur.

Shows: the plant close up from a satellite, toned to night. The square is 3.2 km across, the wide
picture 4.6 km. The plant's halls are drawn as flat roofs, and rings of dots spread outward from them,
smaller, sparser and fainter with distance. Beside the halls are the yards of finished cars; the paler
buildings are neighbouring works, most of them suppliers against the fence.
Yellow: the halls of the plant, and the rings, strongest nearest the plant and fading with distance.
Finding: night lights rose sharply around the plant, but the gain was concentrated within about four
kilometres. "Between 2014 and 2023, mean radiance rose by 23.3 nW/cm2/sr in the first kilometre from
the plant, 13.1 in the second, 5.5 in the third, and 2.3 in the fourth" (section "Nighttime lights
show a spillover concentrated within four kilometres").
Picture from: Sentinel-2, 27 December 2026, scene S2A_42QZM_20261227_1_L2A. Copernicus Sentinel data,
free to use and change, with the credit below. OpenStreetMap was used only to check the place.
Rings: every 250 m from 1 km to 2.5 km from the centre, all to scale. The square holds the first six, the
wide picture all seven; the outer ones run off the frame. The first is the edge of the article's Ring 1 and
clears every hall. The steps between are ours: the article measures in bands of one kilometre. The 4 km edge
of the finding is not drawn: a frame that holds it makes the factory too small to read.
Checked: the centre, 23.4942 N, 72.0071 E, is the centre of the one-kilometre circle in the article's
figure 07-ring-1-supplier-park.png, to within about 60 m, found by matching that figure to this picture.
The halls and the yards lie inside OpenStreetMap's outline of the works ("Suzuki Motor Gujarat").
Illustrative: this is a daytime picture made dark, so the yellow is roofs, not measured light, and the
fading of the rings follows distance, not the radiance figures. The roofs are traced by hand from
a picture with 10 m detail and are slightly simplified. The stripes in the yards are the picture's
own, evened out from north to south; they are not single rows of cars.
Not verified: who owns the building south of the road, and the one at the east end of the row just above
the halls. The building west of centre in that row is Plant B in the article's figure 03 and a supplier
in its figure 07; it is drawn as a supplier.
"""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2026/11/let-there-be-light-hansalpur"
PAPER = "black"
KIND = "real picture"
CREDIT = "Maruti Suzuki plant, Hansalpur, Gujarat, India. Contains modified Copernicus Sentinel data 2026."
ALT = ("The Maruti Suzuki plant at Hansalpur, Gujarat, seen from above and toned to night: its long factory roofs in "
       "yellow, yards of cars beside them, and rings of yellow dots spreading outward and fading with distance.")
WORK = tl.CACHE / "let-there-be-light-hansalpur"
LON, LAT = 72.0071, 23.4942               # the centre the article measures from, and of the rings
RINGS = [1, 1.25, 1.5, 1.75, 2, 2.25, 2.5]                   # km from the centre

# Traced from the satellite picture, in its own pixels: 10 m each, the centre at (500, 500).
# Four numbers are a rectangle (left, top, right, bottom); a list is an outline.
HALLS = [
    [(425, 486), (437.7, 486), (437.7, 524), (427, 524), (427, 535.3), (412, 535.3), (411, 511), (429, 511),
     (429, 508.7), (420, 508.7), (417, 507), (417, 496), (425, 496)],
    (441, 485, 475, 499.5), (441, 503, 474.5, 517),
    (477, 483.5, 497.5, 491), (477.5, 501, 498, 509), (477.5, 511.3, 498, 519), (478, 521.5, 498.5, 536.5),
    (499.7, 483.5, 544.5, 489.6), (516.5, 492, 525, 498),
    [(500, 501), (533, 500), (533, 492), (538, 492), (538, 498), (543.3, 498), (544.5, 506.4), (500, 506.4)],
    [(500, 510), (544.7, 509.3), (545, 528), (543, 533), (500, 533.6), (500, 526.6), (538, 525.6), (538, 515.6), (500, 516)],
    (517, 518, 526, 523.8),
    [(549, 516.2), (578, 516.2), (571.8, 527), (549.5, 527)], (549, 509.8, 557, 515), (547, 497, 554, 503),
    (431, 477, 452, 481.3), (480.5, 476, 496.5, 481.3)]
NEIGHBOURS = [(422, 461, 435, 472), (417, 455, 426, 459), (457.5, 476, 470, 481.3), (457, 460, 465, 469), (489, 458, 496, 464),
              (502, 458, 507.5, 469), (511, 459, 516.5, 469), (501.5, 476, 511, 481.3), (496, 552.5, 508, 567)]
YARDS = [[(554, 452), (570, 443.5), (594, 443.5), (594, 452), (626, 455), (626, 486), (546, 487), (546, 471), (558, 465)],
         [(629, 455), (708, 462), (702, 490), (629, 484)]]


def outline(s):
    return s if isinstance(s, list) else [(s[0], s[1]), (s[2], s[1]), (s[2], s[3]), (s[0], s[3])]


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    across = {"square": 3.2, "wide": 4.6}[shape]       # km from side to side
    w, h = b.w, b.h
    half = across * 50
    left, top = 500 - half, 500 - half * h / w
    k = w / (2 * half)                                       # pixels of the finished picture to 10 m
    im = tl.satellite(LON, LAT, 5, WORK, "2025-12-30", "2026-12-30")
    g0 = tl.lum(im.resize((w, h), Image.BICUBIC, box=(left, top, 1000 - left, 1000 - top)))
    at = lambda q, s=k: ((q[0] - left) * s, (q[1] - top) * s)

    # the ground: four flat tones, kept quiet so that the halls and the rings stand out
    g = tl.soft(g0, k)
    a = tl.poster(g, [0.27, 0.43, 0.60], [p["g"], tl.mix(p["g"], p["q"], 0.45), tl.mix(p["g"], p["q"], 0.8),
                                          tl.mix(p["q"], p["s"], 0.25)])
    a = tl.clean(a, 13)

    # the yards: the picture's own light and dark strips, evened out from north to south
    yard = Image.new("L", (w, h))
    for y in YARDS:
        ImageDraw.Draw(yard).polygon([at(q) for q in y], fill=255)
    r = round(7 * k)
    c = np.cumsum(np.pad(g0, ((r, r), (0, 0)), "edge"), 0)
    strip = (c[2 * r:] - c[:-2 * r]) / (2 * r)
    pale = tl.soft(strip, k * 0.35) > tl.soft(strip, k * 2.2)
    yard = np.asarray(yard) > 127
    a[yard] = np.where(pale[..., None], tl.mix(p["q"], p["s"], 0.85), tl.mix(p["q"], p["s"], 0.42))[yard]
    b.ground(Image.fromarray(a).resize((w * tl.SS, h * tl.SS), Image.LANCZOS))

    # the buildings, each with a thin dark edge
    big = k * tl.SS
    for s in HALLS + NEIGHBOURS:
        pts = [at(q, big) for q in outline(s)]
        b.d.line(pts + pts[:2], fill=p["g"], width=round(2.2 * big), joint="curve")
    for shapes, colour in ((NEIGHBOURS, p["s"]), (HALLS, p["y"])):
        for s in shapes:
            b.d.polygon([at(q, big) for q in outline(s)], fill=colour)

    # the rings, at true distances: the same number of dots in each, one behind the other, so that they
    # also run outward in lines, spreading, shrinking and fading as they go
    n, dot = {"square": (72, 1), "wide": (56, 0.86)}[shape]
    for km in RINGS:
        t = (km - RINGS[0]) / (RINGS[-1] - RINGS[0])         # 0 at the first ring, 1 at the last
        colour = tl.mix(tl.mix(p["y"], p["m"], min(1, 1.1 * t)), p["g"], 0.4 * t)
        size = dot * (0.44 - 0.21 * t)
        radius = km * 100 * k / tl.U
        for i in range(n):
            turn = 2 * math.pi * (i + 0.5) / n
            x, y = b.cols / 2 + radius * math.cos(turn), b.rows / 2 + radius * math.sin(turn)
            if size < x < b.cols - size and size < y < b.rows - size:      # no half dots at the edge
                b.dot(x, y, size + 0.18, "g")
                b.dot(x, y, size, colour)
    return b.image()
