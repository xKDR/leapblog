"""Grievance redress and enforcement problems in the Aadhaar legal framework (5 May 2017).

Shows   A window that has been filled in with bricks. Letters of complaint are piled on the counter in front of it.
Yellow  The letters, which nobody is there to take.
Finding People whose Aadhaar goes wrong have nowhere effective to complain. The article: "Enrollment and use is not
        accompanied by any adequate redress mechanism, leaving us with the problem of a legal vacuum." It counts
        1390 complaints about enrolment in six years, and three police cases against the enrolling agencies.
The real picture: "Bricked-up window by the Rochdale Canal, Brearley", a photograph by Tim Green, 2010, CC BY 2.0,
        Wikimedia Commons. Colours flattened, the stone frame filled in black and the wall left out.
        https://commons.wikimedia.org/wiki/File:Bricked-up_window_by_the_Rochdale_Canal,_Brearley_(5212774004).jpg
Illustrative: the window is in England. The counter and the six letters are drawn, and the number of letters is not
a figure from the article.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2017/05/grievance-redress-and-enforcement"
PAPER = "blush"
KIND = "real picture"
CREDIT = ("Bricked-up window by the Rochdale Canal at Brearley, England. Photograph by Tim Green, 2010, CC BY 2.0, "
          "via Wikimedia Commons, changed.")
ALT = "A window filled in with bricks. Six yellow letters lie unanswered on the counter in front of it."

WORK = tl.CACHE / "grievance-redress-and-enforcement"
NAME = "File:Bricked-up window by the Rochdale Canal, Brearley (5212774004).jpg"
# on a copy 1920 wide: the window with its stone frame, the three openings, and where the mortar is pale
WINDOW = (60, 50, 1880, 1342)
BAYS = [(190, 158, 616, 1342), (742, 156, 1186, 1342), (1318, 162, 1746, 1342)]
PALE = (742, 150, 1186, 700)
# win: left, top and width of the window; ledge: left, width and thickness of the counter
# letters: centre x, height above the counter of the centre, turn; size: their width and height
LAYOUT = {"square": dict(win=(8, 12, 48), ledge=(4, 56, 2.8), size=(13, 8.2),
                         letters=((17.6, 4.1, 0), (32, 4.1, 0), (46.4, 4.1, 0), (24.7, 12.6, -4), (39.5, 12.7, 5), (32.3, 21.2, -7))),
          "wide": dict(win=(14.5, 3.4, 35), ledge=(5, 54, 2.3), size=(10, 6.3),
                       letters=((15.5, 3.1, 0), (26.5, 3.1, 0), (37.5, 3.1, 0), (48.5, 3.1, 0), (26.3, 9.7, 4), (37.7, 9.8, -5)))}


def letter(b, cx, cy, w, h, turn):
    """A sealed envelope."""
    t = np.radians(turn)
    at = lambda u, v: (cx + u * np.cos(t) - v * np.sin(t), cy + u * np.sin(t) + v * np.cos(t))
    b.poly([at(u, v) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))])
    e = .55
    b.poly([at(u, v) for u, v in ((-w / 2 + e, -h / 2 + e), (w / 2 - e, -h / 2 + e), (w / 2 - e, h / 2 - e), (-w / 2 + e, h / 2 - e))], "y")
    b.line([at(-w / 2 + e, -h / 2 + e), at(0, h * .12), at(w / 2 - e, -h / 2 + e)], .55)


def draw(shape):
    b, at = tl.Board(shape, PAPER), LAYOUT[shape]
    p, s = b.p, tl.U * tl.SS
    x, y, w = at["win"]
    k = w * s / (WINDOW[2] - WINDOW[0])
    size = (round(w * s), round((WINDOW[3] - WINDOW[1]) * k))
    im = tl.commons(NAME, WORK, 1920)
    f = im.size[0] / 1920
    a = np.asarray(im.crop([round(v * f) for v in WINDOW]).resize(size, Image.LANCZOS), np.float32) / 255
    g = tl.lum(a * 255)
    red = tl.soft(np.clip((a[..., 0] - a[..., 1]) * 2, 0, 1), 5 * k)

    def area(*boxes):
        m = np.zeros(g.shape, bool)
        for u0, v0, u1, v1 in boxes:
            m[max(0, round((v0 - WINDOW[1]) * k)):round((v1 - WINDOW[1]) * k), round((u0 - WINDOW[0]) * k):round((u1 - WINDOW[0]) * k)] = True
        return m
    bay, pale = area(*BAYS), area(PALE)
    joint = tl.soft(g, 4 * k) < tl.soft(g, 18 * k) - .035                         # the joints are darker than the bricks beside them
    out = np.zeros(g.shape + (3,), np.uint8)
    out[:] = p["m"]
    out[bay] = p["s"]
    out[(bay & ~pale & joint & (g < .26)) | (pale & (red < .2))] = p["g"]
    b.im.paste(Image.fromarray(tl.clean(tl.clean(out, 11), 15)), (round(x * s), round(y * s)))
    base = y + size[1] / s
    lx, lw, lt = at["ledge"]
    b.box(lx, base, lw, lt)
    b.box(lx + 2, base + lt, lw - 4, lt * .45, "s")
    for cx, up, turn in at["letters"]:
        letter(b, cx, base - up, *at["size"], turn)
    return b.image()
