"""Loan waivers as fresh start in bankruptcy (12 March 2018).

Shows   A young bean plant, from an old pencil drawing, grows up out of a page of struck-out debts.
Yellow  The new growth above the ground: the fresh start.
Finding Bankruptcy law can wipe out a poor farmer's debts when the farmer asks, while the default stays on record. "Thus, the
        fresh start process provides full waiver to the farmer, while containing moral hazard through a record of default."
        So the debts are struck out, and they are still there under the ground.
Picture Germinating broad bean, coloured pencil drawing by Helen Cowell, undated, Wellcome Collection (V0043495). CC BY 4.0,
        Wikimedia Commons: File:Germinating seeds and seedlings of broad bean and goosegrass Wellcome V0043495.jpg
        The Commons page names the artist as "H. Cowell", with "Helen Cowell" among the keywords.
Changed in the picture  One seedling is taken from a sheet of several, cut to flat colours and given an outline.
Illustrative  The five debts, their lengths and their amounts. The plant is a broad bean, not a crop the article names.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOLDER = "2018/03/loan-waivers-as-fresh-start-in"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Germinating broad bean. Coloured pencil drawing by Helen Cowell, undated, Wellcome Collection, CC BY 4.0, "
          "via Wikimedia Commons, changed.")
ALT = "A bean seedling with a yellow stem and leaves grows out of ground that holds five struck-out debts."
WORK = thumblib.CACHE / "loan-waivers-as-fresh-start-in"
S = thumblib.U * thumblib.SS
TOP, LEVEL = 130, 36.2                                       # in the square: the plant's top, in drawing pixels, and the ground, in cells


def seedling(b, edge=17):
    """The plant in the paper's colours and its mask, 1440 x 3360; yellow above the ground. edge: the outline's width."""
    im = thumblib.commons("File:Germinating seeds and seedlings of broad bean and goosegrass Wellcome V0043495.jpg", WORK, 1920)
    k = im.width / 960                                       # positions below are on a copy 960 wide, doubled
    w, h = 1440, 3360
    im = im.crop([round(v * k) for v in (310, 870, 610, 1570)]).resize((w, h), Image.LANCZOS)
    q = w / 600

    def mask(*pts):
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).polygon([(x * q, y * q) for x, y in pts], fill=255)
        return np.asarray(m) > 127
    g = thumblib.soft(thumblib.lum(im), 5)
    stem = mask((186, 190), (222, 190), (222, 260), (236, 400), (262, 560), (296, 690), (330, 730), (366, 770), (372, 800), (330, 830),
                (300, 800), (250, 790), (172, 800), (166, 785), (180, 748), (215, 722), (248, 712), (236, 640), (212, 520), (198, 400), (192, 280))
    leaves = mask((60, 45), (120, 80), (168, 140), (200, 118), (222, 150), (250, 90), (320, 45), (318, 110), (280, 165), (222, 205), (180, 205), (110, 160), (70, 110))
    seed = mask((160, 800), (190, 765), (300, 765), (332, 830), (332, 960), (290, 990), (200, 985), (160, 920))
    roots = mask((326, 790), (385, 770), (510, 900), (540, 1010), (420, 1060), (392, 1160), (374, 1215), (358, 1120), (300, 1090), (326, 900))
    out = np.zeros((h, w, 3), np.uint8)
    out[:] = b.p["g"]
    dark = g < .70
    lf = leaves & (g < .66)
    out[lf] = b.p["y"]
    st = stem & ~lf
    above = np.arange(h)[:, None] < LEVEL * S - TOP
    out[st] = b.p["g"]
    out[st & (g < .66)] = b.p["s"]
    out[st & above] = b.p["y"]
    lf &= thumblib.soft(lf.astype(np.float32), 12) > .2      # whole leaves, no crumbs
    grown = st | lf
    out[grown & ~(np.asarray(Image.fromarray((grown * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(edge))) > 127)] = b.p["m"]
    sd = seed & (g < .42)
    rt = roots & dark & ~sd & (thumblib.soft(dark.astype(np.float32), 14) > .25)
    out[sd | rt] = b.p["m"]
    return Image.fromarray(out), Image.fromarray(((lf | st | sd | rt) * 255).astype(np.uint8))


DEBTS = [(13, 3), (11, 2), (14, 3), (9, 2), (12, 3)]         # the length of the name, the number of coins


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    square = shape == "square"
    soil = LEVEL if square else 20.6
    b.box(0, soil, 64, b.rows - soil, "q")
    b.box(0, soil, 64, 1 if square else .8, "m")
    for i, (n, c) in enumerate(DEBTS):
        if square:
            y = soil + 4 + i * 4.7
            b.box(5, y, n, 1.9, "s")
            for j in range(c):
                b.box(57.3 - j * 3, y, 1.9, 1.9, "s")
            b.box(4, y + .7, 16, .5, "m")
            b.box(48, y + .7, 12.2, .5, "m")
        else:
            y = soil + 2.5 + i * 2.6
            b.box(4, y, n * 1.4, 1.3, "s")
            for j in range(c):
                b.box(58.1 - j * 3.6, y, 1.9, 1.3, "s")
            b.box(3, y + .45, 21.6, .4, "m")
            b.box(45, y + .45, 16, .4, "m")
    im, m = seedling(b, 17 if square else 21)
    x = round(1600 - 285 * 1440 / 600)
    if square:
        b.im.paste(im, (x, TOP), m)
    else:
        k = .57                                              # the ground crosses the plant where it does in the square
        size = (round(im.width * k), round(im.height * k))
        b.im.paste(im.resize(size, Image.LANCZOS), (round(1600 - (1600 - x) * k), round(soil * S - (LEVEL * S - TOP) * k)), m.resize(size, Image.LANCZOS))
    b.d = ImageDraw.Draw(b.im)
    return b.image()
