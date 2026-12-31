"""Concerns about recent developments on SEBI's regulation-making on market rumours and insider
trading (2024-05-06)

Shows: a real newspaper front page about a stock market crash, under a large padlock: news that
everyone has read, still treated as secret.
Yellow: the padlock.
Finding: price sensitive news printed in the press would still count as unpublished until the company
verifies it, so its readers could not trade on the exchange. "Two people who read the same unverified
story in the media are consequently insiders"; "regular trades on the floor of the exchange based on
unverified media reports would be prohibited."

Picture from: Santa Ana Register, front page, 28 October 1929. Orange County Archives, CC BY 2.0, via
Wikimedia Commons:
https://commons.wikimedia.org/wiki/File:Santa_Ana_Register_front_page,_Oct_28,_1929_-_Flickr_-_Orange_County_Archives.jpg

Changed: recoloured, and trimmed at the edges. The rest of the page reports a criminal trial; its
photograph, headline and first lines are blanked, because only the market news matters here; in the
wide picture so is an accident report that the padlock does not cover. The wide picture starts below
the newspaper's name, so that the headline and the whole padlock fit.

A well-known example, not from the article: the newspaper is American and from 1929, and stands for
market news in general.
"""
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2024/05/concerns-about-recent-developments-on"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Santa Ana Register front page, 28 October 1929. Orange County Archives, CC BY 2.0, via Wikimedia Commons, changed."
ALT = "A 1929 newspaper front page with the headline Billions Lost as Stocks Crash, under a large yellow padlock."
WORK = thumblib.CACHE / "concerns-about-recent-developments-on"
PAGE = "File:Santa Ana Register front page, Oct 28, 1929 - Flickr - Orange County Archives.jpg"


def padlock(b, cx, y, w, k="y"):
    """A closed padlock with a thin margin of paper round it."""
    s = thumblib.U * thumblib.SS
    r = w * .33
    top = y + r

    def shackle(e, k):
        t = w * .13 + 2 * e
        R = r + e
        b.d.arc([(cx - R) * s, (top - R) * s, (cx + R) * s, (top + R) * s], 180, 360, fill=b.col(k), width=round(t * s))
        for sx in (cx - R, cx + R - t):
            b.box(sx, top - .05, t, w * .3 + e, k)
    by = top + w * .24
    shackle(.6, "g"); b.box(cx - w / 2 - .6, by - .6, w + 1.2, w * .78 + 1.2, "g")
    shackle(0, k); b.box(cx - w / 2, by, w, w * .78, k)
    b.dot(cx, by + w * .32, w * .1, "m"); b.box(cx - w * .045, by + w * .34, w * .09, w * .24, "m")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    im = thumblib.commons(PAGE, WORK)
    side = round(im.width * .955)
    x0 = y0 = round(im.width * .012)
    n = b.w * thumblib.SS
    # the top of the page, as wide as it is high; every position below is a share of that square
    im = im.crop((x0, y0, x0 + side, y0 + side)).resize((n, n), Image.LANCZOS)
    g = thumblib.lum(im)
    lo, hi = np.percentile(g, 1), np.percentile(g, 85)
    g = np.clip((g - lo) / (hi - lo), 0, 1)
    a = thumblib.poster(g, (.48, .72), (p["m"], p["s"], p["g"]))
    k = lambda v: round(v * n)
    a[k(.205):k(.2485), :] = p["g"]
    a[k(.2485):k(.735), k(.624):k(.8625)] = p["q"]
    a[k(.2485):, :k(.1245)] = p["q"]
    if shape == "square":
        b.ground(a)
        padlock(b, 32, 21, 31)
    else:
        a[k(.604):, k(.2525):k(.3735)] = p["q"]                    # one more unrelated headline
        top = k(.1255)
        b.ground(a[top:top + b.h * thumblib.SS])
        padlock(b, 32, 8.2, 19.2)
    # only the paper's own colours and a few steps between them, which keeps the file small
    cols = [p[c] for c in "gmsqy"] + [thumblib.mix(p["m"], p[c], t) for c in "gy" for t in (.25, .5, .75)] + [thumblib.mix(p["g"], p["y"], .5)]
    pal = Image.new("P", (1, 1))
    pal.putpalette([v for c in cols + [cols[0]] * (256 - len(cols)) for v in c])
    return b.image().quantize(palette=pal, dither=Image.NONE).convert("RGB")
