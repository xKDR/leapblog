"""Thumbnail for "The LTCG tax will increase the cost of investment in India, but not by much" (2018-06-20).

Shows   A real rupee coin as a pie. The black slice is the 20.3 per cent that tax took before; one more sliver beside it.
Yellow  The sliver the new tax adds, 0.8 parts in 100, drawn to scale.
Finding "the METR has increased from a pre-LTCG-tax value of 20.3 percent to a post-LTCG-tax value 21.1 percent"
Picture India, British, 1 Rupee 1944, reverse. Photograph by 5snake5, 2020, CC0, Wikimedia Commons.
Changed Flat tones, cut round, slices drawn on it. In the wide picture the two slices are drawn out of the coin.
Illustrative  The sliver is carried past the rim, with two dots, so that it can be seen. The coin is of 1944 and stands
        for money invested; the rate is a marginal effective tax rate, not a share of any coin.
"""
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/06/the-ltcg-tax-will-increase-cost-of"
PAPER = "beige"
KIND = "real picture"
CREDIT = "One rupee coin of British India, 1944. Photograph by 5snake5, 2020, CC0, via Wikimedia Commons, changed."
ALT = "A rupee coin with a large black slice for the earlier tax and a very thin yellow sliver for the tax added."
WORK = tl.CACHE / "the-ltcg-tax-will-increase-cost-of"


# the coin's radius and middle in cells; how far the two slices are drawn out of it
LAYOUT = {"square": (24.5, 32, 32, 0), "wide": (15.8, 28, 19, 8)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    p, S = b.p, tl.U * tl.SS
    R, cx, cy, out = LAYOUT[shape]
    f = R / 24.5
    im = tl.commons("File:India-British 1 Rupee 1944 - reverse.jpg", WORK, 500).crop((10, 10, 486, 488))
    n = round(2 * R * S)
    g = tl.lum(im.resize((n, n), Image.LANCZOS))
    flat = tl.soft(g, 4 * f) - tl.soft(g, 220 * f) + .5           # even out the light across the coin
    art = tl.ramp(flat, ((.33, p["m"]), (.47, tl.mix(p["m"], p["s"], .7)), (.56, p["s"]), (.7, p["g"])))
    m = Image.new("L", (n, n), 0)
    ImageDraw.Draw(m).ellipse([6, 6, n - 7, n - 7], fill=255)
    b.im.paste(Image.fromarray(art), (round((cx - R) * S), round((cy - R) * S)), m)
    a1 = -48                                            # degrees clockwise from three o'clock
    a0, a2 = a1 - .8 * 3.6, a1 + 20.3 * 3.6
    mid = np.radians((a1 + a2) / 2)
    ox, oy = cx + out * np.cos(mid), cy + out * np.sin(mid)        # the middle the slices are drawn about
    at = lambda a, r, x, y: (x + r * np.cos(np.radians(a)), y + r * np.sin(np.radians(a)))
    arc = lambda a, z, r, x, y: [at(q, r, x, y) for q in np.linspace(a, z, 120)]
    b.poly([(cx, cy), *arc(a0 - 1.2, a2 + 1.2, R + .2, cx, cy)], "g")
    b.poly([(ox, oy), *arc(a1, a2, R, ox, oy)], "m")
    b.poly([(ox, oy), *arc(a0, a1, R, ox, oy)], "y")
    u = np.radians((a0 + a1) / 2)
    d, q = np.array([np.cos(u), np.sin(u)]), np.array([-np.sin(u), np.cos(u)]) * .62 * f
    c = np.array([ox, oy])
    b.poly([tuple(c + d * r + q * w) for r, w in ((R - .3, -1), (R + 2.2 * f, -1), (R + 2.2 * f, 1), (R - .3, 1))], "y")
    for r in (R + 4.2 * f, R + 6.6 * f):
        x, y = c + d * r
        b.box(x - .65 * f, y - .65 * f, 1.3 * f, 1.3 * f, "y")
    return b.image()
