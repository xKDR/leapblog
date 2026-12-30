#!/usr/bin/env python3
"""Lay three thumbnail options on one sheet, for a person to choose from.

  .venv/bin/python scripts/make-options-sheet.py SLUG

Reads, from the article's working folder _cache/thumbnails/SLUG/:

  option-a.png, option-b.png, option-c.png    the three squares, 1600 x 1600
  options.json                                what to print beside them:

    {"title": "Is Kerala really credit-deficient?",
     "finding": "About three rupees in every ten deposited in Kerala come from non-residents.",
     "options": {
       "a": {"shows": "...", "yellow": "...", "weakness": "..."},
       "b": {"shows": "...", "yellow": "...", "weakness": "...", "credit": "Outline: Natural Earth. ..."},
       "c": {"shows": "...", "yellow": "...", "weakness": "..."}},
     "pick": "b", "why": "..."}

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
KINDS = {"a": "The place", "b": "The real picture", "c": "The number"}
INK, SOFT, RULE, PAPER, YELLOW, SAND = "#161615", "#5c5b57", "#d9d5ca", "#FFFEFA", "#FFCE00", "#F1E9D6"
W, PAD, GAP = 2400, 80, 50
BIG = (W - 2 * PAD - 2 * GAP) // 3          # 713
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
    missing = [k for k in "abc" if not (work / f"option-{k}.png").exists() or k not in spec.get("options", {})]
    if missing:
        sys.exit(f"error: option {', '.join(missing).upper()} is missing its picture or its notes in {work.relative_to(ROOT)}/")

    sheet = Image.new("RGB", (W, 4000), PAPER)
    d = ImageDraw.Draw(sheet)
    y = PAD
    d.text((PAD, y), "THE LEAP JOURNAL  ·  THUMBNAIL OPTIONS", font=LABEL(26), fill=SOFT)
    y = para(d, PAD, y + 56, spec["title"], SERIF(62), W - 2 * PAD, lead=1.15) + 14
    y = para(d, PAD, y, "The finding: " + spec["finding"], TEXT(34), W - 2 * PAD - 500, SOFT) + 24
    d.rectangle([PAD, y, W - PAD, y + 3], fill=INK)
    top = y + 44

    ends = []
    for i, k in enumerate("abc"):
        o = spec["options"][k]
        x = PAD + i * (BIG + GAP)
        y = top
        d.rectangle([x, y, x + 62, y + 62], fill=YELLOW if spec.get("pick") == k else INK)
        d.text((x + 31, y + 31), k.upper(), font=LABEL(38), fill=INK if spec.get("pick") == k else PAPER, anchor="mm")
        d.text((x + 84, y + 31), KINDS[k].upper(), font=LABEL(26), fill=INK, anchor="lm")
        y += 86
        im = Image.open(work / f"option-{k}.png").convert("RGB")
        if im.size != (1600, 1600):
            sys.exit(f"error: option-{k}.png is {im.size[0]} x {im.size[1]}, not 1600 x 1600")
        sheet.paste(linen(im.resize((BIG, BIG), Image.LANCZOS)), (x, y))
        y += BIG + 22
        sheet.paste(linen(im.resize((CARD, CARD), Image.LANCZOS)), (x, y))
        d.text((x + CARD + 24, y + 2), "AT THE SIZE OF A CARD", font=LABEL(20), fill=SOFT)
        yy = para(d, x + CARD + 24, y + 36, o["shows"], TEXT(28), BIG - CARD - 24)
        y = max(y + CARD, yy) + 26
        for label, key in (("YELLOW", "yellow"), ("WEAK POINT", "weakness"), ("PICTURE FROM", "credit")):
            if o.get(key):
                d.rectangle([x, y, x + BIG, y + 1], fill=RULE)
                d.text((x, y + 16), label, font=LABEL(20), fill=SOFT)
                y = para(d, x, y + 48, o[key], TEXT(28), BIG) + 18
        ends.append(y)

    y = max(ends) + 30
    d.rectangle([PAD, y, W - PAD, y + 3], fill=INK)
    y += 36
    if spec.get("pick") and spec.get("why"):
        y = para(d, PAD, y, f"We would pick {spec['pick'].upper()}. {spec['why']}", TEXT(34), W - 2 * PAD - 500) + 16
    y = para(d, PAD, y, "Reply with a letter, A, B or C, and anything you would change.", SERIF(38), W - 2 * PAD) + PAD - 20
    out = work / "options.png"
    sheet.crop((0, 0, W, y)).save(out, optimize=True)
    print(f"saved {out.relative_to(ROOT)}  ({W} x {y})")


if __name__ == "__main__":
    main()
