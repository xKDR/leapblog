"""Thumbnail for "What's the meaning of a 250% change, SA annualised?" (2016-12-26).

Shows: a real early motor lorry above a chart of lorry sales. The black bar is October 2016 and the
yellow bar is November. The eleven dotted bars are the same small fall taken again and again, for a
year: that is what "annualised" means.

Yellow: November 2016, the one real fall. The article: "Seasonal adjustment gives SA levels for the
latest three months: September: 27,028; October 31,845 and November 27,049. This shows a month-on-month
decline (non-annualised) of 15.1% in November 2016", which is -195.9 when annualised.

The bars are to scale: each is 27,049 / 31,845 of the one before it.

The real picture: "Early lorry, Beacon Laundry, Crowborough", a postcard from before 1920, photographer
not known, public domain, Wikimedia Commons. Cut out and recoloured, and the lettering on its side is
painted over. https://commons.wikimedia.org/wiki/File:Early_lorry,_Beacon_Laundry,_Crowborough.JPG

Illustrative: the lorry is an English one of about a century earlier and stands for lorry sales in India.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2016/12/whats-meaning-of-250-change-sa"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("An early motor lorry in Crowborough, England, on a postcard from before 1920, photographer not known, public domain, "
          "via Wikimedia Commons, changed: the lettering is painted over.")
ALT = ("An old motor lorry above a bar chart: one black bar, a yellow bar a little lower, and then eleven "
       "dotted bars that go on falling in the same way.")

WORK = tl.CACHE / "whats-meaning-of-250-change-sa"
S = tl.U * tl.SS
FALL = 27049 / 31845

# traced on the postcard, 1280 wide
BODY = [(155, 207), (690, 205), (760, 211), (850, 231), (940, 257), (1022, 287), (999, 298), (997, 412), (1036, 418), (1040, 462),
        (1075, 456), (1108, 490), (1112, 512), (1140, 530), (1146, 560), (1160, 584), (1178, 592), (1172, 650), (1150, 656), (1136, 690),
        (1100, 712), (1060, 712), (900, 640), (862, 628), (616, 606), (600, 640), (560, 668), (520, 655), (495, 628), (440, 620),
        (330, 600), (298, 585), (300, 560), (218, 560), (216, 530), (152, 526)]
WHEELS = [(985, 658, 95, 102), (395, 610, 72, 86)]
SIGNS = [[(157, 222), (664, 222), (658, 560), (157, 524)], [(745, 448), (858, 452), (858, 522), (745, 522)]]
X0, Y0, X1, Y1 = 150, 204, 1180, 761

# lorry: x, the ground under it, width; bars: x, base, height of the first, width, pitch
LAYOUT = {"square": dict(lorry=(10.5, 30.2, 43), road=(4.6, 54.8), bars=(4.6, 57.6, 21.6, 3.2, 4.3), dot=.55),
          "wide": dict(lorry=(4, 29.8, 26), road=(3.5, 57), bars=(33.2, 29.8, 20.6, 1.6, 2.14), dot=.42)}


def lorry(b, x, foot, w):
    f = WORK / "sources" / "commons-early-lorry-beacon-laundry-crowborough.jpg"      # once fetched, no need to ask again
    im = Image.open(f).convert("RGB") if f.exists() else tl.commons("File:Early lorry, Beacon Laundry, Crowborough.JPG", WORK, 1280)
    k = w * S / (X1 - X0)
    size = (round((X1 - X0) * k), round((Y1 - Y0) * k))
    g = Image.fromarray((tl.lum(im) * 255).astype(np.uint8))
    d = ImageDraw.Draw(g)
    for p, v in zip(SIGNS, (40, 66)):
        d.polygon(p, fill=v)
    g = np.asarray(g.crop((X0, Y0, X1, Y1)).resize(size, Image.LANCZOS), np.float32) / 255
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.polygon([((u - X0) * k, (v - Y0) * k) for u, v in BODY], fill=255)
    for cx, cy, rx, ry in WHEELS:
        d.ellipse([(cx - rx - X0) * k, (cy - ry - Y0) * k, (cx + rx - X0) * k, (cy + ry - Y0) * k], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(5)).point(lambda v: 255 if v > 127 else 0)
    p = b.p
    tones = tl.clean(tl.poster(tl.soft(g, 4), (.215, .36, .53), (p["m"], tl.mix(p["m"], p["s"], .5), p["s"], p["q"])), 9)
    u, v = lambda a: x + (a - X0) * k / S, lambda a: foot - (Y1 - a) * k / S
    b.poly([(u(345), v(692)), (u(620), v(630)), (u(1150), v(690)), (u(1176), v(760)), (u(960), v(760))], "q")   # its shadow
    b.im.paste(Image.fromarray(tones), (round(x * S), round(foot * S - size[1])), mask)


def dotted(b, x, y, w, h, t):
    """The outline of a bar in small squares, open at its foot."""
    for (x0, y0), (x1, y1) in (((x, y), (x + w - t, y)), ((x, y), (x, y + h - t)), ((x + w - t, y), (x + w - t, y + h - t))):
        n = max(1, round(max(x1 - x0, y1 - y0) / (t * 2)))
        for i in range(n + 1):
            b.box(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, t, t)


def draw(shape):
    b, L = tl.Board(shape, PAPER), LAYOUT[shape]
    x, base, full, w, pitch = L["bars"]
    for i in range(13):
        h = full * FALL ** i
        if i < 2:
            b.box(x + i * pitch, base - h, w, h, "my"[i])
        else:
            dotted(b, x + i * pitch, base - h, w, h - .5, L["dot"])
    for y in {base, L["lorry"][1]}:
        b.box(L["road"][0], y, L["road"][1], .8)
    lorry(b, L["lorry"][0], L["lorry"][1] + .2, L["lorry"][2])
    return b.image()
