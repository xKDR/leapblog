#!/usr/bin/env python3
"""Put a round built by `build.py --new` into one file, which is what the publishing tool takes best.

  .venv/bin/python _design/thumbnail-picks/make-single.py _cache/thumbnail-picks-4

Writes ROUND/single/index.html: the page with data.json and every picture inside
it as data: URIs. How picks are saved is unchanged.
"""
import base64
import json
import pathlib
import sys


def uri(path):
    kind = "png" if path.suffix == ".png" else "jpeg"
    return f"data:image/{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def swap(page, old, new):
    if old not in page:
        raise SystemExit(f"the page no longer has: {old}")
    return page.replace(old, new)


def main():
    out = pathlib.Path(sys.argv[1])
    data = (out / "data.json").read_text()
    pictures = {}
    for a in json.loads(data)["articles"]:
        keys = [o["key"] for o in a["options"]] + (["first"] if a.get("earlier_pick") else [])
        for k in keys:
            pictures[f"{a['id']}-{k}"] = uri(out / "img" / f"{a['id']}-{k}.jpg")
    page = (out / "index.html").read_text()
    for f in ("linen-1x.png", "linen-2x.png"):
        page = swap(page, f'url("img/{f}")', f'url("{uri(out / "img" / f)}")')
    page = swap(page, '"img/" + a.id + "-" + o.key + ".jpg"', 'IMG[a.id + "-" + o.key]')
    page = swap(page, '"img/" + open.a.id + "-" + o.key + ".jpg"', 'IMG[open.a.id + "-" + o.key]')
    page = swap(page, '"img/" + a.id + "-first.jpg"', 'IMG[a.id + "-first"]')
    page = swap(page, 'build(await (await fetch("data.json")).json())', "build(DATA)")
    inlined = f"<script>\nconst DATA = {data};\nconst IMG = {json.dumps(pictures)};\n</script>\n<script>\nconst KEY"
    page = swap(page, "<script>\nconst KEY", inlined)
    (out / "single").mkdir(exist_ok=True)
    dst = out / "single" / "index.html"
    dst.write_text(page)
    print(f"{dst}: {len(pictures)} pictures, {dst.stat().st_size} bytes")


if __name__ == "__main__":
    main()
