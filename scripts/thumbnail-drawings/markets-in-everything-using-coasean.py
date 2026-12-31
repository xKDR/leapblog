"""Markets in everything: Using Coasean bargains to resolve culture conflicts (3 January 2025).

Shows   Two old pictures side by side: a temple at Khajuraho, engraved in 1874, and the Jama Masjid
        over the roofs of old Delhi, photographed in 1858. One drawn coin lies across both.
Yellow  The coin they share: the voluntary payment that settles the conflict.
Finding "an example of a Coasean bargain that enabled the Jain and Muslim communities to resolve
        conflicting values without impinging on the rights of the other community."
Picture Left: "De tempel van Mahadeva te Kajraha", wood engraving signed E. Therond, from a Dutch
        travel book, 1874; the Kandariya Mahadeva temple, by its Commons category. Public domain,
        Wikimedia Commons: File:A very large scan of this engraving (1874)*.jpg
        Right: Jama Masjid, Delhi, photograph by Dr John Murray, 1858. Public domain, Wikimedia
        Commons: File:Jumma Masjid, Delhi in 1858.jpg
Note    The temple is Hindu, while the buyers in the article were Jain, and it is not in Delhi. The
        two buildings are not drawn to one scale. The article's market is in Old Delhi, where the
        mosque stands. The coin is drawn and stands for no real coin or sum.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2025/01/markets-in-everything-using-coasean"
PAPER = "beige"
KIND = "real picture"
CREDIT = ("Mahadeva temple, Khajuraho: engraving by E. Therond, 1874. Jama Masjid, Delhi: photograph by John Murray, 1858. "
          "Both public domain, via Wikimedia Commons, changed.")
ALT = "An old engraving of a temple beside an old photograph of a mosque, with one large yellow coin lying across both."
WORK = tl.CACHE / "markets-in-everything-using-coasean"


def draw(shape):
    b = tl.Board(shape, PAPER)
    p = b.p
    h = b.h * 2
    temple, mosque = {"square": ((255, 200, 975, 1640), (2040, 250, 3130, 2430)),
                      "wide": ((157, 310, 1147, 1424), (1950, 260, 3370, 1858))}[shape]
    arr = np.asarray(b.im).copy()
    im = tl.commons("File:A very large scan of this engraving (1874)*.jpg", WORK, 1280).convert("L").crop(temple).resize((1600, h), Image.LANCZOS)
    arr[:, :1600] = tl.ramp(np.asarray(im, np.float32) / 255, [(0, p["m"]), (.35, p["m"]), (.62, p["s"]), (.86, p["g"]), (1, p["g"])])
    im = tl.commons("File:Jumma Masjid, Delhi in 1858.jpg", WORK, 3840).crop(mosque).resize((1600, h), Image.LANCZOS)
    g = tl.soft(np.asarray(im.convert("L"), np.float32) / 255, 1.5)
    arr[:, 1600:] = tl.ramp(g, [(0, p["m"]), (.15, p["m"]), (.42, tl.mix(p["m"], p["s"], .6)), (.66, p["s"]), (.8, p["g"]), (1, p["g"])])
    b.ground(arr)
    b.box(31.4, 0, 1.2, b.rows, "g")
    cy, k = (45, 1) if shape == "square" else (23.4, .86)
    for r, c in ((11.2, "g"), (10, "y"), (8, "m"), (7.3, "y"), (3.4, "m"), (2.7, "y")):
        b.dot(32, cy, r * k, c)
    return b.image().quantize(32, method=Image.MEDIANCUT, dither=Image.NONE).convert("RGB")
