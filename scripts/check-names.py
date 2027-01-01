#!/usr/bin/env python3
"""Check that files are named, placed and sized as NAMING.md says.

    .venv/bin/python scripts/check-names.py                         # everything
    .venv/bin/python scripts/check-names.py posts/2026/12/my-slug   # one article

It reads; it never renames or edits anything. It exits 1 if it finds an
error, so it can sit in front of a commit or a deploy. What it checks:

  names        lowercase letters, digits and hyphens, in every content,
               theme, script and asset folder
  articles     posts/YYYY/MM/slug/ and announcements/YYYY/MM/slug/, each
               with index.qmd
  thumbnails   thumbnail-square.png 1600x1600 (the one the site shows) and
               thumbnail.png 1600x900 (link previews), and `image: thumbnail.png`;
               each under 2 MB; `thumbnail-credit`, if there, one plain line
  figures      NN-short-description.ext, beside index.qmd
  authors      authors/first-last.qmd with authors/img/first-last.png

A "known exception" is something older than the rule. It is listed so it is
not forgotten, and does not fail the check.
"""
import pathlib
import re
import sys

try:
    from PIL import Image
except ImportError:                      # sizes are skipped, names still checked
    Image = None

ROOT = pathlib.Path(__file__).resolve().parent.parent

NAME = re.compile(r"^_?[a-z0-9]+(?:[-.][a-z0-9]+)*$")          # kebab-case, optional leading _ for infrastructure
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FIGURE = re.compile(r"^\d\d-[a-z0-9]+(?:-[a-z0-9]+)*\.(?:png|jpe?g|gif|svg|webp|mp4|webm)$")
# Two shapes since 2026-12-30: the site shows the square everywhere; the wide
# one is for link-preview cards. The tall shape was dropped.
THUMBS = {"thumbnail.png": (1600, 900), "thumbnail-square.png": (1600, 1600)}
THUMB_KB = 2000        # a drawn thumbnail is about 50 KB; one that starts from a real picture is far larger
ARTICLE_FILES = {"index.qmd", "refs.bib", *THUMBS}
# what a render leaves beside an article; never content, never checked
BUILT = {"index.html", "index.pdf", "index.tex", "index.aux", "index.log", "index_files", "index-listing.json",
         "__pycache__"}
# documents named by convention, in capitals
DOCS = {"README.md"}

# folders whose every file and folder name must be kebab-case
NAMED = ["posts", "announcements", "authors", "authoring", "articles", "assets", "js", "ejs",
         "theme", "includes", "scripts", "prompts"]
# inside them, names that belong to someone else and are kept as they came
FOREIGN = ["assets/logo/official",     # the designer's original logo files
           "assets/fonts",             # font files keep their foundry names
           "js/vendor"]                # third-party scripts
# older than the rule: reported, not failed. Remove a line when it is fixed.
KNOWN = {
    # "posts/YYYY/MM/slug/some-folder": "what is wrong with it",
}

errors, known = [], []


def err(path, msg):
    errors.append(f"{path}: {msg}")


def rel(p):
    return p.relative_to(ROOT).as_posix()


def under(path, roots):
    return any(path == r or path.startswith(r + "/") for r in roots)


def check_names():
    for top in NAMED:
        base = ROOT / top
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            r = rel(p)
            if under(r, FOREIGN) or under(r, KNOWN) or any(part in BUILT or part.startswith(".") for part in p.parts):
                continue
            if p.name not in DOCS and not NAME.match(p.name):
                err(r, "name must be lowercase letters, digits and hyphens")


def front_matter(qmd):
    text = qmd.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return m.group(1) if m else ""


def check_article(folder):
    r = rel(folder)
    parts = r.split("/")
    if len(parts) != 4 or not re.fullmatch(r"\d{4}", parts[1]) or not re.fullmatch(r"0[1-9]|1[0-2]", parts[2]):
        err(r, "an article folder is posts/YYYY/MM/slug or announcements/YYYY/MM/slug")
        return
    if not SLUG.match(parts[3]):
        err(r, "slug must be lowercase words joined by hyphens")
    qmd = folder / "index.qmd"
    if not qmd.is_file():
        err(r, "index.qmd is missing")
        return
    fm = front_matter(qmd)

    have = [n for n in THUMBS if (folder / n).is_file()]
    if have or parts[0] == "posts":
        for name, size in THUMBS.items():
            f = folder / name
            if not f.is_file():
                err(f"{r}/{name}", "missing")
            elif Image is not None:
                with Image.open(f) as im:
                    if im.format != "PNG":
                        err(f"{r}/{name}", f"must be a PNG, is {im.format}")
                    if im.size != size:
                        err(f"{r}/{name}", f"must be {size[0]} x {size[1]}, is {im.size[0]} x {im.size[1]}")
                if f.stat().st_size > THUMB_KB * 1024:
                    err(f"{r}/{name}", f"is {f.stat().st_size // 1024} KB; a thumbnail stays under {THUMB_KB} KB "
                                       "(thumblib.write() cuts a picture with smooth tones to 256 colours)")
        if not re.search(r"^image:\s*thumbnail\.png\b", fm, re.M):
            err(f"{r}/index.qmd", "front matter needs `image: thumbnail.png`")
    # the credit for a thumbnail that starts from someone else's picture: one plain line
    credit = re.search(r"^thumbnail-credit:[ \t]*(.*)$", fm, re.M)
    if credit:
        text = credit.group(1).strip().strip("\"'")
        if not text or text in (">", "|", ">-", "|-"):
            err(f"{r}/index.qmd", "`thumbnail-credit` must be one line of text in quotes, or be left out")
        elif "\u2014" in text or "\u2013" in text:
            err(f"{r}/index.qmd", "`thumbnail-credit` has a dash; use a comma or a full stop")
    for stray in sorted(folder.glob("thumbnail*")):
        if stray.name not in THUMBS:
            err(rel(stray), "not one of the two thumbnail names (" + ", ".join(THUMBS) + ")")

    for p in sorted(folder.iterdir()):
        pr = rel(p)
        if p.name in ARTICLE_FILES or p.name in BUILT or p.name.startswith((".", "thumbnail")):
            continue
        if pr in KNOWN:
            known.append(f"{pr}: {KNOWN[pr]}")
        elif p.is_dir():
            if p.name != "data":
                err(pr, "the only folder an article may hold is data/; figures sit beside index.qmd")
        elif p.suffix == ".bib":
            continue
        elif not FIGURE.match(p.name):
            err(pr, "a figure is NN-short-description.ext, numbered in order of appearance")


def check_authors():
    base = ROOT / "authors"
    for qmd in sorted(base.glob("*.qmd")):
        if qmd.name == "index.qmd":
            continue
        # only a person with a photograph has a picture (scripts/make-authors.py)
        want = f"/authors/img/{qmd.stem}.png"
        if want in qmd.read_text(encoding="utf-8") and not (base / "img" / (qmd.stem + ".png")).is_file():
            err(rel(qmd), f"shows a photograph, but there is no {want[1:]}")
    for img in sorted((base / "img").glob("*")):
        if img.suffix != ".png":
            err(rel(img), "author pictures are PNG")
        elif not (base / (img.stem + ".qmd")).is_file():
            err(rel(img), f"no author page authors/{img.stem}.qmd")


def articles():
    for top in ("posts", "announcements"):
        for qmd in sorted((ROOT / top).glob("*/*/*/index.qmd")):
            yield qmd.parent
        for d in sorted((ROOT / top).glob("*/*/*")):
            if d.is_dir() and not (d / "index.qmd").is_file():
                yield d


def main(argv):
    if argv:
        for a in argv:
            folder = (ROOT / a.rstrip("/")).resolve()
            if folder.name == "index.qmd":
                folder = folder.parent
            if not folder.is_dir():
                err(a, "no such folder")
                continue
            check_article(folder)
    else:
        check_names()
        for folder in articles():
            check_article(folder)
        check_authors()

    for k in known:
        print("known exception  " + k)
    for e in errors:
        print("ERROR  " + e)
    what = ", ".join(argv) if argv else "the whole repository"
    print(f"\n{len(errors)} error(s), {len(known)} known exception(s) in {what}.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
