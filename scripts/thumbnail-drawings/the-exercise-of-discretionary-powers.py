"""The exercise of discretionary powers: debarment and restraint from capital markets (20 July 2024).

Shows   The tower of the Bombay Stock Exchange, Mumbai, with a striped barrier drawn across its front.
Yellow  The barrier: SEBI's power to shut a person out of the market.
Finding "SEBI orders do not provide a rationale in ~19% of cases where debarment has been sanctioned and ~72% of cases
        where restraint has been ordered." The picture shows the ban and not the missing reasons; it draws no number.
Picture Photograph by Niyantha Shekhar, 16 August 2007. CC BY 2.0, Wikimedia Commons:
        File:BSE - Bombay Stock Exchange Building.jpg
Checked The building, author and licence, on the Commons page.
Stands for  The article does not name the building; it stands for the capital market. The barrier is ours.
Changed in the picture  Cut to the paper's tones. The barrier covers the exchange's name.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
from PIL import Image

FOLDER = "2024/07/the-exercise-of-discretionary-powers"
PAPER = "beige"
KIND = "real picture"
CREDIT = "The Bombay Stock Exchange, Mumbai. Photograph by Niyantha Shekhar, 2007, CC BY 2.0, via Wikimedia Commons, changed. Barrier drawn by us."
ALT = "The tower of the Bombay Stock Exchange behind a yellow and black striped barrier."
WORK = thumblib.CACHE / "the-exercise-of-discretionary-powers"
PHOTO = "File:BSE - Bombay Stock Exchange Building.jpg"
S = thumblib.U * thumblib.SS

# the part of the photograph (1920 wide) used; the arm: top, height, first stripe, stripe width and pitch;
# the posts: left edges, width, how far they rise above the arm; the clear margin
LAYOUT = {"square": ((420, 0, 1700, 1280), 41.2, 8.6, 3.2, 5.6, 12, (8.5, 50.5), 5, 4, .9),
          "wide": ((0, 0, 1920, 1080), 26.6, 6.4, 2.2, 4.2, 9, (7.5, 52.5), 4, 3, .7)}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    part, y, h, first, stripe, pitch, posts, pw, rise, m = LAYOUT[shape]
    im = thumblib.commons(PHOTO, WORK, 1920).crop(part).resize((64 * S, b.rows * S), Image.LANCZOS)
    g = thumblib.soft(thumblib.lum(im), 5)
    out = thumblib.poster(g, (.17, .36, .56, .74), (p["m"], thumblib.mix(p["m"], p["s"], .6), p["s"], p["q"], p["g"]))
    b.ground(thumblib.clean(out, 11))
    b.box(0, y - m, 64, h + 2 * m, "g")
    for x in posts:
        b.box(x - m, y - rise - m, pw + 2 * m, b.rows - y + rise + m, "g")
    b.box(0, y, 64, h, "y")
    for i in range(-1, 8):
        x = first + i * pitch
        b.poly([(x, y + h), (x + stripe, y + h), (x + stripe + h * .6, y), (x + h * .6, y)])
    b.box(0, y + h, 64, m, "g"); b.box(0, y - m, 64, m, "g")
    for x in posts:
        b.box(x, y - rise, pw, rise - m); b.box(x, y + h + m, pw, b.rows - y - h - m)
    return b.image()
