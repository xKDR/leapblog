"""Does the NCLT have enough judges? (6 April 2017).

Shows   One empty judge's chair beside a tower of ten tied bundles of case papers, taller than the chair.
Yellow  The cases that the judges cannot reach: eight bundles of the ten.
Finding The National Company Law Tribunal had 14 benches. The article works out that they "can dispose of
        6,620 cases per year, i.e. only a fifth of the incoming fresh cases", which were 32,670 a year. That
        is 20.3 per cent, drawn as two bundles of ten in black. It would need 69 benches just to keep up.
The real picture: "Chair, office (AM 2003.83.4-1)", a wooden swivel chair in the Auckland War Memorial Museum,
        CC BY 4.0, Wikimedia Commons. It is cut out and recoloured.
        https://commons.wikimedia.org/wiki/File:Chair,_office_(AM_2003.83.4-1).jpg
Illustrative: the chair is an office chair from a museum in New Zealand and stands for a judge's. It does not come from
        the tribunal. The bundles are drawn.
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/04/does-nclt-have-enough-judges"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("A wooden office chair in the Auckland War Memorial Museum. Photograph by the museum, CC BY 4.0, via Wikimedia "
          "Commons, changed.")
ALT = "An empty wooden chair beside a taller tower of ten tied bundles of case papers. Two bundles are black and eight are yellow."

WORK = tl.CACHE / "does-nclt-have-enough-judges"
S = tl.U * tl.SS
# The parts of the chair, traced on a copy 960 wide
PARTS = [
    [(228, 270), (254, 270), (262, 395), (276, 550), (297, 784), (258, 784), (248, 690), (232, 400)],
    [(717, 277), (745, 277), (738, 400), (720, 560), (704, 788), (662, 784), (676, 680), (690, 555), (706, 400)],
    [(250, 290), (487, 252), (720, 296), (709, 405), (600, 380), (487, 360), (420, 366), (345, 380), (262, 397)],
    [(341, 372), (361, 372), (359, 786), (340, 786)], [(406, 360), (426, 360), (422, 786), (403, 786)],
    [(545, 360), (565, 360), (559, 786), (540, 786)], [(608, 374), (629, 374), (621, 786), (602, 786)],
    [(355, 430), (410, 430), (410, 449), (355, 449)], [(355, 705), (408, 705), (408, 727), (355, 727)],
    [(560, 432), (612, 432), (612, 449), (560, 449)], [(555, 706), (608, 706), (608, 729), (555, 729)],
    [(125, 618), (137, 604), (245, 548), (276, 548), (279, 582), (203, 655), (130, 656)],
    [(153, 650), (210, 645), (229, 862), (180, 914)],
    [(688, 556), (722, 556), (858, 618), (862, 660), (792, 660), (686, 594)],
    [(770, 648), (825, 655), (795, 902), (748, 870)],
    [(250, 774), (705, 778), (745, 835), (745, 872), (780, 872), (808, 938), (806, 985), (175, 984), (173, 930), (205, 870), (230, 860), (226, 825)],
    [(424, 980), (542, 980), (540, 1022), (520, 1046), (485, 1070), (440, 1046), (420, 1022)],
    [(422, 1017), (262, 1085), (257, 1137), (300, 1151), (345, 1130), (450, 1050)],
    [(538, 1020), (685, 1095), (688, 1149), (645, 1151), (600, 1127), (510, 1050)],
    [(440, 1040), (482, 1070), (480, 1130), (330, 1300), (322, 1328), (214, 1323), (218, 1285), (235, 1250), (385, 1085)],
    [(478, 1070), (520, 1042), (560, 1085), (690, 1245), (720, 1275), (725, 1337), (617, 1337), (622, 1308), (590, 1285), (485, 1142)],
    [(458, 1120), (484, 1120), (482, 1176), (460, 1176)],
]
BOX = (115, 245, 872, 1338)


def chair(b, x, foot, h):
    """The chair, h cells high, standing on foot with its left side at x."""
    im = tl.commons("File:Chair, office (AM 2003.83.4-1).jpg", WORK, 1280)
    k = im.size[0] / 960
    im = im.crop([round(v * k) for v in BOX])
    q = h * S / (BOX[3] - BOX[1])
    size = (round((BOX[2] - BOX[0]) * q), round(h * S))
    im = im.resize(size, Image.LANCZOS)
    p = b.p
    g = tl.soft(tl.lum(im), 4)
    art = Image.fromarray(tl.clean(tl.poster(g, [.33, .54], [p["m"], p["s"], p["q"]]), 9))
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    for part in PARTS:
        d.polygon([((u - BOX[0]) * q, (v - BOX[1]) * q) for u, v in part], fill=255)
    edge = mask.filter(ImageFilter.MaxFilter(9))
    at = (round(x * S), round(foot * S) - size[1])
    b.im.paste(p["m"], at, edge)
    b.im.paste(art, at, mask)


def tower(b, x, foot, w, each, gap):
    """Ten tied bundles, the two that are dealt with at the bottom."""
    shift = (0, .5, -.4, .3, -.5, .4, 0, -.4, .5, -.1)
    for i in range(10):
        left, top = x + shift[i] * w * .05, foot - (i + 1) * each - i * gap
        b.box(left, top, w, each, "m" if i < 2 else "y")
        tape = "g" if i < 2 else "m"
        for u in (.24, .76):
            b.box(left + w * u - each * .08, top, each * .16, each, tape)
        for v in (.35, .65):                                             # the edges of the papers
            b.box(left + w * .34, top + each * v - each * .035, w * .32, each * .07, tape)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        foot = 57
        chair(b, 5.5, foot + .4, 42.4)
        tower(b, 38.5, foot, 19.5, 4.45, .55)
        b.box(4.5, foot, 55, .9)
    else:
        foot = 32
        chair(b, 13, foot + .3, 24.3)
        tower(b, 34, foot, 16, 2.5, .36)
        b.box(11, foot, 42, .8)
    return b.image()
