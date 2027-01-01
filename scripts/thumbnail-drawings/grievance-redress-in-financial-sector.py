"""Thumbnail for "Grievance redress in the financial sector in India: Lessons from the field" (2021-02-26).

Shows: a real Indian post box, and beside it five letters that were never posted.

Yellow: the five complaints that nobody sent. Their dotted edges say they do not exist. The article:
"consumers are responding to their dissatisfaction either by bearing with the problem, changing their
behaviour to avoid confrontation with the system, or stopping the use of the financial product
entirely." Its table of grievances lists five kinds of problem among the village customers, and the
response to them is "No action" four times and "Stopped using ATM card" once.

The real picture: "An old post box in India", a post box in Visakhapatnam. Photograph by
Adityamadhav83, 2023, CC BY 4.0, Wikimedia Commons. Cut out and recoloured.
https://commons.wikimedia.org/wiki/File:An_old_post_box_in_India.jpg

Illustrative: a complaint to a bank or a regulator today often goes by phone or online, so the post
box is a sign for complaining and not the channel the article describes. The stone base is redrawn,
and the lettering and the India Post sign are left out.
"""
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2021/02/grievance-redress-in-financial-sector"
PAPER = "beige"
KIND = "real picture"
CREDIT = "An old post box in Visakhapatnam. Photograph by Adityamadhav83, 2023, CC BY 4.0, via Wikimedia Commons, changed."
ALT = "An old Indian post box with five yellow letters beside it that were never posted."

WORK = tl.CACHE / "grievance-redress-in-financial-sector"
S = tl.U * tl.SS


def envelope(b, x, y, w, h):
    """A letter that was never posted: yellow, with a dotted edge."""
    b.box(x, y, w, h, "y")
    for i in range(9):
        for v in (y, y + h - 1):
            b.box(x + i * (w - 1) / 8, v, 1, 1, "m")
    for j in range(1, 5):
        for u in (x, x + w - 1):
            b.box(u, y + j * (h - 1) / 5, 1, 1, "m")
    b.line([(x + 2.6, y + 2.5), (x + w / 2, y + h * .6), (x + w - 2.6, y + 2.5)], .8, "m")


def postbox(b, left, top, tall):
    """The real post box on its stone base, `tall` cells high with its corner at left, top."""
    k = 1280 / 672                                   # positions below were read off a copy 672 wide
    x0, y0, x1, y1 = 175, 56, 485, 862
    im = tl.commons("File:An old post box in India.jpg", WORK, 1280).crop(tuple(round(v * k) for v in (x0, y0, x1, y1)))
    H = round(54 * S)                                # always cut out at this size, then reduced
    f = H / (y1 - y0)
    W = round((x1 - x0) * f)
    big = im.resize((W, H), Image.LANCZOS)
    a = np.asarray(big.filter(ImageFilter.GaussianBlur(5)), np.float32)
    red = Image.fromarray(((a[..., 0] > 1.5 * a[..., 1]) * 255).astype(np.uint8))
    area = lambda *q: [((x - x0) * f, (y - y0) * f) for x, y in q]
    only = Image.new("L", (W, H), 0)                 # the box alone, without the red marks on the wall
    ImageDraw.Draw(only).polygon(area((205, 138), (205, 120), (240, 90), (290, 60), (410, 60), (455, 92), (482, 118), (482, 138), (452, 145), (446, 320),
                                      (440, 560), (425, 712), (400, 712), (345, 764), (320, 764), (245, 715), (238, 320), (235, 145)), fill=255)
    m = np.minimum(np.asarray(red), np.asarray(only))
    whole = Image.fromarray(m)
    d = ImageDraw.Draw(whole)                        # what is not red inside it: the flap, the lettering, the lock
    d.polygon(area((246, 145), (446, 145), (438, 320), (420, 560), (412, 680), (250, 680), (248, 400)), fill=255)
    whole = whole.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.ModeFilter(9))
    whole = Image.fromarray(((tl.soft(np.asarray(whole, np.float32) / 255, 7) > .5) * 255).astype(np.uint8))
    d = ImageDraw.Draw(whole)
    d.ellipse([c for q in area((300, 78), (395, 124)) for c in q], fill=255)
    # shade along the rings, not across them: a wide, low blur inside the box only
    w = np.asarray(whole, np.float32) / 255
    wide = lambda v: np.asarray(Image.fromarray((v * 255).astype(np.uint8)).resize((W // 8, H // 2), Image.BOX).filter(ImageFilter.GaussianBlur((7, 4)))
                                .resize((W, H), Image.BICUBIC), np.float32) / 255
    r = np.asarray(big.filter(ImageFilter.MedianFilter(9)), np.float32)[..., 0] / 255
    g = wide(r * w) / np.maximum(wide(w), .05)
    mid = tl.mix(b.p["m"], b.p["s"], .36)
    flat = tl.clean(tl.poster(g, (.62,), (b.p["m"], mid)), 19)
    fd = Image.fromarray(flat)
    d = ImageDraw.Draw(fd)
    d.polygon(area((288, 192), (413, 192), (411, 262), (350, 253), (288, 250)), fill=b.p["g"])
    d.polygon(area((294, 199), (407, 199), (405, 254), (350, 246), (294, 243)), fill=b.p["m"])
    size = (W, H)
    if tall != 54:
        size = (round(W * tall / 54), round(tall * S))
        fd, whole = fd.resize(size, Image.LANCZOS), whole.resize(size, Image.LANCZOS)
    left, top = round(left * S), round(top * S)
    base = ImageDraw.Draw(b.im)                      # the stone it stands on, in two flat tones
    q = size[1] / H
    at = lambda *pts: [(left + x * q, top + y * q) for x, y in area(*pts)]
    base.polygon(at((183, 690), (232, 655), (425, 655), (475, 690), (475, 772), (395, 852), (290, 852), (183, 772)), fill=b.p["s"])
    base.polygon(at((183, 690), (232, 655), (425, 655), (475, 690), (395, 797), (290, 797)), fill=b.p["q"])
    b.im.paste(fd, (left, top), whole)


def draw(shape):
    b = tl.Board(shape, PAPER)
    if shape == "square":                            # one column of five
        postbox(b, 7, 5, 54)
        for i in range(5):
            envelope(b, 40.5, 5 + i * 11.25, 16.5, 9)
    else:                                            # two columns, three letters and two
        postbox(b, 5.5, 1.6, 33)
        for i in range(3):
            envelope(b, 23, 2.25 + i * 11.25, 16.5, 9)
        for i in range(2):
            envelope(b, 42.5, 7.875 + i * 11.25, 16.5, 9)
    return b.image()
