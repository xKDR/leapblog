"""Hollowing out of India's financial markets: Banning trading abroad is not a choice (9 February 2018).

Shows   A real steamer puts to sea with a market's price chart rising from its deck.
Yellow  The six candlesticks of the chart: the trading that has left.
Finding "we in India are losing massive financial service exports as the business is shifting out of India."
Picture The steamship Innamincka, photograph by Allan C. Green, undated, State Library Victoria (H91.325/426).
        Public domain, Wikimedia Commons: File:Innamincka (steamship) - SLV H91.325-426.jpg
Checked The name of the ship, the photographer, the library and the licence, against Wikimedia Commons.
Stands for  The ship stands for going abroad. No link between it and India is known, and it is not in the article.
Changed in the picture  The ship is cut out along an outline read off by hand, without its masts, flags and the
        harbour behind it, and put in flat tones. The sea is drawn.
Illustrative  The prices, and the number of candlesticks. The picture shows the market leaving, not that bans fail.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from PIL import Image, ImageDraw
import thumblib

FOLDER = "2018/02/hollowing-out-of-indias-financial"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The steamship Innamincka. Photograph by Allan C. Green, undated, State Library Victoria, public domain, via Wikimedia Commons, changed."
ALT = "An old steamship at sea with six yellow candlesticks of a price chart rising from its deck."
WORK = thumblib.CACHE / "hollowing-out-of-indias-financial"

# The outline of the steamer on the photograph, in its own pixels (1920 wide), without the masts
SHIP = [(160, 694), (225, 690), (502, 694), (512, 730), (512, 772), (612, 772), (614, 735), (624, 708), (698, 710), (700, 688), (728, 688),
        (732, 710), (776, 712), (790, 694), (804, 708), (841, 706), (840, 540), (884, 538), (893, 706), (948, 704), (948, 655), (956, 649), (966, 652), (966, 690),
        (980, 664), (1012, 664), (1018, 704), (1039, 712), (1040, 752), (1054, 754), (1056, 772), (1348, 772), (1345, 735), (1362, 718), (1454, 716),
        (1456, 690), (1490, 690), (1496, 712), (1690, 704), (1718, 704), (1718, 742), (1716, 850), (1560, 858), (1370, 861), (920, 858), (440, 853),
        (222, 842), (190, 814), (162, 778)]
X0, Y0, X1, Y1 = 150, 300, 1730, 870                      # the part of the photograph used

# All in cells. ship: width, left edge, waterline. chart: middle of the third candlestick (over the funnel), distance
# between two, width of a body and of a wick. candles: top of wick, bottom of wick, top and bottom of body.
# waves: first row, distance between rows, side of a square, distance between squares, then (start, number) of each row.
LAYOUT = {
    "square": dict(ship=(57, 3.5, 47.2), chart=(29.3, 9.15, 5.8, .9),
                   candles=((25, 42, 28.4, 36.6), (20.5, 44.4, 24.5, 33.5), (15.6, 33, 19.4, 29.4), (18.6, 44.4, 22.6, 31.6),
                            (11.4, 44.4, 15.8, 27), (5.4, 44, 9.6, 21.6)),
                   waves=(51, 4, 1, 2, ((5.5, 27), (9.5, 23), (13.5, 19)))),
    "wide": dict(ship=(52, 6, 28.2), chart=(29.54, 8.35, 5.3, .8),
                 candles=((12.2, 23.4, 14, 18.6), (9.9, 25.6, 11.9, 16.9), (7.2, 16.4, 9.2, 14.7), (8.8, 25.6, 10.9, 15.9),
                          (5, 25.6, 7.3, 13.4), (1.8, 25.3, 4, 10.6)),
                 waves=(30, 2, .8, 1.9, ((3, 31), (6.8, 27), (10.6, 23)))),
}


def draw(shape):
    b, p = thumblib.Board(shape, PAPER), thumblib.pal(PAPER)
    s, lay = thumblib.U * thumblib.SS, LAYOUT[shape]
    wide, left, water = lay["ship"]
    k = wide / 1558 * s
    middle, apart, body, wick = lay["chart"]
    for i, (hi, lo, top, bottom) in enumerate(lay["candles"]):
        x = middle + (i - 2) * apart - body / 2
        b.box(x + body / 2 - wick / 2, hi, wick, lo - hi, "y")
        b.box(x, top, body, bottom - top, "y")
    im = thumblib.commons("File:Innamincka (steamship) - SLV H91.325-426.jpg", WORK, 1920)
    w, h = round((X1 - X0) * k), round((Y1 - Y0) * k)
    g = thumblib.soft(thumblib.lum(im.crop((X0, Y0, X1, Y1)).resize((w, h), Image.LANCZOS)), 2.5)
    out = thumblib.poster(g, (.40, .56, .70), (p["m"], thumblib.mix(p["m"], p["s"], .35), p["s"], p["g"]))
    hull = round((772 - Y0) * k)                                            # below the deck: black, and its pale band
    out[hull:] = thumblib.poster(g[hull:], (.62,), (p["m"], p["g"]))
    fx = lambda v: round((v - X0) * k)
    out[round((572 - Y0) * k):round((702 - Y0) * k), fx(836):fx(900)] = p["s"]   # the funnel in one tone, with its black top
    out[:round((572 - Y0) * k), fx(836):fx(900)] = p["m"]
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).polygon([((x - X0) * k, (y - Y0) * k) for x, y in SHIP], fill=255)
    b.im.paste(Image.fromarray(thumblib.clean(out, 11)), (round(left * s + (X0 - 160) * k), round(water * s + (Y0 - 856) * k)), m)
    b.box(0, water - .2, b.cols, b.rows - water + .2, "s")
    y, down, side, step, rows = lay["waves"]
    for j, (start, n) in enumerate(rows):
        for i in range(n):
            b.box(start + i * step, y + j * down, side, side, "g")
    return b.image()
