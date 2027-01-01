"""Thumbnail for "The Indian bankruptcy reform: The state of the art, 2018" (22 December 2018).

Shows: twenty firms that went into the insolvency process. One works again (black, with smoke), four were
liquidated (pale) and fifteen are still waiting (yellow).

Yellow: the fifteen still waiting. The article's table "As of September 2018": 52 resolved, 212 liquidated,
816 ongoing, which is 1, 4 and 15 in twenty when rounded (4.8, 19.6 and 75.6 per cent).

Illustrative: the shares are rounded to twentieths. The three numbers of the table are all that is counted;
cases dismissed on appeal are left out. The factories stand for firms of any kind."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

FOLDER = "2018/12/the-indian-bankruptcy-reform-state-of"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "Twenty factories in rows: fifteen in yellow, four pale and one black with smoke rising."
WORK = tl.CACHE / "the-indian-bankruptcy-reform-state-of"

# size of a factory, space between them across and down, top of the first row (cells)
LAYOUT = {"square": (1.0, 2.6, 6, None), "wide": (.7, 5.5, 3.2, 2.2)}


def factory(b, x, y, k="m", win="g", u=1.0, smoke=False):
    """A works 9 wide and 8 high at u = 1, its base at y + 8u."""
    b.box(x, y, 1.7 * u, 8 * u, k)
    for i in range(3):
        a = x + (1.7 + i * 2.43) * u
        b.poly([(a, y + 4.9 * u), (a, y + 2.4 * u), (a + 2.45 * u, y + 4.9 * u)], k)
    b.box(x, y + 4.8 * u, 9 * u, 3.2 * u, k)
    for i in range(3):
        b.box(x + (1.5 + i * 2.5) * u, y + 5.9 * u, 1.1 * u, 1.1 * u, win)
    if smoke:
        for dx, dy in ((.4, -1.5), (1.3, -2.7), (2.5, -3.5)):
            b.box(x + dx * u, y + dy * u, .9 * u, .9 * u, k)


def draw(shape):
    b = tl.Board(shape, PAPER)
    u, gx, gy, top = LAYOUT[shape]
    w, h = 9 * u, 8 * u
    x0 = (64 - 5 * w - 4 * gx) / 2
    y0 = (64 - 4 * h - 3 * gy) / 2 + .6 if top is None else top
    for n in range(20):
        i, j = n % 5, n // 5
        x, y = x0 + i * (w + gx), y0 + j * (h + gy)
        if n < 15:
            factory(b, x, y, "y", "m", u)
        elif n < 19:
            factory(b, x, y, "s", "s", u)
        else:
            factory(b, x, y, "m", "g", u, smoke=True)
    for j in range(4):
        b.box(x0 - .6 * u, y0 + j * (h + gy) + h, 64 - 2 * x0 + 1.2 * u, .6 * u, "m")
    return b.image()
