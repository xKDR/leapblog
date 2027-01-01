"""Stockholm syndrome in Indian organizational culture (30 May 2020).

Shows   An old wire cage with its door wide open, and an office briefcase that stays inside.
Yellow  The briefcase: the worker who could leave and does not.
Finding "in the case of financial abuse, 92.59% of individuals who feel financially abused at work would
        recommend the organization to their friends and family"; those who report abuse mostly stay as long.
Picture Bird cage in the form of a circus wagon, unknown maker, 18th century, Cooper Hewitt, Smithsonian Design
        Museum. Public domain, Wikimedia Commons:
        File:Bird cage in the form of a circus wagon Birdcage, 18th century (CH 18574895).jpg
Illustrative  The cage is a museum piece and has nothing to do with Indian offices. The open door and the
        briefcase are our drawing. In the wide picture the door is swung further open.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2020/05/stockholm-syndrome-in-indian"
PAPER = "sage"
KIND = "real picture"
CREDIT = ("Bird cage in the form of a circus wagon, unknown maker, 18th century, Cooper Hewitt, Smithsonian Design Museum, "
          "public domain, via Wikimedia Commons, changed.")
ALT = "An old wire cage with its door wide open and a yellow briefcase that stays inside."
WORK = tl.CACHE / "stockholm-syndrome-in-indian"
CAGE = "File:Bird cage in the form of a circus wagon Birdcage, 18th century (CH 18574895).jpg"


def cage(gate_x, gate_y0, gate_y1):
    """The cage, cut to its own crop, with the briefcase inside and the door swung out to gate_x."""
    p = tl.pal(PAPER)
    im = tl.commons(CAGE, WORK, 1280).crop((130, 180, 1160, 1500))      # positions below are in this crop
    k = 2800 / 1270
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g = tl.lum(im)
    wide = tl.soft(g, 30)
    wire = (tl.soft(g, 1.6) < np.minimum(wide - .05, .5)) | (tl.soft(g, 2) < .27)
    solid = tl.soft(((a[..., 2] - a[..., 0] < .03) & (g < .62)).astype(np.float32), 14) > .8        # the floor and the painted sides
    out = np.empty(a.shape, np.uint8); out[:] = p["g"]
    out[solid] = p["s"]
    size = (im.width, im.height)
    P = lambda pts: [(x * k, y * k) for x, y in pts]

    def area(pts):
        m = Image.new("L", size, 0); ImageDraw.Draw(m).polygon(P(pts), fill=255)
        return np.asarray(m) > 127
    door = area(((400, 470), (790, 428), (790, 952), (400, 1028)))
    floor = area(((400, 800), (700, 700), (790, 760), (790, 952), (400, 1028)))
    out[~area(((30, 290), (60, 850), (180, 1188), (945, 1008), (990, 350), (560, 20), (200, 180)))] = p["g"]      # no shadow on the ground
    out[door] = p["g"]; out[door & floor] = p["s"]
    out[wire & ~door] = p["m"]
    art = Image.fromarray(tl.clean(out, 3))
    if gate_x + 20 > size[0] / k:                                       # room for a door swung further out
        more = Image.new("RGB", (round((gate_x + 20) * k), size[1]), p["g"])
        more.paste(art, (0, 0))
        art = more
    d = ImageDraw.Draw(art)
    line = lambda pts, w, c="m": d.line(P(pts), fill=p[c], width=round(w * k), joint="curve")
    # the briefcase, standing on the floor inside
    sk = lambda x, y: (x, y - (x - 440) * .16)
    quad = lambda x0, y0, x1, y1, c: d.polygon(P((sk(x0, y0), sk(x1, y0), sk(x1, y1), sk(x0, y1))), fill=p[c])
    line((sk(545, 700), sk(545, 655), sk(645, 655), sk(645, 700)), 17)
    quad(432, 690, 758, 940, "m"); quad(444, 702, 746, 928, "y")
    quad(444, 800, 746, 811, "m"); quad(572, 786, 618, 832, "m")
    # the opening, and the door swung out
    line(((400, 470), (400, 1028)), 13); line(((400, 470), (790, 428)), 13)
    gate = ((790, 428), (790, 952), (gate_x, gate_y1), (gate_x, gate_y0))
    d.polygon(P(gate), fill=p["g"])
    for t in (1 / 6, 2 / 6, 3 / 6, 4 / 6, 5 / 6):
        x = 790 + (gate_x - 790) * t
        line(((x, 428 + (gate_y0 - 428) * t), (x, 952 + (gate_y1 - 952) * t)), 6)
    line((*gate, gate[0]), 13); line(((790, 690), (gate_x, (gate_y0 + gate_y1) / 2)), 8)
    return art


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        art = cage(985, 500, 1052)
        b.im.paste(art, ((3200 - art.width) // 2, (3200 - art.height) // 2 - 10))
    else:
        art = cage(1190, 505, 1040)
        box = art.point(lambda v: v)                                    # the cage's own extent, without bare paper round it
        diff = np.any(np.asarray(box) != np.asarray(b.p["g"], np.uint8), axis=-1)
        ys, xs = np.where(diff)
        art = art.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        h = 1710
        art = art.resize((round(art.width * h / art.height), h), Image.LANCZOS)
        b.im.paste(art, ((3200 - art.width) // 2, (1800 - h) // 2))
    return b.image()
