"""The policy posture as an incomplete contract (13 March 2018).

Shows   The last page of a real treaty, signed and sealed, with a large part of its text left blank.
Yellow  The blank: what the contract does not say.
Finding However well a law is written, some of what the government will do is left open. "No matter how well a law is
        written, there is always a zone of executive discretion and the possibility that the law will change."
Picture The last page of the Treaty of Paris, 3 September 1783, National Archives of the United States. Public domain,
        Wikimedia Commons: File:Treaty of Paris 1783 - last page (hi-res).jpg (Commons gives ourdocuments.gov as its source).
Changed in the picture  The blank is drawn. The real page has five lines of text there, from "whereof we the undersigned"
        to "the Seals of our Arms". In the wide picture the two lines above the blank are set end to end, and the short
        line "to be affix'd thereto" below it is left out.
Not in the article  The treaty: it stands for any contract. The size of the blank and its three dotted lines are illustrative.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FOLDER = "2018/03/the-policy-posture-as-incomplete"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("The last page of the Treaty of Paris, 3 September 1783, National Archives of the United States, public domain, "
          "via Wikimedia Commons, changed: some lines are replaced by a drawn blank.")
ALT = "The signed and sealed last page of an old treaty, with a large yellow blank where part of its text should be."
WORK = thumblib.CACHE / "the-policy-posture-as-incomplete"
S = thumblib.U * thumblib.SS


def scan():
    return thumblib.commons("File:Treaty of Paris 1783 - last page (hi-res).jpg", WORK, 1920)


def evened(im):
    """Brightness of the writing against the old paper round it, so that stains drop out."""
    w, h = im.size
    g = thumblib.lum(im)
    paper = np.asarray(im.convert("L").resize((w // 8, h // 8), Image.BOX).filter(ImageFilter.MedianFilter(31)).filter(ImageFilter.GaussianBlur(10))
                       .resize((w, h), Image.BICUBIC), np.float32) / 255
    return g, thumblib.soft(g / np.maximum(paper, .55), 2.5)


def page(b):
    """The foot of the page in the paper's tones, 64 cells square, as an array, with the five lines taken out."""
    im = scan()
    k = im.width / 1280                                      # positions below are on a copy 1280 wide
    im = im.crop([round(v * k) for v in (130, 782, 1266, 1918)]).resize((3200, 3200), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    g, rel = evened(im)
    out = np.zeros((3200, 3200, 3), np.uint8)
    out[:] = b.p["g"]
    out[rel < .87] = b.p["m"]
    low = np.arange(3200)[:, None] > 2010                    # the seals and their ribbon
    red = low & (thumblib.soft((a[..., 0] - a[..., 1] > .26).astype(np.float32), 12) > .5)
    signed = Image.new("L", (3200, 3200), 0)                 # the names above the seals stay ink
    ImageDraw.Draw(signed).polygon([(540, 1900), (3200, 1900), (3200, 2480), (2700, 2480), (2320, 2330), (1900, 2440), (1560, 2440), (1500, 2290), (540, 2270)], fill=255)
    ribbon = low & ~red & (thumblib.soft(g, 13) < .60) & ~(np.asarray(signed) > 127)
    out[ribbon] = thumblib.mix(b.p["m"], b.p["s"], .35)
    wax = thumblib.clean(thumblib.poster(thumblib.soft(g, 7), (.17, .27, .42), (b.p["m"], thumblib.mix(b.p["m"], b.p["s"], .7), b.p["s"], b.p["q"])), 11)
    out[red] = wax[red]
    c = thumblib.Board("square", PAPER)
    c.ground(out)
    for x, y, w, h in ((0, 0, 64, .6), (43, 8.3, 21, 4), (15, 9.8, 49, 2), (63.2, 0, .8, 64),       # ends of lines that the blank replaces
                       (0, 59.6, 64, 4.4), (0, 55, 4.6, 5), (43, 55.4, 1.9, 2), (60, 57, 4, 3), (13, 10.6, 2, 1.5),       # specks on the old paper
                       (0, 11.3, 64, 21)):
        c.box(x, y, w, h, "g")
    return c


# the two lines above the blank, outlined on the 1920-pixel scan (from x 195, y 1050)
LINE1 = [(190, 160), (420, 150), (700, 165), (760, 140), (960, 112), (1160, 145), (1215, 135), (1330, 92), (1713, 92), (1713, 205), (1480, 222), (1440, 236),
         (1400, 225), (1310, 205), (1220, 205), (1150, 232), (1080, 262), (1050, 284), (960, 284), (940, 250), (760, 255), (640, 300), (190, 320)]
LINE2 = [(190, 320), (640, 300), (760, 255), (880, 262), (890, 300), (1060, 300), (1080, 262), (1150, 232), (1220, 205), (1310, 205), (1400, 225), (1440, 236), (1480, 222),
         (1672, 205), (1672, 300), (1560, 345), (1100, 345), (950, 320), (860, 350), (740, 352), (520, 395), (190, 425)]


def writing(outline, q):
    """One line of the writing as a mask, q times the size of the scan."""
    im = scan().crop((195, 1050, 195 + 1720, 1050 + 480))
    z = 1.88
    im = im.resize((round(1720 * z), round(480 * z)), Image.LANCZOS)
    _, rel = evened(im)
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).polygon([(x * z, y * z) for x, y in outline], fill=255)
    m = Image.fromarray(((np.asarray(m) > 127) & (rel < .87)).astype(np.uint8) * 255)
    m = m.resize((round(1720 * q), round(480 * q)), Image.LANCZOS)
    return m.crop(m.point(lambda v: 255 if v > 90 else 0).getbbox())


def blank(b, x, y, w, h, x0, y0, dx, dy):
    b.box(x, y, w, h, "y")
    for i in range(3):
        for j in range(24):
            b.box(x0 + j * dx, y0 + i * dy, .8, .8, "m")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    c = page(b)
    if shape == "square":
        b.ground(c.im)
        blank(b, 5, 12.3, 54, 19, 8, 16.8, 2.0522, 4.9)
        return b.image()
    for x, line in ((3, LINE1), (33.6, LINE2)):
        m = writing(line, .93)
        b.im.paste(b.p["m"], (round(x * S), round(3.7 * S - m.height / 2)), m)
    blank(b, 3, 7.2, 58, 8.9, 6.2, 8.8, (57.8 - .8 - 6.2) / 23, 2.45)
    c.box(0, 30, 18.6, 7.1, "g"); c.box(18.6, 30, 14.8, 5.95, "g")      # "to be affix'd thereto."
    low = c.im.crop((0, round(35.9 * S), 3200, round(59.6 * S)))
    k = .795
    low = low.resize((round(low.width * k), round(low.height * k)), Image.LANCZOS)
    b.im.paste(low, (round(32 * S - low.width / 2), round(16.45 * S)))
    return b.image()
