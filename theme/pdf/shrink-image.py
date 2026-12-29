#!/usr/bin/env python3
"""Resample an article's pictures for its PDF. Called by leap-pdf.lua.

A PDF may not be larger than 5 MB (a Google Scholar limit), and a satellite
picture of 5 MB serves nobody on paper. So each picture is brought down to
what print needs, and the copy is kept in _cache/pdf-images/ (ignored by
git). The pictures beside the article, which the web page uses, are never
changed.

  photographs, satellite pictures   JPEG, about 150 dots to the inch at the
                                    width of the column
  line charts, diagrams, tables     PNG, about 220 dots to the inch (a JPEG
                                    smears thin lines and small type)
  a GIF, WebP, TIFF or BMP          the first frame, in one of the two forms
                                    above (LaTeX reads none of these)

Which of the two a picture is, is decided by trying: if the PNG is less than
seven times the size of the JPEG, it is a drawing and stays a PNG. If the pictures of one
article still add up to more than the budget, the photographs are made
smaller, step by step, until they fit.

Input, on stdin:  {"cache": dir, "width_in": 5.3, "images": [absolute paths]}
Output, stdout:   {"images": {source: {"path": ..., "bytes": n, "kind": ...}},
                   "messages": [...]}
"""
import hashlib
import io
import json
import os
import sys

from PIL import Image

VERSION = "4"               # change to throw the cache away
DPI_PHOTO, DPI_LINE = 150, 220
JPEG_QUALITY = 82
BUDGET = 4_200_000          # bytes of pictures per article; the PDF limit is 5 MB
DRAWING = 7                 # a PNG up to this many times its JPEG is a drawing
SMALL = 150_000             # a picture this small is left alone unless LaTeX cannot read it
READABLE = {".png", ".jpg", ".jpeg"}
Image.MAX_IMAGE_PIXELS = None


def flatten(im):
    """RGB on white: a PDF page is white, and JPEG has no transparency."""
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        return bg
    if im.mode == "L":
        return im
    return im.convert("RGB")


def resized(im, width):
    if im.width <= width:
        return im
    return im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)


def encode(im, kind, dpi, quality=JPEG_QUALITY):
    buf = io.BytesIO()
    if kind == "png":
        im.save(buf, "PNG", optimize=True, dpi=(dpi, dpi))
    else:
        im.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True, progressive=True,
                               dpi=(round(dpi), round(dpi)))
    return buf.getvalue()


def source_dpi(im):
    d = im.info.get("dpi")
    try:
        x = float(d[0]) if d else 0
    except (TypeError, ValueError, IndexError):
        x = 0
    return x if x >= 20 else 72.0     # LaTeX assumes 72 when a picture does not say


def process(src, width_in, scale=1.0):
    """-> (bytes or None for "use the source", kind)"""
    ext = os.path.splitext(src)[1].lower()
    size = os.path.getsize(src)
    with Image.open(src) as opened:
        opened.seek(0)
        im = flatten(opened.copy())
        dpi_in = source_dpi(opened)
    # the width it prints at: its own, or the column if it is wider than that
    print_in = min(width_in, im.width / dpi_in)
    line_px = max(1, round(print_in * DPI_LINE))
    photo_px = max(1, round(print_in * DPI_PHOTO * scale))
    png_im, jpg_im = resized(im, line_px), resized(im, photo_px)
    jpg = encode(jpg_im, "jpeg", jpg_im.width / print_in)
    # A drawing compresses well as PNG; a photograph does not. Measured on the
    # articles of 2026: the PNG of a chart is 2 to 5 times its JPEG, the PNG
    # of a satellite picture 9 to 15 times.
    png = encode(png_im, "png", png_im.width / print_in) if scale == 1.0 else None
    if png is not None and (len(png) <= DRAWING * len(jpg) or len(png) <= SMALL):
        data, kind = png, "png"
    else:
        data, kind = jpg, "jpeg"
    if ext in READABLE and (size <= SMALL or len(data) >= 0.9 * size) and scale == 1.0:
        return None, "original"
    return data, kind


def main():
    req = json.load(sys.stdin)
    cache, width_in = req["cache"], float(req["width_in"])
    os.makedirs(cache, exist_ok=True)
    out, messages = {}, []

    def run(src, scale):
        st = os.stat(src)
        key = hashlib.sha1(f"{VERSION}|{src}|{st.st_mtime_ns}|{st.st_size}|{width_in}|{scale}".encode()).hexdigest()[:20]
        stem = os.path.join(cache, key)
        for kind, ext in (("png", ".png"), ("jpeg", ".jpg")):
            if os.path.exists(stem + ext):
                return {"path": stem + ext, "bytes": os.path.getsize(stem + ext), "kind": kind}
        if os.path.exists(stem + ".keep"):
            return {"path": src, "bytes": st.st_size, "kind": "original"}
        data, kind = process(src, width_in, scale)
        if data is None:
            open(stem + ".keep", "w").close()
            return {"path": src, "bytes": st.st_size, "kind": "original"}
        path = stem + (".png" if kind == "png" else ".jpg")
        with open(path + ".tmp", "wb") as f:
            f.write(data)
        os.replace(path + ".tmp", path)
        return {"path": path, "bytes": len(data), "kind": kind}

    for src in req["images"]:
        try:
            out[src] = run(src, 1.0)
        except Exception as e:                      # one bad picture must not stop the build
            messages.append(f"{os.path.basename(src)}: left as it is ({e})")

    # still too much: make the photographs smaller until the article fits
    scale = 1.0
    while sum(r["bytes"] for r in out.values()) > BUDGET and scale > 0.5:
        scale = round(scale * 0.85, 3)
        for src, r in list(out.items()):
            if r["kind"] == "jpeg" or (r["kind"] == "original" and src.lower().endswith((".jpg", ".jpeg"))):
                try:
                    out[src] = run(src, scale)
                except Exception as e:
                    messages.append(f"{os.path.basename(src)}: left as it is ({e})")
        messages.append(f"pictures add up to more than {BUDGET / 1e6:.1f} MB: photographs resampled at "
                        f"{round(DPI_PHOTO * scale)} dpi")
    json.dump({"images": out, "messages": messages}, sys.stdout)


if __name__ == "__main__":
    main()
