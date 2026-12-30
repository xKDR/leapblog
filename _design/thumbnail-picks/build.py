#!/usr/bin/env python3
"""Build the page where the editor picks a thumbnail for every article.

  .venv/bin/python _design/thumbnail-picks/build.py

Reads every _cache/thumbnails/SLUG/ that has options.json and its option
pictures (made by the thumbnail prompt, one folder per article), and writes
_cache/thumbnail-picks/: index.html (a copy of page.html), data.json and
img/SLUG-now.webp, img/SLUG-a.webp, ... at 800 px. That folder is what gets
published as an artifact. The page saves each pick in the artifact's own
database (collection `picks`, one document per article), where Claude reads
them back.

A later round shows only some articles, and for some of them only some options:

  build.py --round 2 --only _cache/thumbnails/_round-2.txt

The file has one article a line: `slug` for all its options, or `slug: c` for
only those letters, with an optional ` | group heading` at the end. The round is
written to _cache/thumbnail-picks-2/ and published as its own artifact, so its
picks do not mix with the first round's.
"""
import argparse
import json
import pathlib
import re
import shutil

from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WORK = ROOT / "_cache" / "thumbnails"
OUT = ROOT / "_cache" / "thumbnail-picks"
KINDS = {"real picture", "drawn idea", "object"}


def front(qmd, key):
    m = re.search(rf'^{key}:\s*(.+)$', qmd.read_text(), re.M)
    return m.group(1).strip().strip('"').replace('\\"', '"') if m else ""


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--round")
    ap.add_argument("--only")
    args = ap.parse_args()
    only = None
    if args.only:
        only = {}
        for line in pathlib.Path(args.only).read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                head, _, group = line.partition("|")
                slug, _, keys = head.partition(":")
                only[slug.strip()] = (keys.replace(",", " ").split(), group.strip())
    if args.round:
        OUT = ROOT / "_cache" / f"thumbnail-picks-{args.round}"
    (OUT / "img").mkdir(parents=True, exist_ok=True)
    articles = sorted(list(ROOT.glob("posts/*/*/*/index.qmd")) + list(ROOT.glob("announcements/*/*/*/index.qmd")),
                      key=lambda p: front(p, "date"), reverse=True)
    rows, waiting, problems = [], [], []
    for qmd in articles:
        slug = qmd.parent.name
        if only is not None and slug not in only:
            continue
        keys, group = only[slug] if only is not None else ([], "")
        w = WORK / slug
        if not (w / "options.json").exists():
            waiting.append(slug)
            continue
        try:
            spec = json.loads((w / "options.json").read_text())
        except json.JSONDecodeError as e:
            problems.append(f"{slug}: options.json does not parse ({e})")
            continue
        opts = []
        now = qmd.parent / "thumbnail-square.png"
        if now.exists():
            opts.append({"key": "now", "kind": "the one it has", "shows": spec.get("now", "")})
        for k in "abc":
            o = spec.get("options", {}).get(k)
            if not o or (keys and k not in keys):
                continue
            if not (w / f"option-{k}.png").exists():
                problems.append(f"{slug}: option {k} has notes but no picture")
                continue
            if o.get("kind") not in KINDS:
                problems.append(f"{slug}: option {k} has kind {o.get('kind')!r}")
            opts.append({"key": k, **{f: o.get(f, "") for f in ("kind", "shows", "yellow", "weakness", "credit")}})
        for o in opts:
            src = now if o["key"] == "now" else w / f"option-{o['key']}.png"
            dst = OUT / "img" / f"{slug}-{o['key']}.webp"
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                Image.open(src).convert("RGB").resize((800, 800), Image.LANCZOS).save(dst, "WEBP", quality=86, method=6)
        rows.append({"slug": slug, "folder": str(qmd.parent.relative_to(ROOT)), "title": front(qmd, "title") or spec.get("title", slug),
                     "date": front(qmd, "date")[:10], "finding": spec.get("finding", ""),
                     "suggest": spec.get("pick", "") if not keys or spec.get("pick") in keys + ["now"] else "",
                     "why": spec.get("why", "") if not keys or spec.get("pick") in keys + ["now"] else "",
                     "group": group, "options": opts})
    if only is not None:
        rows.sort(key=lambda r: list(only).index(r["slug"]))
    (OUT / "data.json").write_text(json.dumps({"articles": rows, "waiting": len(waiting), "round": args.round or ""}, ensure_ascii=False, indent=1).replace("<", "\\u003c"))
    page = (HERE / "page.html").read_text()
    if args.round:
        page = page.replace("<title>Thumbnail picks</title>", f"<title>Thumbnail picks, round {args.round}</title>") \
                   .replace("Pick a thumbnail for each article</h1>", f"Round {args.round}: the ones that needed another look</h1>") \
                   .replace('const KEY = "leap-thumbnail-picks-v1";', f'const KEY = "leap-thumbnail-picks-round-{args.round}";')
    (OUT / "index.html").write_text(page)
    for f in ("linen-1x.png", "linen-2x.png"):
        if not (OUT / "img" / f).exists():
            shutil.copy(ROOT / "assets" / "images" / f, OUT / "img" / f)
    print(f"{len(rows)} articles on the page, {len(waiting)} still without options, {sum(len(r['options']) for r in rows)} pictures")
    for p in problems:
        print("  problem:", p)


if __name__ == "__main__":
    main()
