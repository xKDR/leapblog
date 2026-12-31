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

A round of newly migrated articles, which have no thumbnail yet, has its own
page (page-new.html) with a, b and c only:

  build.py --round 3 --new _cache/thumbnails/_batches-new.txt

The file names the folders (`label: posts/YYYY/MM/slug ...`). Each article's id,
here and in the saved picks, is YYYY-MM-slug, because two articles can share a
slug. Pictures are written as JPEG at 800 px, at most 150 KB each.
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


def author_name(a):
    n = a.get("name", a) if isinstance(a, dict) else a
    if isinstance(n, dict):
        return n.get("literal") or f"{n.get('given', '')} {n.get('family', '')}".strip()
    return str(n)


def jpeg(src, dst, limit=150_000):
    im = Image.open(src).convert("RGB").resize((800, 800), Image.LANCZOS)
    for q in (88, 84, 80, 76, 72, 68, 62, 56):
        im.save(dst, "JPEG", quality=q, optimize=True, progressive=True)
        if dst.stat().st_size <= limit:
            return
    print(f"  problem: {dst.name} is still {dst.stat().st_size} bytes")


def build_new(out, round_name, listing):
    """A round of articles that have no thumbnail yet; see the top of this file."""
    import yaml

    folders = [f for line in pathlib.Path(listing).read_text().splitlines()
               if line.strip() and not line.startswith("#") for f in line.split(":", 1)[-1].split()]
    slugs = [f.split("/")[-1] for f in folders]
    (out / "img").mkdir(parents=True, exist_ok=True)
    rows, problems = [], []
    for folder, slug in zip(folders, slugs):
        _, year, month, _ = folder.split("/")
        ident = f"{year}-{month}-{slug}"
        # work folders are named by slug, with the month added where two articles share one
        w = WORK / (f"{slug}-{year}-{month}" if slugs.count(slug) > 1 else slug)
        head = yaml.safe_load((ROOT / folder / "index.qmd").read_text().split("\n---", 1)[0])
        authors = head.get("author") or []
        try:
            spec = json.loads((w / "options.json").read_text())
        except (OSError, json.JSONDecodeError) as e:
            problems.append(f"{folder}: options.json cannot be read ({e})")
            spec = {}
        opts = []
        for k in "abc":
            o, src = spec.get("options", {}).get(k), w / f"option-{k}.png"
            if not o or not src.exists():
                problems.append(f"{folder}: option {k} is missing its notes or its picture")
                continue
            dst = out / "img" / f"{ident}-{k}.jpg"
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                jpeg(src, dst)
            opts.append({"key": k, **{f: o.get(f, "") for f in ("kind", "shows", "yellow", "weakness", "credit")}})
        rows.append({"id": ident, "folder": folder, "title": head["title"], "date": str(head["date"])[:10],
                     "authors": [author_name(a) for a in (authors if isinstance(authors, list) else [authors])],
                     "description": head.get("description", ""), "suggest": spec.get("pick", ""),
                     "why": spec.get("why", ""), "options": opts})
    ids = [r["id"] for r in rows]
    if len(set(ids)) != len(ids):
        raise SystemExit("two articles have the same id")
    rows.sort(key=lambda r: r["date"], reverse=True)
    (out / "data.json").write_text(json.dumps({"articles": rows, "round": round_name}, ensure_ascii=False, indent=1).replace("<", "\\u003c"))
    page = (HERE / "page-new.html").read_text().replace("__COUNT__", str(len(rows))).replace("__ROUND__", round_name)
    (out / "index.html").write_text(page)
    for f in ("linen-1x.png", "linen-2x.png"):
        if not (out / "img" / f).exists():
            shutil.copy(ROOT / "assets" / "images" / f, out / "img" / f)
    print(f"{len(rows)} articles on the page, {sum(len(r['options']) for r in rows)} pictures")
    for p in problems:
        print("  problem:", p)


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--round")
    ap.add_argument("--only")
    ap.add_argument("--new")
    args = ap.parse_args()
    if args.new:
        if not args.round:
            ap.error("--new needs --round")
        build_new(ROOT / "_cache" / f"thumbnail-picks-{args.round}", args.round, args.new)
        return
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
