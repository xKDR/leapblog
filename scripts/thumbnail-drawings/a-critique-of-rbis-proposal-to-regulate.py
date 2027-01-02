"""A critique of RBI's proposal to regulate pre-paid payment instruments in India (1 May 2017).

Shows   Two lanes of a running track with the same finishing line. In one a bank card has a clear run. In the
        other a wallet has four hurdles in front of it.
Yellow  The four hurdles, which stand only in the lane of the companies that are not banks.
Finding The draft rules give banks' prepaid wallets an easier run than everyone else's. The article lists four
        ways, under "Lack of competitive neutrality": product design, deployment of funds, cross border
        payments, and access to RTGS, NEFT and IMPS. It says that the draft "perpetuates bank dominance in the
        payments eco-system and imposes entry barriers disproportionate to the risks that a PPI business
        entails".
Illustrative: the race is a figure of speech. Everything is drawn here, and no picture was fetched.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2017/05/a-critique-of-rbis-proposal-to-regulate"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("Two lanes of a running track. In the left lane a bank card has a clear run to the finish. In the right lane "
       "a wallet faces four yellow hurdles.")

# far, near: the height of the finish and of the start; half: half the track's width there; k: scale of card and wallet
# hurdles: the ground line of each, nearest first; tall: a hurdle's height against its lane's width
LAYOUT = {"square": dict(far=10, near=59, half=(11, 28), k=1.16, hurdles=(42.2, 31, 22.9, 16.6), tall=.34),
          "wide": dict(far=6, near=33.4, half=(13.5, 29), k=.74, hurdles=(24, 18.3, 13.7, 9.9), tall=.175)}


def card(b, cx, y, k):
    """A bank card standing on y."""
    w, h = 15 * k, 9.8 * k
    x, y = cx - w / 2, y - h
    b.box(x + .5 * k, y, w - k, h); b.box(x, y + .5 * k, w, h - k)
    b.box(x, y + 1.6 * k, w, 1.7 * k, "q")
    b.box(x + 1.5 * k, y + 4.7 * k, 2.6 * k, 2 * k, "g")
    for i in range(4):
        b.box(x + (1.5 + i * 3.2) * k, y + 7.6 * k, 2.4 * k, .8 * k, "g")


def wallet(b, cx, y, k):
    """A wallet standing on y, with a note showing and a clasp."""
    w, h = 15 * k, 9.8 * k
    x, y = cx - w / 2, y - h
    b.box(x + 2 * k, y - 1.6 * k, 9 * k, 3 * k); b.box(x + 2.5 * k, y - 1.1 * k, 8 * k, 3 * k, "g")
    b.box(x + .5 * k, y, w - k, h); b.box(x, y + .5 * k, w, h - k)
    b.box(x + k, y + 1.6 * k, w - 2 * k, .4 * k, "s")
    b.box(x + 9.4 * k, y + 3.7 * k, 5.6 * k, 3.8 * k, "g"); b.box(x + 9.9 * k, y + 4.2 * k, 5.1 * k, 2.8 * k)
    b.dot(x + 11.7 * k, y + 5.6 * k, .7 * k, "g")


def draw(shape):
    b, at = thumblib.Board(shape, PAPER), LAYOUT[shape]
    far, near, k, mid = at["far"], at["near"], at["k"], b.cols / 2
    half = lambda y: at["half"][0] + (at["half"][1] - at["half"][0]) * (y - far) / (near - far)
    a, z = half(far), half(near)
    b.poly([(mid - a, far), (mid + a, far), (mid + z, near), (mid - z, near)], "s")
    for s in (-1, 0, 1):                                        # the white lines of the two lanes
        p, q = .22, .6
        b.poly([(mid + s * a - p, far), (mid + s * a + p, far), (mid + s * z + q, near), (mid + s * z - q, near)], "g" if s == 0 else "m")
    n = 2 * a / 16                                              # the finish, in chequers
    b.box(mid - a, far - 2 * n, 2 * a, 2 * n, "g")
    for i in range(16):
        b.box(mid - a + i * n, far - (1 + i % 2) * n, n, n)
    b.frame(mid - a - .3, far - 2 * n - .3, 2 * a + .6, 2 * n + .6, "m", .3)
    for y in at["hurdles"][::-1]:                               # the farthest first
        w = half(y)
        x0, x1, h, t = mid + w * .12, mid + w * .83, w * at["tall"] * 1.08, w * .034
        for x in (x0 + t, x1 - 2 * t):
            b.box(x, y - h, t, h); b.box(x - t * 1.3, y - t, t * 3.6, t)
        b.box(x0, y - h, x1 - x0, h * .48); b.box(x0 + t * .7, y - h + t * .7, x1 - x0 - 1.4 * t, h * .48 - 1.4 * t, "y")
    y = near - 1.6 * k
    card(b, mid - half(y - 5 * k) / 2, y, k)
    wallet(b, mid + half(y - 5 * k) / 2, y, k)
    return b.image()
