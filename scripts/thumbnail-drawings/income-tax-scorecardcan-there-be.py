"""Thumbnail for "Income tax scorecard: Can there be a holistic view of the Budget proposals?" (2020-02-28).

Shows: a leather briefcase, the sign of Budget day, and the seven scores the article gives the Finance
Bill 2017. The dotted outline shows how far the first falls short of the best. In the wide picture the
scores stand beside the case instead of above it.

Yellow: the lowest score, transparency. The article: "The provisions perform poorly on the transparency
parameter." The scores are read from its figure 02-impact-parameter-wise-score.jpg: transparency 19.4,
simplicity 68.4, stability 64.3, discretion 63.3, tax base 49.4, tax rates 50.2, taxpayers 50.7. The
order of the bars here is not the order of that figure.

The real picture: a briefcase made by Veljekset Astrom Oy, Finland, 1939. Photographer not named, JOKA
Press Photo Archive, Finnish Heritage Agency, CC BY 4.0, Wikimedia Commons. Cut out, in flat tones; the
left catch, half in shadow, takes the picture of the right one.
https://commons.wikimedia.org/wiki/File:A_briefcase_manufactured_by_Veljekset_%C3%85str%C3%B6m_Oy_1939_(JOKAKAL3B-5158).tif

Illustrative: the case stands for Budget day and is not one that an Indian finance minister carried.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/02/income-tax-scorecardcan-there-be"
PAPER = "blush"
KIND = "real picture"
CREDIT = "A briefcase made by Veljekset Åström Oy, Finland, 1939. Photographer not named, JOKA Press Photo Archive, Finnish Heritage Agency, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "A leather briefcase with seven bars of scores, the first and far the shortest in yellow under a dotted outline."

WORK = tl.CACHE / "income-tax-scorecardcan-there-be"

# transparency, simplicity, stability, discretion, base, rates, taxpayers: per cent, from the article's chart
SCORES = (19.4, 68.4, 64.3, 63.3, 49.4, 50.2, 50.7)


CASE = [(519, 480), (530, 420), (560, 398), (748, 391), (748, 378), (860, 372), (920, 376), (960, 372), (1030, 374), (1110, 366), (1224, 372),
        (1440, 370), (1462, 375), (1474, 400), (1474, 1190), (1462, 1214), (1440, 1217), (1020, 1160), (1000, 1168), (910, 1160), (895, 1130),
        (530, 1103), (519, 1085), (549, 708), (520, 695)]


def briefcase(p, w):
    """The briefcase of 1939 cut out of its photograph, in flat tones, w drawing pixels wide."""
    im = tl.commons("File:A briefcase manufactured by Veljekset Åström Oy 1939 (JOKAKAL3B-5158).tif", WORK, 1920)
    g = tl.lum(im)
    keep = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(keep)
    d.polygon(CASE, fill=255)
    M = np.asarray(keep).copy()
    M[275:380, 800:1142] = np.maximum(M[275:380, 800:1142], ((tl.soft(g, 1.5)[275:380, 800:1142] < .48) * 255).astype(np.uint8))
    box = (516, 272, 1478, 1220)
    size = (w, round(w * (box[3] - box[1]) / (box[2] - box[0])))
    fit = lambda arr, r: np.asarray(Image.fromarray(arr).crop(box).resize(size, Image.BICUBIC).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
    g8 = (g * 255).astype(np.uint8)
    leather, metal = fit(g8, 24), fit(g8, 2.5)
    dark = tl.mix(p["m"], p["s"], .3)
    k = w / (box[2] - box[0])
    at = lambda pts: [((x - box[0]) * k, (y - box[1]) * k) for x, y in pts]
    im = Image.fromarray(tl.poster(leather, (.27,), (p["m"], dark)))
    d = ImageDraw.Draw(im)                                   # the strap, and the seams drawn along their own places
    strap = [(921, 377), (901, 580), (878, 588), (880, 690), (902, 700), (901, 1131), (910, 1160), (1000, 1168), (1010, 1165), (997, 700),
             (1013, 690), (1013, 590), (991, 590), (991, 480), (1029, 375)]
    d.polygon(at(strap), fill=p["m"])
    for pts in (strap + strap[:1], [(520, 695), (548, 707), (878, 716)], [(1013, 724), (1405, 743), (1428, 735), (1440, 700), (1446, 372)],
                [(1421, 744), (1421, 1210)]):
        d.line(at(pts), fill=p["s"], width=round(6 * k), joint="curve")
    for x, y in ((946, 728), (945, 802), (944, 952), (938, 1031), (937, 1109)):
        (x, y), r = at([(x, y)])[0], 7 * k
        d.ellipse([x - r, y - r, x + r, y + r], fill=p["s"])
    out = np.array(im)
    top = round((392 - box[1]) * k)                          # the handle keeps the tones of the photograph
    hand = tl.poster(metal, (.2,), (p["m"], dark))
    out[:top] = hand[:top]
    locks = Image.new("L", size, 0); d = ImageDraw.Draw(locks)
    d.polygon(at([(1198, 664), (1225, 672), (1250, 705), (1252, 745), (1268, 790), (1256, 868), (1172, 862), (1156, 800), (1168, 750), (1160, 705)]), fill=255)
    L = np.asarray(locks) > 127
    shine = tl.poster(metal, (.2, .42), (p["m"], p["s"], p["g"]))
    out[L] = shine[L]
    # the left catch is half in shadow: it takes the picture of the right one
    (x0, y0), (x1, y1), (u0, v0), (u1, v1) = (tuple(map(round, q)) for q in at([(1154, 662), (1270, 870), (660, 646), (766, 836)]))
    pick = lambda q, how: np.asarray(Image.fromarray(q[y0:y1, x0:x1]).resize((u1 - u0, v1 - v0), how))
    here = pick((L * 255).astype(np.uint8), Image.BICUBIC) > 127
    out[v0:v1, u0:u1][here] = pick(out, Image.NEAREST)[here]
    return Image.fromarray(tl.clean(out, 9)), Image.fromarray(M).crop(box).resize(size, Image.LANCZOS)


# the case: width and left in cells, and its foot; the bars: left, width, step and height of the best score, how far
# their foot is above the case (None: they stand on the case's foot), and where the dots of the outline's top fall
LAYOUT = {"square": (41, 11.5, 59.5, 11.5, 5, 6, 13, 1.4, (1.4, 2.8), 6),
          "wide": (27, 2.5, 31.5, 32.5, 3.8, 4.3, 24, None, (1.5,), 12)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    w, left, foot, x0, bar, step, best, above, inner, dots = LAYOUT[shape]
    art, m = briefcase(b.p, w * 50)
    top = foot - art.height / 50
    b.im.paste(art, (round(left * 50), round(top * 50)), m)
    base = foot if above is None else top - above
    for i, v in enumerate(SCORES):
        h = best * v / 68.4
        b.box(x0 + i * step, base - h, bar, h, "y" if i == 0 else "m")
    pitch = 1.5 if shape == "square" else (best - best * 19.4 / 68.4) / dots
    for j in range(1, dots + 1):                             # how far the first falls short of the best
        y = base - best * 19.4 / 68.4 - j * pitch
        b.box(x0, y, .8, .8, "m"); b.box(x0 + bar - .8, y, .8, .8, "m")
    for dx in inner:
        b.box(x0 + dx, y, .8, .8, "m")
    return b.image()
