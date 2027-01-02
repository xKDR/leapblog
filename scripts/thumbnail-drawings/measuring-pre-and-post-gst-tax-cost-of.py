"""Measuring the tax cost of investment before and after the GST (November 2017).

Shows   An old machine with a slice cut off it. The slice goes to tax. The dots between the two are the part the
        tax used to take and no longer does.
Yellow  The slice that goes to tax after the GST (the goods and services tax of 2017).
Finding The new tax makes it cheaper to invest: "the GST leads to a fairly large drop in METRs at the all-India
        level, from 28% to 22%". The METR is the share of the return on a new investment that taxes take.
Numbers The yellow slice is 22 per cent of the width of the machine, and the dotted strip before it 6 per cent.
        In one field, electricity, the tax went up. The picture shows the all-India result only.
The real picture: Dynamo (PSF), an ink drawing made for the textbook publisher Pearson Scott Foresman and given to
the public domain, Wikimedia Commons. Its labels and arrows are taken off, and a few lines under them are redrawn.
https://commons.wikimedia.org/wiki/File:Dynamo_(PSF).png
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/11/measuring-pre-and-post-gst-tax-cost-of"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A dynamo, ink drawing by Pearson Scott Foresman, date not given, public domain, "
          "via Wikimedia Commons, changed.")
ALT = ("An old electric machine with a slice cut off its right side. The slice is yellow. A strip of small dots "
       "lies between the slice and the machine.")

WORK = tl.CACHE / "measuring-pre-and-post-gst-tax-cost-of"
S = tl.U * tl.SS
TAX, LESS = .22, .06
# on the picture, 1280 wide: the outline of the machine, the arrows over it, and the lines to draw again
BODY = [(34, 990), (100, 942), (92, 925), (94, 882), (114, 874), (126, 795), (240, 728), (244, 690), (290, 645), (316, 560), (318, 490),
        (308, 484), (290, 510), (262, 536), (150, 526), (116, 480), (114, 420), (130, 370), (160, 342), (270, 346), (306, 378), (340, 378), (392, 370),
        (412, 290), (450, 222), (510, 178), (584, 170), (600, 156), (586, 120), (612, 88), (638, 120), (626, 160), (640, 176), (710, 180),
        (768, 228), (790, 300), (850, 308), (890, 308), (906, 330), (940, 290), (962, 300), (972, 335), (986, 350), (1000, 400),
        (998, 428), (1022, 415), (1050, 417), (1072, 434), (1074, 422), (1096, 424), (1096, 450), (1124, 453), (1138, 480), (1138, 520),
        (1122, 557), (1082, 563), (1072, 566), (1076, 610), (1092, 660), (1130, 722), (1131, 708), (1170, 712), (1187, 728), (1190, 792),
        (1207, 808), (1207, 830), (1196, 854), (1036, 1054), (1000, 1071), (934, 1072), (850, 1188), (802, 1194), (790, 1206), (740, 1208), (718, 1196), (722, 1130),
        (720, 1100), (776, 1040), (786, 1020), (342, 950), (180, 1066), (134, 1068), (110, 1078), (66, 1072), (64, 1030), (50, 1008)]
ARROWS = [[(272, 178), (640, 262)], [(272, 178), (600, 366)], [(710, 85), (672, 150), (644, 225), (626, 320), (632, 400)],
          [(803, 185), (752, 240), (730, 300), (722, 352)], [(801, 190), (793, 250), (796, 300), (806, 350)],
          [(1135, 288), (905, 422)], [(122, 290), (178, 392)]]
HEADS = [[(630, 236), (690, 244), (712, 288), (640, 298)], [(566, 366), (596, 334), (618, 376)], [(152, 366), (190, 362), (186, 400)],
         [(694, 340), (752, 340), (724, 402)], [(774, 344), (830, 344), (812, 402)], [(606, 396), (662, 398), (642, 466)],
         [(800, 486), (846, 444), (874, 486)], [(636, 166), (668, 166), (664, 216), (644, 250)], [(582, 330), (600, 330), (600, 352), (582, 352)]]
REDRAW = [[(622, 173), (680, 178)], [(770, 445), (870, 449)], [(775, 460), (872, 464)], [(780, 474), (872, 478)], [(393, 372), (404, 318), (420, 268), (436, 238), (460, 208)], [(560, 372), (580, 300), (606, 238), (640, 200)], [(768, 226), (782, 262), (790, 300)],
          [(740, 236), (752, 262), (760, 300)]]


def machine(w):
    """The ink and the whole shape of the machine, w cells wide, without the labels and the arrows."""
    f = WORK / "sources" / "commons-dynamo-psf.png"
    im = (Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Dynamo (PSF).png", WORK, 1280)).convert("L")
    d = ImageDraw.Draw(im)
    for q in ARROWS:
        d.line(q, fill=255, width=17, joint="curve")
    for q in HEADS:
        d.polygon(q, fill=255)
    for q in REDRAW:
        d.line(q, fill=0, width=6, joint="curve")
    body = Image.new("L", im.size, 0)
    ImageDraw.Draw(body).polygon(BODY, fill=255)
    near = body.filter(ImageFilter.MaxFilter(13))
    k = w * S / (1208 - 34)
    size = (round(im.size[0] * k), round(im.size[1] * k))
    cut = (round(34 * k), round(86 * k), round(1209 * k), round(1212 * k))
    ink = im.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v < 128 else 0)
    ink = Image.composite(ink, Image.new("L", size, 0), near.resize(size)).crop(cut)
    return ink, body.resize(size).crop(cut)


# machine: left, top and width of the whole; gap: how far the slice has moved
LAYOUT = {"square": dict(at=(3.9, 9, 50), gap=6.4), "wide": dict(at=(13.5, 2.2, 32.6), gap=5)}


def draw(shape):
    b, l = tl.Board(shape, PAPER), LAYOUT[shape]
    x0, y0, w = l["at"]
    ink, body = machine(w)
    W, H = ink.size
    for a, z, colour, dx in ((0, 1 - TAX - LESS, "s", 0), (1 - TAX, 1, "y", l["gap"])):
        box = (round(a * W), 0, round(z * W), H)
        o = (round((x0 + dx) * S) + box[0], round(y0 * S))
        b.im.paste(b.p[colour], (*o, o[0] + box[2] - box[0], o[1] + H), body.crop(box))
        b.im.paste(b.p["m"], (*o, o[0] + box[2] - box[0], o[1] + H), ink.crop(box))
    solid = np.asarray(body) > 127
    for a, dx, side in ((1 - TAX - LESS, 0, -1), (1 - TAX, l["gap"], 1)):    # the cut faces
        col = solid[:, round(a * W)]
        ys = np.flatnonzero(col)
        x = x0 + dx + a * W / S
        b.box(x - (.3 if side < 0 else 0), y0 + ys[0] / S, .3, (ys[-1] - ys[0]) / S)
    mid = (1 - TAX - LESS) * W
    step = 1.4 * w / 50                                                      # the strip that is no longer taken
    cols = 2
    for i in range(cols):
        u = mid + (i + .5) / cols * LESS * W
        for j in range(int(H / S / step)):
            v = (j + .5) * step
            if solid[min(H - 1, int(v * S)), int(u)]:
                x = x0 + (mid / S) + l["gap"] / 2 + LESS * W / S / 2 + (i - .5) * step
                b.box(x - .3, y0 + v - .3, .6, .6)
    return b.image()
