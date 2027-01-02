"""Thumbnail for "Should we be uploading FIRs on the internet?" (2017-01-06).

Shows: a web browser with a police report open in it. Real old handcuffs lie on the report, and five
mouse pointers are on it.

Yellow: the report, a first information report (FIR), which anyone can now open. The article: "once the
FIR is online, anyone can search for this information ... and use it as a tool of harassment and
blackmail."

The real picture: "Houdini's Handcuffs", a pair of handcuffs shown in the McCord Museum, Montreal.
Photograph by Kaldari, 2017, CC0, Wikimedia Commons. Cut out along their edge and recoloured.
https://commons.wikimedia.org/wiki/File:Houdini%27s_Handcuffs.jpg

Illustrative: the report is invented, its lines are blocks and it copies no real one. The handcuffs
stand for an accusation of crime and are not in the article. Five pointers is not a count.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/01/should-we-be-uploading-firs-on-internet"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Handcuffs of Harry Houdini, McCord Museum, Montreal. Photograph by Kaldari, 2017, CC0, via Wikimedia Commons, changed.")
ALT = "Old handcuffs lying on a yellow police report that is open in a web browser, with five mouse pointers on it."

WORK = tl.CACHE / "should-we-be-uploading-firs-on-internet"
S = tl.U * tl.SS

# the edge of the handcuffs, traced on a copy 1280 wide, and the two openings in them
SOLID = [[(250, 147), (330, 150), (385, 168), (425, 170), (455, 188), (478, 193), (510, 190), (540, 205), (570, 255), (594, 268), (592, 300),
          (580, 312), (520, 395), (522, 450), (515, 570), (490, 640), (440, 720), (400, 790), (350, 815), (270, 838), (235, 832),
          (200, 810), (165, 760), (130, 690), (100, 600), (86, 500), (95, 445), (118, 405), (125, 350), (150, 260), (175, 205), (205, 165)],
         [(515, 340), (545, 305), (580, 308), (610, 332), (632, 360), (660, 355), (690, 365), (697, 400), (700, 470), (725, 490), (735, 520),
          (725, 560), (690, 588), (640, 580), (620, 600), (580, 608), (548, 580), (545, 500), (552, 440), (572, 417), (530, 395)],
         [(760, 180), (820, 182), (900, 178), (950, 175), (1000, 188), (1050, 215), (1110, 270), (1160, 330), (1200, 400), (1213, 435),
          (1205, 460), (1170, 480), (1160, 510), (1120, 545), (1060, 575), (1005, 605), (945, 608), (870, 575), (800, 520), (745, 480),
          (700, 470), (695, 380), (662, 340), (668, 310), (690, 280), (705, 235), (730, 200)]]
OPEN = [[(270, 195), (312, 215), (310, 260), (325, 295), (350, 325), (378, 332), (395, 365), (408, 420), (412, 500), (405, 580), (385, 640),
         (355, 670), (345, 650), (310, 590), (285, 530), (265, 460), (250, 407), (228, 402), (232, 340), (245, 270), (262, 215)],
        [(740, 262), (790, 258), (850, 275), (905, 315), (960, 375), (1000, 420), (1030, 470), (1050, 515), (1058, 528), (1040, 533),
         (980, 520), (920, 490), (860, 440), (800, 380), (790, 365), (797, 330), (780, 300), (745, 282)]]
X0, Y0, X1, Y1 = 80, 140, 1220, 845                                      # the part of the photograph with the handcuffs in it

# at: the tip of each pointer; k: their size
LAYOUT = {"square": dict(win=(5, 5.5, 54, 53), bar=6, page=(9.5, 15, 45, 35.8), cuffs=(11, 21.2, 42), rows=(.42, .78),
                         at=[(10.6 + i * 9.8, 47.6) for i in range(5)], k=.92),
          "wide": dict(win=(3.5, 2.8, 57, 30.4), bar=4.4, page=(6.5, 9.4, 36, 21.6), cuffs=(8.3, 10.8, 32), rows=(),
                       at=[(45.4, 9.8), (53, 9.8), (49.2, 17.4), (45.4, 25), (53, 25)], k=.74)}


def handcuffs(b, x, y, w):
    f = WORK / "sources" / "commons-houdini-s-handcuffs.jpg"             # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Houdini's Handcuffs.jpg", WORK, 1280)
    k = w * S / (X1 - X0)
    size = (round((X1 - X0) * k), round((Y1 - Y0) * k))
    a = np.asarray(im.crop((X0, Y0, X1, Y1)).resize(size, Image.LANCZOS), np.float32) / 255
    g = tl.soft(np.clip(a[..., 1] * .8 + a[..., 2] * .2, 0, 1), 4)       # the red cloth and its reflections fall away
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    for shapes, v in ((SOLID, 255), (OPEN, 0)):
        for p in shapes:
            d.polygon([((u - X0) * k, (t - Y0) * k) for u, t in p], fill=v)
    mask = mask.filter(ImageFilter.GaussianBlur(7)).point(lambda v: 255 if v > 127 else 0)
    halo = mask.filter(ImageFilter.MaxFilter(21))
    at = (round(x * S), round(y * S))
    tones = tl.clean(tl.poster(g, (.20, .36, .56), (b.p["m"], tl.mix(b.p["m"], b.p["s"], .45), b.p["s"], b.p["g"])), 9)
    b.im.paste(b.p["y"], at, halo)
    b.im.paste(Image.fromarray(tones), at, mask)


def pointer(b, x, y, k):
    """A mouse pointer with its tip at x, y."""
    pts = [(x + k * u, y + k * v) for u, v in ((0, 0), (0, 7.6), (1.9, 5.9), (3.1, 8.7), (4.6, 8.05), (3.4, 5.3), (5.9, 5.1))]
    b.line(pts + pts[:2], 1.5 * k, "g")
    b.poly(pts, "m")


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    x, y, w, h = L["win"]
    b.box(x, y, w, h)
    b.box(x + .9, y + L["bar"], w - 1.8, h - L["bar"] - .9, "g")
    m = y + L["bar"] / 2
    for i in range(3):
        b.dot(x + 3 + i * 2.6, m, .8, "g" if i else "y")
    b.box(x + 12, m - 1.2, w - 15, 2.4, "s")
    px, py, pw, ph = L["page"]
    b.box(px, py, pw, ph, "y")
    for i, part in enumerate(L["rows"]):                                 # the heading and first line of the report
        b.box(px + 2.4, py + 2.2 + i * 2.2, (pw - 4.8) * part, 1.0, "m")
    handcuffs(b, *L["cuffs"])
    for p in L["at"]:
        pointer(b, *p, L["k"])
    return b.image()
