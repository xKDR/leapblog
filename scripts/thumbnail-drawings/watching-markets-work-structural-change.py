"""Thumbnail for "Watching markets work: Structural change in the Nifty implied volatility" (2018-09-29).

Shows: a real drum seismograph, the machine that records earthquakes. Across its drum runs the Nifty's
implied volatility, month by month from June 2001 to May 2018. The machine's own earthquake record is
still there, pale, behind it. In the wide picture a pale band stands for the table it stands on.

Yellow: the last phase, from June 2012: the calm. The article: "The final period is one of calm, starting
from Jun 2012 onwards, where IV has averaged a level of 15.2%." The second period, the crisis, averaged 35.4%.

The real picture: drum seismograph with the record of the Bay of Plenty earthquake of 2 March 1987, Faraday
Museum of Technology, Napier, New Zealand. Photograph by Daderot, 2024, CC0, Wikimedia Commons. The maker's
name, the labels and the museum's card are left out.
https://commons.wikimedia.org/wiki/File:Seismograph_with_record_of_Bay_of_Plenty_earthquake,_March_2,_1987_-_Faraday_Museum_of_Technology_-_Napier,_NZ_-_DSC05509.jpg

Not verified exactly: the 204 monthly values below were read off the article's chart
(01-nifty50-iv-breakdates-monthly.png) by computer, so a month may be out by a point or so.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/09/watching-markets-work-structural-change"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Drum seismograph, Faraday Museum of Technology, Napier, New Zealand. Photograph by Daderot, 2024, CC0, via Wikimedia Commons, changed."
ALT = "A drum seismograph whose paper carries a line of market volatility, its last and calmest stretch in yellow."
WORK = tl.CACHE / "watching-markets-work-structural-change"

# monthly implied volatility, June 2001 to May 2018, read off the article's own chart
IV = [20.2, 12.7, 16.3, 19.4, 22.0, 23.4, 24.4, 22.8, 21.3, 18.6, 15.7, 21.8, 19.2, 17.0, 16.7, 14.7, 15.8,
      16.2, 17.4, 18.1, 18.7, 16.5, 15.5, 16.9, 18.1, 20.7, 24.4, 25.9, 28.4, 25.1, 20.8, 26.6, 30.4, 25.0,
      33.5, 42.9, 36.0, 28.3, 23.9, 18.8, 18.7, 17.3, 20.3, 23.8, 20.7, 18.1, 20.0, 18.2, 17.3, 18.3, 18.7,
      21.5, 25.6, 23.1, 21.4, 20.3, 19.5, 21.9, 33.8, 43.5, 55.0, 41.5, 31.3, 24.2, 18.5, 20.4, 22.1, 23.6,
      28.7, 33.9, 29.8, 25.5, 18.9, 23.8, 27.4, 31.2, 36.7, 30.0, 34.7, 42.1, 48.8, 41.7, 34.7, 28.4, 35.3,
      41.3, 34.9, 48.2, 59.0, 70.1, 52.3, 45.7, 40.8, 35.7, 43.6, 49.4, 40.6, 36.5, 34.4, 28.7, 25.9, 24.3,
      22.6, 25.2, 22.7, 17.9, 21.1, 24.8, 20.4, 17.3, 15.3, 18.3, 20.2, 19.2, 17.9, 20.2, 24.0, 20.6, 19.3,
      18.1, 17.7, 21.0, 24.7, 27.2, 25.6, 24.9, 24.5, 22.4, 23.8, 22.0, 19.5, 20.8, 20.7, 17.1, 15.2, 15.1,
      14.1, 13.5, 13.1, 13.4, 14.1, 14.2, 15.0, 16.7, 17.0, 19.2, 22.3, 26.4, 21.9, 19.3, 17.1, 15.8, 15.3,
      19.9, 24.6, 21.4, 18.8, 14.6, 13.2, 12.3, 13.5, 12.1, 14.3, 19.1, 17.0, 14.7, 16.4, 18.3, 16.1, 14.7,
      19.5, 23.0, 18.0, 14.5, 15.7, 18.0, 19.9, 17.4, 16.1, 15.4, 15.0, 14.0, 13.3, 13.6, 14.8, 16.1, 14.5,
      13.8, 12.7, 11.5, 10.6, 9.7, 9.9, 10.6, 11.5, 10.9, 10.7, 11.9, 12.4, 13.4, 14.5, 13.6, 12.7, 11.9]
CUTS = (58, 98, 132, 204)                       # April 2006, August 2009, June 2012, the end
# the photograph's units to drawing pixels, where it sits, and the widths of the line
LAYOUT = {"square": (2.0, 210, 60, 26, 44), "wide": (1.148, 808, 8, 17, 29)}

SEISMO = ("File:Seismograph with record of Bay of Plenty earthquake, March 2, 1987 - Faraday Museum of Technology - "
          "Napier, NZ - DSC05509.jpg")
# outlines in the photograph, in units of 1/1400 of its width
PAPER_EDGE = [(128, 224), (1236, 231), (1290, 310), (1322, 410), (1338, 540), (1342, 660), (1334, 800), (1312, 940), (1274, 1070), (1212, 1172),
              (204, 1178), (150, 1118), (104, 1000), (68, 830), (46, 660), (48, 520), (68, 380), (98, 280)]
RIM = [(120, 222), (1246, 229), (1308, 300), (1350, 410), (1371, 540), (1375, 660), (1368, 800), (1342, 940), (1300, 1070), (1236, 1174),
       (170, 1178), (110, 1090), (62, 960), (28, 810), (10, 650), (16, 510), (42, 370), (80, 262)]
STAND = [(232, 1176), (1168, 1172), (1168, 1422), (238, 1436)]
FEET = ([(168, 1172), (232, 1176), (238, 1436), (204, 1508), (160, 1500)], [(1162, 1168), (1226, 1174), (1244, 1260), (1224, 1494), (1180, 1484), (1166, 1422)])
ARM = [(529, 92), (541, 54), (560, 54), (562, 94), (624, 92), (624, 80), (638, 80), (638, 92), (706, 92), (708, 54), (726, 56), (728, 226), (527, 226)]


def rounded(pts, split, n=14):
    """The outline with its two bulging sides smoothed and its top and bottom straight; the left side starts at `split`."""
    out = []
    for side in (pts[1:split], pts[split:] + pts[:1]):
        p = np.array([side[0], *side, side[-1]], float)
        for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
            for t in np.linspace(0, 1, n):
                out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    b.box(0, 0, b.cols, b.rows, "q")
    k, ox, oy, thin, thick = LAYOUT[shape]
    im = tl.commons(SEISMO, WORK, 1920)
    if shape == "wide":                           # the table it stands on, in the photograph's place
        b.box(0, 30.2, 64, 5.8, "s")
    w = round(1400 * k)
    im = im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)
    arr = np.asarray(b.im).copy()
    g = tl.lum(im).copy()
    for x, xx, y, yy, up in ((850, 1052, 538, 632, 165), (292, 722, 1078, 1134, 68)):     # the record's two labels: ruled lines from above
        y, yy, x, xx, up = (round(v * k) for v in (y, yy, x, xx, up))
        g[y:yy, x:xx] = g[y - up:yy - up, x:xx]
    at = lambda pts: [(x * k + ox, y * k + oy) for x, y in pts]

    def lay(pts, tones):
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in pts], fill=255)
        h, w2 = min(g.shape[0], arr.shape[0] - oy), min(g.shape[1], arr.shape[1] - ox)
        m = np.asarray(m)[:h, :w2] > 127
        arr[oy:oy + h, ox:ox + w2][m] = tones[:h, :w2][m]
    flat = lambda c: np.broadcast_to(np.array(p[c], np.uint8), g.shape + (3,))
    dark = tl.mix(p["m"], p["s"], .45)
    machine = tl.clean(tl.poster(tl.soft(g, 3), (.3, .43, .72), (p["m"], dark, p["s"], p["g"])), 9)
    for part in (ARM, *FEET):
        lay(part, flat("m"))
    lay(STAND, machine)
    for x, y, xx, yy in ((800, 1246, 1168, 1410), (256, 1250, 452, 1276), (480, 1250, 560, 1268), (680, 1250, 728, 1266), (594, 1290, 634, 1324),
                         (262, 1290, 322, 1316), (262, 1362, 318, 1400), (402, 1290, 450, 1400)):
        lay([(x, y), (xx, y), (xx, yy), (x, yy)], flat("s"))                    # the maker's name and the labels are left out
    lay(rounded(RIM, 10), flat("s"))
    record = tl.poster(tl.soft(g, 1.5) / np.maximum(tl.soft(g, 45), .2), (.80,), (p["q"], p["g"]))
    lay(rounded(PAPER_EDGE, 10), flat("g"))
    lay([(150, 240), (1215, 240), (1224, 660), (1210, 1000), (1140, 1160), (270, 1160), (190, 1000), (160, 690)], record)
    b.ground(arr)
    d = b.d
    x0, x1, base, up = 130, 1252, 1020, 10
    X = lambda i: x0 + (x1 - x0) * i / (len(IV) - 1)
    line = at([(X(i), base - v * up) for i, v in enumerate(IV)])
    for part, col, wide in ((line[:CUTS[2] + 1], "m", thin), (line[CUTS[2]:], "y", thick)):
        d.line(part, fill=p[col], width=wide, joint="curve")
        for x, y in part:
            d.ellipse([x - wide / 2, y - wide / 2, x + wide / 2, y + wide / 2], fill=p[col])
    return b.image()
