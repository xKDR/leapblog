#!/usr/bin/env python3
"""Fetch a picture anyone may reuse, for option B of a thumbnail ("the real picture").

Everything lands in the article's working folder, _cache/thumbnails/SLUG/, which
git ignores: the picture in sources/, and a record of where it came from, its
licence and its credit line in sources.json. Look at what was fetched before
drawing on it.

  .venv/bin/python scripts/fetch-picture.py SLUG place "Suzuki Motor Gujarat"
        where a named place is (longitude, latitude), from OpenStreetMap

  .venv/bin/python scripts/fetch-picture.py SLUG satellite LON LAT HALF_KM [--from 2026-01-01 --to 2026-12-31]
        a Sentinel-2 picture reaching HALF_KM each way from the point, 10 m a pixel

  .venv/bin/python scripts/fetch-picture.py SLUG terrain LON LAT WIDTH_DEG [--shape wide]
        heights (hills, coast, plains) for a window WIDTH_DEG degrees of longitude wide

  .venv/bin/python scripts/fetch-picture.py SLUG nightlights LON LAT WIDTH_KM [--shape wide]
        lights at night around the point (NASA Black Marble, 2016), from a city to a country

  .venv/bin/python scripts/fetch-picture.py SLUG streets LON LAT WIDTH_KM [--shape wide]
        the real roads, railways, water and parks of a place, from OpenStreetMap

  .venv/bin/python scripts/fetch-picture.py SLUG outline "Kerala"
        the outline of a state or province, from Natural Earth

  .venv/bin/python scripts/fetch-picture.py SLUG search "Bombay port chart 1914"
        files on Wikimedia Commons, each with its licence and whether we may use it

  .venv/bin/python scripts/fetch-picture.py SLUG commons "File:Bombay port admiralty chart 1914.png"
        one file from Wikimedia Commons (refused unless public domain, CC0 or CC BY)

  .venv/bin/python scripts/fetch-picture.py SLUG credit
        the credit line for everything fetched so far, for `thumbnail-credit`

The rules on what may be used are at the top of scripts/thumblib.py and in
prompts/thumbnails/README.md.
"""
import argparse
import pathlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import thumblib as tl  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", help="the article's folder name, e.g. let-there-be-light-hansalpur")
    ap.add_argument("what", choices=["place", "satellite", "terrain", "nightlights", "streets", "outline", "search", "commons", "credit"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--from", dest="start")
    ap.add_argument("--to", dest="end")
    ap.add_argument("--cloud", type=float, default=2)
    ap.add_argument("--shape", choices=list(tl.SIZES), default="square")
    a = ap.parse_args()
    work = tl.CACHE / a.slug
    src = work / "sources"
    src.mkdir(parents=True, exist_ok=True)
    show = lambda p: print(f"saved {p.relative_to(tl.ROOT)}")

    if a.what == "place":
        for lon, lat, name in tl.place(" ".join(a.args)):
            print(f"{lon:.5f} {lat:.5f}   {name}")
    elif a.what == "satellite":
        lon, lat, half = map(float, a.args[:3])
        tl.satellite(lon, lat, half, work, a.start, a.end, a.cloud)
        show(sorted(src.glob("s2-*.png"), key=lambda p: p.stat().st_mtime)[-1])
    elif a.what == "terrain":
        lon, lat, width = map(float, a.args[:3])
        t = tl.terrain(lon, lat, width, a.shape, work)
        lo, hi = max(float(t.el.min()), 0), float(t.el.max())
        out = src / f"terrain-{lon:g}-{lat:g}-{width:g}-{a.shape}.png"
        Image.fromarray((np.clip((t.el - lo) / max(hi - lo, 1), 0, 1) * 255).astype(np.uint8)).save(out)
        print(f"heights from {t.el.min():.0f} m to {hi:.0f} m; white is highest")
        show(out)
    elif a.what == "nightlights":
        lon, lat, width = map(float, a.args[:3])
        v = tl.nightlights(lon, lat, width, a.shape, work)
        out = src / f"nightlights-{lon:g}-{lat:g}-{width:g}-{a.shape}.png"
        v.im.save(out)
        show(out)
    elif a.what == "streets":
        lon, lat, width = map(float, a.args[:3])
        v = tl.streets(lon, lat, width, a.shape, work)
        b = tl.Board(a.shape, "beige")
        for ring in v.water:
            b.poly([v.to(*p) for p in ring], "s")
        for ring in v.parks:
            b.poly([v.to(*p) for p in ring], "q")
        for line in v.rail:
            b.line([v.to(*p) for p in line], 0.12, "s")
        for kind, line in v.roads:
            b.line([v.to(*p) for p in line], {"motorway": 0.4, "trunk": 0.4, "primary": 0.3}.get(kind, 0.16), "m")
        out = src / f"streets-{lon:g}-{lat:g}-{width:g}-{a.shape}.png"
        b.image().save(out)
        print(f"{len(v.roads)} roads, {len(v.rail)} railway lines, {len(v.water)} waters, {len(v.parks)} parks (a plain preview; use thumblib.streets() in the drawing)")
        show(out)
    elif a.what == "outline":
        rings = tl.outline(" ".join(a.args), work)
        print(f"{len(rings)} ring(s), {sum(map(len, rings))} points; use thumblib.outline() and Terrain.mask() in the drawing")
    elif a.what == "search":
        found = tl.commons_search(" ".join(a.args))
        if not found:
            print("nothing found: try fewer, plainer words (two or three)")
        for r in found:
            print(f'{"use  " if r["usable"] else "no   "}{r["title"]}  |  {r["size"]}  |  {r["licence"] or "no licence given"}  |  {r["author"]}  |  {r["date"]}')
    elif a.what == "commons":
        tl.commons(" ".join(a.args), work)
        show(sorted(src.glob("commons-*"), key=lambda p: p.stat().st_mtime)[-1])
    if a.what not in ("place", "search"):
        line = tl.credit(work)
        print("credit so far:", line or "(nothing fetched yet)")


if __name__ == "__main__":
    main()
