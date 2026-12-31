"""Who is litigating cheque bounce cases? (5 June 2023).

Shows   A pile of ten cheques of an Indian bank. Five carry a yellow tab, and the tab in front has a bank on it.
Yellow  Five of the ten: the cases filed by financial firms in Mumbai.
Finding "Finance firms filed 53% of cases, non-financial firms 28%, and individuals 19%." The table gives 52.8%,
        rounded here to five in ten.
Picture Traveller's cheque for one hundred rupees, Central Bank of India, 1945. Public domain, Wikimedia Commons:
        File:India Travellers Cheque Central Bank 100 Rupees 1945 F A.jpg
Checked The bank, the amount and the year can be read on the cheque itself.
Stands for  It is a traveller's cheque of 1945, not the ordinary cheque of these cases, and is not in the article.
Changed in the picture  One cheque is repeated ten times, cut at its printed border and reduced to four tones.
        The tab covers the engraved figure at its left end.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib
from PIL import Image, ImageFilter

FOLDER = "2023/06/who-is-litigating-cheque-bounce-cases"
PAPER = "beige"
KIND = "real picture"
CREDIT = "Traveller's cheque for one hundred rupees, Central Bank of India, 1945 (part of it, repeated). Public domain, via Wikimedia Commons."
ALT = "A pile of ten old Indian bank cheques, five of them marked with a yellow tab, the front one showing a small bank building."
WORK = thumblib.CACHE / "who-is-litigating-cheque-bounce-cases"
CHEQUE = "File:India Travellers Cheque Central Bank 100 Rupees 1945 F A.jpg"

# width of a cheque, left edge of the one at the back, and how far each next one moves across and down
LAYOUT = {"square": (58, 3, 0, 3.8), "wide": (43, 19, -1.875, 1.62)}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    p = b.p
    W, x0, across, step = LAYOUT[shape]
    im = thumblib.commons(CHEQUE, WORK)
    k = im.size[0] / 1600
    im = im.crop(tuple(round(v * k) for v in (42, 42, 1566, 664)))
    H = W * im.size[1] / im.size[0]
    z = W / 58                                             # size of the tab and of the bank on it
    im = im.resize((round(W * 50), round(H * 50)), Image.LANCZOS)
    g = thumblib.lum(im.filter(ImageFilter.GaussianBlur(1.5 * z)))
    art = Image.fromarray(thumblib.poster(g, [0.36, 0.56, 0.72], [p["m"], p["s"], p["q"], p["g"]]))
    y0 = (b.rows - H - 9 * step) / 2
    for i in range(10):
        x, y = x0 + i * across, y0 + i * step
        b.box(x - 0.35, y - 0.5, W + 0.7, H + 0.85, "m")
        b.im.paste(art, (round(x * 50), round(y * 50)))
        if i % 2:
            b.box(x, y, 13.5 * z, H if i == 9 else step - 0.5, "y")
    y += (H - 11 * z) / 2                                  # the bank, on the cheque in front
    for i in range(3):
        b.box(x + (5.25 - i * 2) * z, y + i * z, (3 + i * 4) * z, z, "m")
    b.box(x + 1.25 * z, y + 3 * z, 11 * z, z, "m")
    for i in range(3):
        b.box(x + (2 + i * 3.75) * z, y + 4.75 * z, 2 * z, 3.75 * z, "m")
    b.box(x + 1.25 * z, y + 9.25 * z, 11 * z, 1.75 * z, "m")
    tones = [p[c] for c in "gqsmy"]                        # few tones, so the file stays small
    tones += [thumblib.mix(p[u], p[v], .5) for u, v in ("gq", "qs", "sm", "gm", "qm", "ym")]
    few = Image.new("P", (1, 1))
    few.putpalette([c for t in tones for c in t] + list(tones[0]) * (256 - len(tones)))
    return b.image().quantize(palette=few, dither=Image.NONE).convert("RGB")
