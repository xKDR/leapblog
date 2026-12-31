"""Who lends to the Indian state? (24 August 2024).

Shows   South Block of the Secretariat, New Delhi, a seat of the central government, standing on 21 banknotes.
Yellow  Twenty notes in 21: the lending that does not come from voluntary lenders. The black note is the voluntary lenders.
Finding "The voluntary lenders are the private firms, MFs and FIIs, who are 4.8% of investors in the government debt
        market for 2021." One in 21 is 4.76%.
Picture Photograph by David Castor, undated. Public domain, Wikimedia Commons: File:Indian Ministry of Defence-1.jpg
Checked The building is South Block. The Commons page titles and describes it as the Ministry of Defence, and the
        signboard on the lawn in the full-size photograph reads "Ministry of Defence" and "Defence H.Q. security zone";
        that ministry is in South Block. The page's category, "North Block", was put on by a later editor in 2023 and
        is wrong. The Ministry of Finance, which does the borrowing, was in the twin North Block.
Stands for  The article does not name this building; it stands for the central government.
        The article does not say that all of the other 95.2% is coerced; it names banks, insurance and pensions as the main groups.
Changed in the picture  The sky is removed and the tones cut to the paper's. The doorway is filled in, which also hides
        what stands in it. Which note is black is arbitrary.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
from PIL import Image, ImageDraw

FOLDER = "2024/08/who-lends-to-indian-state"
PAPER = "beige"
KIND = "real picture"
CREDIT = "South Block of the Secretariat, New Delhi. Photograph by David Castor, undated, public domain, via Wikimedia Commons, changed."
ALT = "South Block, the domed government building in New Delhi, stands on 21 banknotes: twenty are yellow and one is black."
WORK = thumblib.CACHE / "who-lends-to-indian-state"
PHOTO = "File:Indian Ministry of Defence-1.jpg"
S = thumblib.U * thumblib.SS                        # drawing pixels in one cell

# the part of the photograph (1920 wide) used, where its top is laid, the foot of the building, the height of the
# black band under it, and the notes: width, height, gap across, gap down, space above, border inset
LAYOUT = {"square": ((330, 240, 1590, 905), 5.5, 39.1, 1.6, 8, 5.6, .8, .9, 3, .55, .42),
          "wide": ((90, 270, 1830, 905), .2, 23.0, .8, 8, 3.2, .8, .55, 1.6, .4, .32)}


def banknote(b, x, y, w, h, inset, t, k="y", ink="m"):
    """A banknote seen flat: a border, a medallion in the middle, a value mark at each side of it."""
    b.box(x, y, w, h, k)
    b.frame(x + inset, y + inset, w - 2 * inset, h - 2 * inset, ink, t)
    b.dot(x + w / 2, y + h / 2, h * .23, ink)
    side = min(1, h * .22)
    for s in (0, 1):
        b.box(x + 1.7 + s * (w - 3.4 - side), y + h / 2 - side / 2, side, side, ink)


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    part, top, foot, band, w, h, gx, gy, above, inset, t = LAYOUT[shape]
    im = thumblib.commons(PHOTO, WORK, 1920).crop(part)
    k = b.w * thumblib.SS / im.width
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    g = thumblib.soft(thumblib.lum(im), 4)
    a = thumblib.poster(g, (.2, .4, .6, .85), (p["m"], thumblib.mix(p["m"], p["s"], .55), p["s"], p["q"], p["g"]))
    b.im.paste(Image.fromarray(thumblib.clean(a, 9)), (0, round(top * S)))
    b.d = ImageDraw.Draw(b.im)
    at = lambda px, py: ((px - part[0]) * k / S, top + (py - part[1]) * k / S)
    if shape == "square":
        b.box(30.4, 36, 3.8, 3.2)                   # the open doorway: nothing in it
    else:
        (x0, y0), (x1, _) = at(928, 838), at(1003, 838)
        b.box(x0, y0, x1 - x0, foot - y0)
    b.box(0, foot, 64, b.rows - foot, "g")
    b.box(0, foot, 64, band)
    left = (64 - 7 * w - 6 * gx) / 2
    for r in range(3):
        for c in range(7):
            colours = ("m", "g") if (r, c) == (1, 5) else ("y", "m")
            banknote(b, left + c * (w + gx), foot + above + r * (h + gy), w, h, inset, t, *colours)
    return b.image()
