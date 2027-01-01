"""Review of "The Rise of the BJP" by Bhupender Yadav and Ila Patnaik, by Josh Felman (11 February 2022).

Shows   An old wooden ballot box and a ballot. The line on the ballot is the party's seats in the Lok Sabha at each
        election from 1984 to 2019. In the square the ballot is going into the box; in the wide picture it stands
        beside the box and its open slot, so that the line can be read.
Yellow  The ballot that carries the rise: 2 seats, a dip in the 2000s, then 303.
Finding "despite a notable dip in the 2000s, there has been a clear trend to the BJP's representation in the Lok
        Sabha. And that trend is upward."
Data    The ten points were read by eye from the article's own chart; its alt text confirms 2, 182, 116, 282 and 303.
Picture "A wooden ballot box used in the northeastern United States circa 1870", National Museum of American
        History, Smithsonian Institution, public domain, Wikimedia Commons, File:Wooden ballot box - Smithsonian.jpg.
        The lid, the side and the label are drawn again in flat tones; the name of the district and the number of the
        box are removed, and the slot is made wider. The box is American and only stands for voting.
"""
import pathlib
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2022/02/review-of-rise-of-bjp-making-of-worlds"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("A wooden ballot box from the northeastern United States, about 1870. Photograph by the National Museum of American "
          "History, Smithsonian Institution, public domain, via Wikimedia Commons, changed.")
ALT = "An old wooden ballot box and a yellow ballot on which a line climbs, dips and climbs again to its highest point."

WORK = tl.CACHE / "review-of-rise-of-bjp-making-of-worlds-2022-02"
S = tl.U * tl.SS
SEATS = ((1984, 2), (1989, 85), (1991, 120), (1996, 161), (1998, 182), (1999, 182), (2004, 138), (2009, 116), (2014, 282), (2019, 303))


def box(b, k, left, bottom):
    """The ballot box, k cells to a pixel of the photograph. Returns at(x, y): a point of the photograph in cells."""
    p, f = b.p, k / (46 / 506)
    im = tl.commons("File:Wooden ballot box - Smithsonian.jpg", WORK)
    edge = [(41, 102), (265, 33), (547, 66), (547, 295), (392, 469), (376, 469), (41, 376)]     # the box, in the picture's pixels
    top = bottom - 436 * k
    at = lambda x, y: (left + (x - 41) * k, top + (y - 33) * k)
    w, h = round(600 * k * S), round(493 * k * S)
    big = im.resize((w, h), Image.LANCZOS)
    g = tl.soft(tl.lum(big), 7 * f)
    tone = lambda t: tl.mix(p["m"], p["s"], t)
    lay = Image.fromarray(tl.clean(tl.poster(g, (.125, .30, .42), (p["m"], tone(.28), tone(.62), p["s"])), 13))
    d = ImageDraw.Draw(lay)
    z = lambda pts: [(x * k * S, y * k * S) for x, y in pts]
    d.polygon(z([(394, 152), (547, 66), (547, 297), (392, 471)]), fill=tone(.62))      # the side, without its number
    d.polygon(z([(41, 102), (265, 32), (548, 65), (396, 151)]), fill=p["s"])           # the lid, without its old slot
    d.polygon(z([(40, 100), (397, 150), (397, 158), (40, 108)]), fill=p["m"])          # the lid's front edge
    d.polygon(z([(166, 160), (250, 160), (250, 216), (166, 216)]), fill=tone(.28))     # scratches by the keyhole
    d.polygon(z([(42, 110), (250, 140), (250, 210), (165, 210), (165, 264), (42, 240)]), fill=tone(.28))
    d.ellipse([197 * k * S, 180 * k * S, 212 * k * S, 195 * k * S], fill=p["m"])
    d.polygon(z([(54, 133), (148, 147), (148, 237), (54, 219)]), fill=p["q"])          # the printed label, blank but for lines
    for y0 in (158, 179, 200):
        d.polygon(z([(67, y0 - 5), (135, y0 + 5), (135, y0 + 13), (67, y0 + 3)]), fill=p["m"])
    # the iron handle, from the photograph with its detail kept
    hg = tl.soft(tl.lum(big), 3 * f)
    iron = tl.clean(tl.poster(hg, (.27, .5), (p["m"], tone(.5), p["s"])), 9)
    hm = Image.new("L", lay.size, 0)
    ImageDraw.Draw(hm).polygon(z([(183, 219), (196, 216), (222, 222), (236, 240), (239, 262), (239, 300), (234, 315), (222, 319), (175, 306),
                                  (162, 294), (161, 284), (167, 276), (160, 262), (165, 240)]), fill=255)
    plain = Image.new("RGB", lay.size, tone(.28))
    fm = Image.new("L", lay.size, 0)
    ImageDraw.Draw(fm).polygon(z([(163, 200), (393, 200), (393, 472), (41, 380), (41, 245), (163, 262)]), fill=255)
    lay.paste(plain, (0, 0), fm)
    lay.paste(Image.fromarray(iron), (0, 0), hm)
    m = Image.new("L", lay.size, 0)
    ImageDraw.Draw(m).polygon(z(edge), fill=255)
    b.im.paste(lay, (round((left - 41 * k) * S), round((top - 33 * k) * S)), m)
    b.d = ImageDraw.Draw(b.im)
    (x0, y0), (x1, y1) = at(212, 111), at(384, 71)        # a wider slot, along the grain of the lid
    b.poly([(x0 - .9 * f, y0 + .1 * f), (x1 - .9 * f, y1 - .1 * f), (x1 + 1.3 * f, y1 + .2 * f), (x0 + 1.3 * f, y0 + .6 * f)], "m")
    return at


def ballot(b, x0, y0, x1, y1, H, pen):
    """The ballot standing on the line from (x0, y0) to (x1, y1), H cells tall, with the seats drawn on it."""
    on = lambda u, v: (x0 + u * (x1 - x0), y0 + u * (y1 - y0) - v * H)      # u across, v up the ballot
    b.poly([on(0, 0), on(1, 0), on(1, 1), on(0, 1)], "y")
    b.line([on(.1, .13), on(.9, .13)], pen * 2 / 3, "m")
    pts = [on(.12 + .76 * (yr - 1984) / 35, .2 + .66 * n / 303) for yr, n in SEATS]
    b.line(pts, pen, "m")
    for q in (pts[0], pts[-1]):
        b.dot(*q, pen, "m")


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":
        at = box(b, 46 / 506, 9, 58.6)
        ballot(b, *at(212, 111), *at(384, 71), 15.6, .75)
    else:
        box(b, 33.5 / 506, 3.5, 32.4)
        ballot(b, 40.5, 32.4, 60.5, 32.4 - 20 * 40 / 172, 24.2, 1)
    return b.image()
