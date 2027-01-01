"""Thumbnail for "An incomplete guideline: Enabling India's health facilities to cope with disasters"
(28 December 2018).

Shows: a real Indian hospital with flood water up to its doors, its rooms lit, and a medical cross.

Yellow: the rooms inside and their light on the water, the part of a hospital that the plans say least
about. The article: "Non-structural indicators are the least addressed in all documents."

The real picture: Lady Dufferin Native Hospital, Fatehpur, India. Photograph by an unknown photographer,
undated, public domain, Wikimedia Commons, File:Lady Dufferin Native Hospital. Fattehpur (Fatehpur).
India - DPLA - f596b45bc6d88757fe1a59389fe27970.jpg.

Illustrative: the water, the light and the cross are drawn. We know of no flood at this hospital; it stands
for old hospitals such as the 125 year old one the article says was ruined in the Kerala floods. The building
carries the date 1892 (Commons description); the year of the photograph is not recorded."""
import pathlib
import sys
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/12/an-incomplete-guideline-enabling-indias"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Lady Dufferin Native Hospital, Fatehpur, India. Photograph by an unknown photographer, undated, public domain, via Wikimedia Commons, changed."
ALT = "An old Indian hospital standing in flood water, with yellow light in its doorways and a medical cross above it."
WORK = tl.CACHE / "an-incomplete-guideline-enabling-indias"

def cross(b, cx, cy, arm, k):
    b.box(cx - arm / 2, cy - arm * 1.5, arm, arm * 3, k)
    b.box(cx - arm * 1.5, cy - arm / 2, arm * 3, arm, k)


NAME = "File:Lady Dufferin Native Hospital. Fattehpur (Fatehpur). India - DPLA - f596b45bc6d88757fe1a59389fe27970.jpg"
# Positions below are in thousandths of the photograph's width.
ARCHES = ((154, 226, 411, 440), (361, 414, 372, 401), (572, 643, 390, 425), (666, 734, 394, 425), (753, 814, 396, 426))   # left, right, top, springing
DIM = ()                                                # openings seen from the side stay dark
ROOF = ([(70 + x / 4, 200 + y / 4) for x, y in (
            (90, 1240), (90, 850), (65, 822), (143, 683), (172, 680), (172, 640), (270, 640), (272, 680), (542, 683), (540, 405), (520, 400), (505, 380),
            (527, 345), (527, 298), (560, 295), (690, 150), (685, 118), (710, 86), (852, 98), (855, 133), (1258, 160), (1282, 143), (1410, 153),
            (1412, 190), (1640, 210))]
        + [(480 + x / 4, 200 + y / 4) for x, y in (
            (115, 214), (148, 193), (260, 200), (264, 232), (565, 250), (600, 235), (700, 241), (704, 275), (965, 292), (1005, 271), (1096, 278),
            (1098, 332), (1124, 338), (1122, 352), (1060, 356), (1200, 376), (1212, 405), (1198, 412), (1196, 488), (1380, 497), (1380, 475), (1440, 465),
            (1538, 474), (1540, 535), (1566, 540), (1560, 558), (1535, 580), (1535, 625), (1528, 640), (1528, 1240))])


NAME = "File:Lady Dufferin Native Hospital. Fattehpur (Fatehpur). India - DPLA - f596b45bc6d88757fe1a59389fe27970.jpg"
# Positions below are in thousandths of the photograph's width.
ARCHES = ((154, 226, 411, 440), (361, 414, 372, 401), (572, 643, 390, 425), (666, 734, 394, 425), (753, 814, 396, 426))   # left, right, top, springing
DIM = ()                                                # openings seen from the side stay dark
ROOF = ([(70 + x / 4, 200 + y / 4) for x, y in (
            (90, 1240), (90, 850), (65, 822), (143, 683), (172, 680), (172, 640), (270, 640), (272, 680), (542, 683), (540, 405), (520, 400), (505, 380),
            (527, 345), (527, 298), (560, 295), (690, 150), (685, 118), (710, 86), (852, 98), (855, 133), (1258, 160), (1282, 143), (1410, 153),
            (1412, 190), (1640, 210))]
        + [(480 + x / 4, 200 + y / 4) for x, y in (
            (115, 214), (148, 193), (260, 200), (264, 232), (565, 250), (600, 235), (700, 241), (704, 275), (965, 292), (1005, 271), (1096, 278),
            (1098, 332), (1124, 338), (1122, 352), (1060, 356), (1200, 376), (1212, 405), (1198, 412), (1196, 488), (1380, 497), (1380, 475), (1440, 465),
            (1538, 474), (1540, 535), (1566, 540), (1560, 558), (1535, 580), (1535, 625), (1528, 640), (1528, 1240))])


# the building's left, top and width; the cross's middle and arm; the post's top and height (cells)
LAYOUT = {"square": (3.6, 20.4, 58.6, (11.4, 4.4), (17, 8)), "wide": (9.4, 10.4, 46, (5.2, 2.5), (8, 7))}
FOAM = {"square": ((4, 56, 5), (16, 59, 3), (27, 56.5, 6), (41, 59.4, 4), (53, 56, 6)),
        "wide": ((2, 31, 5), (19, 33.6, 4), (31, 30.4, 4), (55, 33, 5), (57.5, 29.4, 4))}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, S = b.p, tl.U * tl.SS
    b.box(0, 0, b.cols, b.rows, "q")
    im = tl.commons(NAME, WORK, 1920)
    k = im.size[0] / 1000
    left, top, right, bottom = 70, 200, 880, 510
    X0, Y0, WIDE, (cy, arm), (py, ph) = LAYOUT[shape]
    sc = WIDE / 58.6
    LEVEL = Y0 + 20.6 * sc
    w = round(WIDE * S)
    h = round(w * (bottom - top) / (right - left))
    im = im.crop((round(left * k), round(top * k), round(right * k), round(bottom * k))).resize((w, h), Image.LANCZOS)
    g = tl.soft(tl.lum(im), 3)
    at = lambda x, y: ((x - left) / (right - left) * w, (y - top) / (right - left) * w)
    out = tl.poster(g, (.24, .46, .70), (p["m"], tl.mix(p["m"], p["s"], .55), p["s"], p["g"]))
    for x0, y0, x1, y1 in DIM:
        (a, c), (d, e) = at(x0, y0), at(x1, y1)
        part = out[round(c):round(e), round(a):round(d)]
        part[g[round(c):round(e), round(a):round(d)] < .42] = p["y"]
    art = Image.fromarray(tl.clean(out, 9))
    d = ImageDraw.Draw(art)
    for x0, x1, t, spring in ARCHES:                      # the rooms inside
        (a, c), (e, f) = at(x0, t), at(x1, spring)
        d.ellipse([a, c, e, 2 * f - c], fill=p["y"]); d.rectangle([a, f, e, h], fill=p["y"])
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([at(*q) for q in ROOF], fill=255)
    b.box(31.4, py, 1.2, ph, "m")
    b.im.paste(art, (round(X0 * S), round(Y0 * S)), m)
    # the water, and the light of the rooms in it
    b.box(0, LEVEL, 64, b.rows - LEVEL, "m")
    for i in range(8):                                    # two small steps to a wave
        b.box(i * 8 + 1, LEVEL - .6, 6, .6, "m"); b.box(i * 8 + 2.6, LEVEL - 1.2, 2.8, .6, "m")
    u = lambda x: X0 + (x - left) / (right - left) * WIDE
    for x0, x1, t, spring in ARCHES:
        for j in range(5):
            n = (u(x1) - u(x0)) * (1, .8, .6, .4, .2)[j]
            b.box((u(x0) + u(x1)) / 2 - n / 2, LEVEL + (2 + j * 2.1) * sc * (1 if shape == "square" else .85), n, .8 * sc, "y")
    for x, y, n in FOAM[shape]:
        b.box(x, y, n, .7, "s")
    cross(b, 32, cy, arm, "m")
    return b.image()
