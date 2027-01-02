"""SEBI's proposal to regulate social media: Where did we go wrong? (15 October 2016).

Shows   A phone with a chat on it. One message, a small share chart, is held shut by a padlock.
Yellow  The message about shares: under the proposal nobody could send it without a registration.
Finding SEBI wanted to stop people giving share tips on social media unless they registered as advisers, which
        the article calls excessive: "regulating persons who are neither the issuers of financial products nor
        in the business of financial intermediation, is akin to regulating a relative or personal acquaintance".
Illustrative: the chat and the chart are invented, and follow no real app or share. All is drawn here, and no
        picture was fetched.
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2016/10/sebis-proposal-to-regulate-social-media"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A phone showing a chat. One large yellow message with a share chart in it is held shut by a black padlock."


def rnd(b, x, y, w, h, r, k="m"):
    b.box(x + r, y, w - 2 * r, h, k); b.box(x, y + r, w, h - 2 * r, k)
    for u, v in ((x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)):
        b.dot(u, v, r, k)


def padlock(b, cx, top, k):
    for r, c in ((5.1, "g"), (4.5, "m"), (2.5, "g")):                    # the shackle, with a pale edge round it
        pts = [(cx + r * k * np.cos(t), top + 5.1 * k - r * k * np.sin(t)) for t in np.linspace(0, np.pi, 40)]
        b.poly(pts + [(cx - r * k, top + 9 * k), (cx + r * k, top + 9 * k)], c if r != 2.5 else "y")
    rnd(b, cx - 7.1 * k, top + 7.4 * k, 14.2 * k, 11.7 * k, 1.3 * k, "g")
    rnd(b, cx - 6.5 * k, top + 8 * k, 13 * k, 10.5 * k, 1 * k)
    b.dot(cx, top + 12.1 * k, 1.5 * k, "g"); b.box(cx - .65 * k, top + 12.1 * k, 1.3 * k, 3.6 * k, "g")


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    if shape == "square":
        x, y, w, h, t = 7.5, 5, 30, 54, 1
        bx, by, bw, bh = 14, 17, 43, 25
        rows = ((11.5, 11, 15, 3.4, "s"), (20.5, 46.6, 13, 3.4, "s"))
        lock = (50.2, 31, .92)
        c0, cs, cy, ck = 18.6, 5.2, 30.2, 1.22
    else:
        x, y, w, h, t = 13, 2, 19.5, 32, .68
        bx, by, bw, bh = 18, 8.8, 31.5, 16.4
        rows = ((15.8, 5.4, 9.5, 2, "s"), (21.5, 28, 8.4, 2, "s"))
        lock = (45.2, 17.8, .66)
        c0, cs, cy, ck = 21.4, 3.75, 17.5, .82
    rnd(b, x, y, w, h, 3.2 * t)
    rnd(b, x + 1.7 * t, y + 2.9 * t, w - 3.4 * t, h - 6.6 * t, .8 * t, "q")
    b.box(x + w / 2 - 2.4 * t, y + 1.15 * t, 4.8 * t, .7 * t, "s"); b.dot(x + w / 2, y + h - 1.85 * t, 1 * t, "s")
    for u, v, p, q, c in rows:
        rnd(b, u, v, p, q, q * .3, c)
    u, v, p, q, c = rows[1]
    for i in range(3):                                                   # someone else is writing
        b.box(u + p / 2 + (i - 1) * q * .75 - q * .17, v + q * .33, q * .34, q * .34, "q")
    e = .95 * t
    tx, ty = bx + 3 * t, by + bh
    rnd(b, bx - e, by - e, bw + 2 * e, bh + 2 * e, 2.4 * t, "g")
    b.poly([(tx - e, ty), (tx + 6.6 * t + 1.9 * e, ty), (tx - e, ty + 5 * t + 2.3 * e)], "g")
    rnd(b, bx, by, bw, bh, 1.9 * t, "y"); b.poly([(tx, ty - 1), (tx + 6.6 * t, ty - 1), (tx + 6.6 * t, ty), (tx, ty + 5 * t)], "y")
    for i, (mid, body, up, dn) in enumerate(((4.1, 4.4, 1.5, 1.6), (1.5, 5, 1.3, 2), (2.7, 3.4, 1.5, 1.3), (-.9, 5.2, 1.4, 1.6), (-2.6, 4, 1.5, 1.4), (-4.6, 4.6, 1.5, 1.6))):
        u, v = c0 + i * cs, cy + mid * ck
        b.box(u - .28 * ck, v - (body / 2 + up) * ck, .56 * ck, (body + up + dn) * ck)
        b.box(u - 1.25 * ck, v - body / 2 * ck, 2.5 * ck, body * ck)
    padlock(b, *lock)
    return b.image()
