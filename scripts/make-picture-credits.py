#!/usr/bin/env python3
"""Write picture-credits.qmd: who made the pictures the thumbnails start from.

    .venv/bin/python scripts/make-picture-credits.py

A thumbnail that starts from someone else's picture (a photograph, a satellite
view, an old print) has its credit in the article's header, on one line:

    thumbnail-credit: "The Srisailam dam. Photograph by Icy-max241, CC0, ..."

Most of those licences ask that the maker be named. The journal does it on one
page for the whole site, linked from the foot of every page, and prints nothing
on the article itself. Quarto runs this before each build; the page is written
again only when a credit has changed.
"""
import pathlib
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("This script needs PyYAML. Run it with the project's Python: .venv/bin/python " + " ".join(sys.argv))

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "picture-credits.qmd"
HEAD = """---
title: "Picture credits"
toc: false
leap-banner: true   # section masthead (theme/partials/title-block.html)
---

<!-- Written by scripts/make-picture-credits.py from the thumbnail-credit line of each article. Do not edit here. -->

Some of the pictures beside our articles start from a photograph, a map, a
satellite view or an old print that someone else made. We changed the colours
and drew over them. These are the sources, newest article first.

"""


def plain(text):
    """Text that markdown must show exactly as it is."""
    return re.sub(r"([\\`*_{}\[\]<>#$@~^|])", r"\\\1", " ".join(str(text).split()))


def main():
    rows = []
    for qmd in [*ROOT.glob("posts/*/*/*/index.qmd"), *ROOT.glob("announcements/*/*/*/index.qmd")]:
        meta = yaml.safe_load(qmd.read_text(encoding="utf-8").split("---\n", 2)[1]) or {}
        if meta.get("thumbnail-credit") and not meta.get("draft"):
            rows.append((str(meta["date"]), qmd.relative_to(ROOT).as_posix(), meta))
    rows.sort(key=lambda r: (r[0], r[1]), reverse=True)
    page = HEAD + "\n\n".join(
        f"[{plain(m['title'])}]({path})\\\n{plain(m['thumbnail-credit'])}" for _, path, m in rows) + "\n"
    if not PAGE.exists() or PAGE.read_text(encoding="utf-8") != page:
        PAGE.write_text(page, encoding="utf-8")
        print(f"picture credits: {len(rows)} written")


if __name__ == "__main__":
    main()
