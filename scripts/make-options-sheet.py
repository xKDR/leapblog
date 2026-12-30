#!/usr/bin/env python3
"""Lay a thumbnail's options on one sheet, for a person to choose from.

  .venv/bin/python scripts/make-options-sheet.py SLUG

Reads, from the article's working folder _cache/thumbnails/SLUG/:

  option-a.png, option-b.png, [option-c.png]  two or three squares, 1600 x 1600
  now.png                                     optional: the thumbnail the article has now
  options.json                                what to print beside them:

    {"title": "Is Kerala really credit-deficient?",
     "finding": "About three rupees in every ten deposited in Kerala come from non-residents.",
     "options": {
       "a": {"kind": "real picture", "shows": "...", "yellow": "...", "weakness": "...",
             "credit": "Outline: Natural Earth. ..."},
       "b": {"kind": "drawn idea", "shows": "...", "yellow": "...", "weakness": "..."},
       "c": {"kind": "object", "shows": "...", "yellow": "...", "weakness": "..."}},
     "now": "Two stacks of coins.",
     "pick": "a", "why": "..."}

kind is "real picture", "drawn idea" or "object". pick is a letter, or "now" to
say the current one should stay.

Writes options.png there: each option large and at the size of a card in the
Articles list, with the site's linen laid over it, and its notes underneath.
It is one PNG so that it can be sent to an author by email or chat. They
answer with a letter and any change they want.
"""
import json
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
INK, SOFT, RULE, PAPER, YELLOW, SAND = "#161615", "#5c5b57", "#d9d5ca", "#FFFEFA", "#FFCE00", "#F1E9D6"
W, PAD, GAP = 2400, 80, 50
CARD = 220


def font(name, size):
    try:
        return ImageFont.truetype(str(FONTS / name), size)
    except OSError:
        return ImageFont.load_default(size)


SERIF = lambda s: font("Spectral-Medium.ttf", s)
TEXT = lambda s: font("Spectral-Regular.ttf", s)
LABEL = lambda s: font("PublicSans-SemiBold.ttf", s)


def wrap(d, text, f, width):
    lines, line = [], ""
    for word in text.split():
        t = f"{line} {word}".strip()
        if d.textlength(t, font=f) <= width or not line:
            line = t
        else:
            lines.append(line)
            line = word
    return lines + [line] if line else lines


def para(d, x, y, text, f, width, fill=INK, lead=1.38):
    for line in wrap(d, text, f, width):
        d.text((x, y), line, font=f, fill=fill)
        y += round(f.size * lead)
    return y


def linen(im):
    """The site's linen (assets/images/linen-2x.png, multiplied) over a picture, as the browser lays it."""
    tile = Image.open(ROOT / "assets" / "images" / "linen-2x.png").convert("RGB")
    cloth = Image.new("RGB", im.size)
    for y in range(0, im.height, tile.height):
        for x in range(0, im.width, tile.width):
            cloth.paste(tile, (x, y))
    return ImageChops.multiply(im.convert("RGB"), cloth)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work = ROOT / "_cache" / "thumbnails" / sys.argv[1]
    spec = json.loads((work / "options.json").read_text())
    keys = [k for k in "abc" if k in spec.get("options", {})]
    missing = [k for k in keys if not (work / f"option-{k}.png").exists()]
    if len(keys) < 2 or missing:
        sys.exit(f"error: {work.relative_to(ROOT)}/ needs two or three options, each with its picture and its notes"
                 + (f" (no picture for {', '.join(missing).upper()})" if missing else ""))
    cols = (["now"] if (work / "now.png").exists() else []) + keys
    big = (W - 2 * PAD - (len(cols) - 1) * GAP) // len(cols)
    pick = spec.get("pick")

    sheet = Image.new("RGB", (W, 4400), PAPER)
    d = ImageDraw.Draw(sheet)
    y = PAD
    d.text((PAD, y), "THE LEAP JOURNAL  \u00b7  THUMBNAIL OPTIONS", font=LABEL(26), fill=SOFT)
    y = para(d, PAD, y + 56, spec["title"], SERIF(62), W - 2 * PAD, lead=1.15) + 14
    y = para(d, PAD, y, "The finding: " + spec["finding"], TEXT(34), W - 2 * PAD - 500, SOFT) + 24
    d.rectangle([PAD, y, W - PAD, y + 3], fill=INK)
    top = y + 44

    ends = []
    for i, k in enumerate(cols):
        o = {"kind": "the thumbnail it has", "shows": spec.get("now", "")} if k == "now" else spec["options"][k]
        x = PAD + i * (big + GAP)
        y = top
        tag = "NOW" if k == "now" else k.upper()
        tw = 62 if k != "now" else round(d.textlength(tag, font=LABEL(30))) + 28
        d.rectangle([x, y, x + tw, y + 62], fill=YELLOW if pick == k else (RULE if k == "now" else INK))
        d.text((x + tw / 2, y + 31), tag, font=LABEL(38 if k != "now" else 30), fill=PAPER if (pick != k and k != "now") else INK, anchor="mm")
        d.text((x + tw + 22, y + 31), o.get("kind", "").upper(), font=LABEL(24), fill=INK, anchor="lm")
        y += 86
        im = Image.open(work / ("now.png" if k == "now" else f"option-{k}.png")).convert("RGB")
        if im.size != (1600, 1600):
            sys.exit(f"error: the picture for {tag} is {im.size[0]} x {im.size[1]}, not 1600 x 1600")
        sheet.paste(linen(im.resize((big, big), Image.LANCZOS)), (x, y))
        y += big + 22
        sheet.paste(linen(im.resize((CARD, CARD), Image.LANCZOS)), (x, y))
        d.text((x + CARD + 24, y + 2), "AT THE SIZE OF A CARD", font=LABEL(20), fill=SOFT)
        yy = para(d, x + CARD + 24, y + 36, o.get("shows", ""), TEXT(28), big - CARD - 24)
        y = max(y + CARD, yy) + 26
        for label, key in (("YELLOW", "yellow"), ("WEAK POINT", "weakness"), ("PICTURE FROM", "credit")):
            if o.get(key):
                d.rectangle([x, y, x + big, y + 1], fill=RULE)
                d.text((x, y + 16), label, font=LABEL(20), fill=SOFT)
                y = para(d, x, y + 48, o[key], TEXT(28), big) + 18
        ends.append(y)

    y = max(ends) + 30
    d.rectangle([PAD, y, W - PAD, y + 3], fill=INK)
    y += 36
    if pick and spec.get("why"):
        lead = "We would keep the one it has now." if pick == "now" else f"We would pick {pick.upper()}."
        y = para(d, PAD, y, f"{lead} {spec['why']}", TEXT(34), W - 2 * PAD - 500) + 16
    letters = ", ".join(k.upper() for k in keys[:-1]) + f" or {keys[-1].upper()}"
    keep = ' or "keep"' if "now" in cols else ""
    y = para(d, PAD, y, f"Reply with a letter, {letters}{keep}, and anything you would change.", SERIF(38), W - 2 * PAD) + PAD - 20
    out = work / "options.png"
    sheet.crop((0, 0, W, y)).save(out, optimize=True)
    print(f"saved {out.relative_to(ROOT)}  ({W} x {y})")


if __name__ == "__main__":
    main()
