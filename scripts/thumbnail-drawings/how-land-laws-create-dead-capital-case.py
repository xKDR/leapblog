"""Thumbnail for "How land laws create dead capital: A case study of Maharashtra" (2019-07-15).

Shows: real fields in Maharashtra from a satellite, with a chain and a padlock across them.

Yellow: the padlock, for the laws that hold the land back. The article: these provisions "create a complex
web of conditions for transfer, which may contribute to create dead capital in land markets."

The real picture: Sentinel-2, 31 December 2026, fields a few kilometres from Baramati, Pune district
(the square is 1.28 km across, round about 18.11 N, 74.63 E). Contains modified Copernicus Sentinel data,
free to use and change.

Not legal boundaries: the edges of the fields are found by the computer from the colours in the picture.
The picture is from 2026, later than the article, and no particular field in it is known to be under any
restriction. The chain and padlock are drawn."""
import math
import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2019/07/how-land-laws-create-dead-capital-case"
PAPER = "sage"
KIND = "real picture"
CREDIT = "Fields near Baramati, Maharashtra. Contains modified Copernicus Sentinel data 2026."
ALT = "Fields seen from a satellite with a chain across them, held by a yellow padlock."

WORK = tl.CACHE / "how-land-laws-create-dead-capital-case"

def padlock(b, cx, y, w, k="y", edge="g"):
    """A padlock whose body is w wide and starts at y; the shackle stands above it."""
    h, sw = w * .8, w * .62
    for grow, c in ((.5, edge), (0, "m")):
        if c is None:
            continue
        t = w * .13
        r = sw / 2 + grow
        b.dot(cx, y - w * .2, r, c); b.box(cx - r, y - w * .2, 2 * r, w * .25, c)
        if not grow:
            b.hole = (cx, y - w * .2, r - t)
    hx, hy, hr = b.hole
    b.dot(hx, hy, hr, "g"); b.box(hx - hr, hy, 2 * hr, w * .25, "g")
    b.box(cx - w / 2 - .5, y - .5, w + 1, h + 1, edge)
    b.box(cx - w / 2, y, w, h, k)
    b.dot(cx, y + h * .42, w * .1); b.box(cx - w * .045, y + h * .42, w * .09, h * .3)

# Cutting the satellite picture into its fields: flat() evens out each field, segs() numbers the even patches.
def flat(a, r=3, s=.035, n=12):
    ref=a.copy()
    for _ in range(n):
        num=np.zeros_like(a); den=np.zeros(a.shape[:2]+(1,))
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                b=np.roll(np.roll(ref,dy,0),dx,1)
                w=np.exp(-((b-ref)**2).sum(-1,keepdims=True)/(2*s*s))
                num+=w*b; den+=w
        ref=num/den
    return ref

def segs(a,t=.03,small=12):
    h,w=a.shape[:2]; lab=-np.ones((h,w),int); k=0; sizes=[]
    for y in range(h):
        for x in range(w):
            if lab[y,x]>=0: continue
            st=[(y,x)]; lab[y,x]=k; c=0
            while st:
                i,j=st.pop(); c+=1
                for u,v in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                    if 0<=u<h and 0<=v<w and lab[u,v]<0 and np.abs(a[u,v]-a[i,j]).sum()<t:
                        lab[u,v]=k; st.append((u,v))
            sizes.append(c); k+=1
    sizes=np.array(sizes)
    # give small pieces to the nearest large neighbour
    big=sizes[lab]>=small
    while not big.all():
        for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)):
            l2=np.roll(np.roll(lab,dy,0),dx,1); b2=np.roll(np.roll(big,dy,0),dx,1)
            m=~big&b2; lab[m]=l2[m]; big=big|m
    return lab

def link(b, x, y, ang, L=6.2, W=3.8, t=1.15, k="m", edge=True):
    """One link of a chain: a rounded ring, seen from the front."""
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    h = (L - W) / 2
    pts = [(h + W / 2 * math.cos(u), W / 2 * math.sin(u)) for u in np.linspace(-math.pi / 2, math.pi / 2, 20)] + \
          [(-h + W / 2 * math.cos(u), W / 2 * math.sin(u)) for u in np.linspace(math.pi / 2, 3 * math.pi / 2, 20)]
    pts = [(x + px * c - py * s, y + px * s + py * c) for px, py in pts]
    pts += pts[:2]
    if edge:
        b.line(pts, t + .9, "g")
    b.line(pts, t, k)

def fields(b, across, down):
    """The satellite picture's window, `across` by `down` of its pixels (10 m each), as flat fields."""
    p = b.p
    im = tl.satellite(74.62, 18.10, 2, WORK, "2026-01-01", "2027-01-01")
    cx, cy = 300, 100
    im = im.crop((cx - across // 2, cy - down // 2, cx + across // 2, cy + down // 2))
    a = np.asarray(im, np.float32) / 255
    a = flat(a, 3, .018, 10)
    lab = segs(a, .006, 12)
    v = a[..., 0] + .3 * a[..., 1]                                  # bare soil is light, crops are dark
    n = np.maximum(np.bincount(lab.ravel()), 1)
    tone = (np.bincount(lab.ravel(), v.ravel()) / n)[lab]
    tone = np.digitize(tone, np.quantile(tone, (.3, .6, .85)))
    k = b.w // a.shape[1]
    grow = lambda z: np.kron(z, np.ones((k, k), int))
    big = grow(lab)
    out = np.array((p["s"], tl.mix(p["s"], p["q"], .55), p["q"], tl.mix(p["q"], p["g"], .45)), np.uint8)[grow(tone)]
    e = (big != np.roll(big, 1, 0)) | (big != np.roll(big, 1, 1))
    e[0] = e[:, 0] = False
    e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(6))) > 95
    out = np.array(Image.fromarray(out).filter(ImageFilter.ModeFilter(13)))
    out[e] = p["g"]
    b.ground(Image.fromarray(out).resize((b.w * tl.SS, b.h * tl.SS), Image.LANCZOS))
    b.ground(Image.fromarray(out).resize(b.im.size, Image.LANCZOS))

# the window; the chain's height at its ends and its sag; the padlock's top and width
LAYOUT = {"square": (128, 128, 20, 9.5, 36, 19), "wide": (160, 90, 4.2, 8.5, 19, 17)}


def draw(shape):
    b = tl.Board(shape, PAPER)
    across, down, ends, sag, top, wide = LAYOUT[shape]
    fields(b, across, down)
    for i in range(11):
        if i % 2 == 0:
            x = 1 + i * 6.2
            y = ends + sag * (1 - ((x - 32) / 32) ** 2)
            link(b, x, y, math.degrees(math.atan2(-2 * sag * (x - 32) / 32 ** 2, 1)), 7.6, 4.4, 1.3)
    for i in range(1, 11, 2):                             # the links seen edge on
        x = 1 + i * 6.2
        y = ends + sag * (1 - ((x - 32) / 32) ** 2)
        a = math.atan2(-2 * sag * (x - 32) / 32 ** 2, 1)
        d = 3.4
        e = [(x - d * math.cos(a), y - d * math.sin(a)), (x + d * math.cos(a), y + d * math.sin(a))]
        b.line(e, 2.1, "g")
        b.line(e, 1.3, "m")
    padlock(b, 32, top, wide)
    return b.image()
