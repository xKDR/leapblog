"""The consequences of criminalising cheque bouncing (24 February 2024).

Shows   A real Indian cheque from 1945 behind the five bars of a cell.
Yellow  The bars: the jail that stands behind every cheque since 1988.
Finding "Parliament criminalised the bouncing of cheques in 1988. Now, the cheque writer could be sent to jail if
        the cheque did not clear."
Picture Traveller's cheque of the Central Bank of India for 100 rupees, 1945. Public domain, Wikimedia Commons:
        File:India Travellers Cheque Central Bank 100 Rupees 1945 F A.jpg
Checked The bank, the sum, the year and "Bombay" can be read on the cheque; the licence is as marked on Commons.
Stands for  It is a traveller's cheque, not an ordinary one, it is older than the 1988 law, and it is not in the
        article. It is an example of an Indian cheque.
Illustrative  The number of bars.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np
from PIL import Image
import thumblib

FOLDER = "2024/02/the-consequences-of-criminalising"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Traveller's cheque of the Central Bank of India for 100 rupees, 1945, public domain, via Wikimedia Commons."
ALT = "An old Indian bank cheque from 1945 behind the thick yellow bars of a prison cell."
WORK = thumblib.CACHE / "the-consequences-of-criminalising"
CHEQUE = "File:India Travellers Cheque Central Bank 100 Rupees 1945 F A.jpg"
# width of the cheque as a share of the picture; left edge of the first bar and the pitch; top and foot of the bars;
# tops of the two rails; left edge and width of the rails
LAYOUT = {"square": (.875, 11, 9.85, 3, 58, (3, 58.4), 3, 58),
          "wide": (.8, 10, 10.35, 2, 32, (2, 31.4), 2, 60)}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p, mix = b.p, thumblib.mix
    share, first, pitch, top, tall, rails, left, long = LAYOUT[shape]
    im = thumblib.commons(CHEQUE, WORK)
    n, m = b.im.size
    W = round(n * share)
    H = round(W * im.height / im.width)
    g = thumblib.lum(im.resize((W, H), Image.LANCZOS))
    lo, hi = np.percentile(g, 1), np.percentile(g, 90)
    g = np.clip((g - lo) / (hi - lo), 0, 1)
    b.im.paste(Image.fromarray(thumblib.ramp(g, [(0, p["m"]), (.3, mix(p["m"], p["s"], .5)), (.7, p["s"]),
                                                 (1, mix(p["g"], (255, 255, 255), .35))])), ((n - W) // 2, (m - H) // 2))
    for i in range(5):
        x = first + i * pitch
        b.box(x - .4, top, 3.4, tall, "g")
        b.box(x, top, 2.6, tall, "y")
    for y in rails:
        b.box(left, y, long, 2.6, "m")
    return b.image()
