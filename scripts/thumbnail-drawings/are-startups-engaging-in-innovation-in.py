"""Are startups engaging in innovation in India? (25 April 2023).

Shows   The drawing from an Indian inventor's patent, the detector of J. C. Bose, above a row of eleven patents.
Yellow  One patent in eleven: the startups' best year.
Finding "The share of patents granted to startups peaked at 8.8 per cent during 2017-18, remained the same the
        following year and has declined since then." One in eleven is 9.1 per cent, the nearest simple count.
Picture Sheet 1 of United States patent 755,840, Detector for Electrical Disturbances, Jagadis Chunder Bose, 1904.
        Public domain, Wikimedia Commons: File:US Patent 755840 p1.png
Checked The inventor's name can be read on the sheet itself. The number, the title and the year (granted
        29 March 1904), against Google Patents.
Stands for  It is a United States patent of 1904 and not a startup's; it stands for patents, and is not in the article.
Changed in the picture  The square shows figure 1 of the sheet. The wide picture shows figure 1 and figure 2 side by
        side; on the sheet, figure 2 is below. Scraps of neighbouring figures are painted out.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
from PIL import Image, ImageFilter

FOLDER = "2023/04/are-startups-engaging-in-innovation-in"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Drawing from United States patent 755,840, Detector for Electrical Disturbances, by Jagadish Chandra Bose, 1904. Public domain, via Wikimedia Commons."
ALT = "The patent drawing of a round electrical detector by the Indian inventor J. C. Bose, above a row of eleven small patents, one of them yellow."
WORK = thumblib.CACHE / "are-startups-engaging-in-innovation-in"
SHEET = "File:US Patent 755840 p1.png"
FIG_1, FIG_2 = (100, 425, 1580, 1590), (405, 1545, 1660, 2415)          # places on the sheet, in its own pixels
SCRAPS = [(1250, 1480, 1697, 1640)], [(405, 1545, 480, 1790), (405, 1900, 439, 2415), (448, 2052, 468, 2100), (715, 2265, 765, 2310)]

# figures  which, where they start and how wide        row  top and height of the patents, first one's left edge, pitch, width
LAYOUT = {"square": ([(FIG_1, SCRAPS[0], 3, 3, 58)], (50.5, 9.5, 3, 5.35, 4.5)),
          "wide": ([(FIG_1, SCRAPS[0], 2, 1.5, 28), (FIG_2, SCRAPS[1], 31.5, 1.6, 30.5)], (25.25, 8.75, 2, 5.55, 4.5))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    figures, (top, high, left, pitch, w) = LAYOUT[shape]
    for crop, scraps, x, y, W in figures:
        im = thumblib.commons(SHEET, WORK)
        for s in scraps:
            im.paste("white", s)
        im = im.crop(crop)
        im = im.resize((round(W * 50), round(W * 50 * im.size[1] / im.size[0])), Image.LANCZOS)
        im = im.filter(ImageFilter.GaussianBlur(2.2 if W > 40 else 1.2))
        art = Image.fromarray(thumblib.ramp(thumblib.lum(im), [(0.35, p["m"]), (0.75, p["g"])]))
        b.im.paste(art, (round(x * 50), round(y * 50)))
    for i in range(11):
        x = left + i * pitch
        hot = i == 5
        b.box(x, top, w, high, "y" if hot else "m")
        ink = "m" if hot else "g"
        b.box(x + 1, top + 1.5, 2.5, 0.7, ink)
        b.box(x + 1, top + 3.1, 2.5, 0.7, ink)
        b.dot(x + 2.25, top + high - 2.7, 1, ink)
    return b.image()
