#!/usr/bin/env python3
"""Scaffold a new Leap Journal article.

Usage:
    python3 scripts/new-post.py "A review of inflation targeting" --author "Your Name"

Creates posts/YYYY/MM/<slug>/index.qmd from posts/_template.qmd with the
title, author and today's date filled in, following NAMING.md (lowercase
hyphenated slug, 3-8 words, stopwords dropped, no dates in the slug).
"""
import argparse
import datetime
import pathlib
import re
import sys

STOPWORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
             "in", "is", "it", "of", "on", "or", "the", "to", "with"}
ROOT = pathlib.Path(__file__).resolve().parent.parent


def slugify(title: str) -> str:
    words = re.sub(r"[^a-z0-9 ]", "", title.lower()).split()
    kept = [w for w in words if w not in STOPWORDS] or words
    return "-".join(kept[:8])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title")
    parser.add_argument("--author", default="AUTHOR NAME")
    args = parser.parse_args()

    today = datetime.date.today()
    slug = slugify(args.title)
    post_dir = ROOT / "posts" / f"{today:%Y}" / f"{today:%m}" / slug
    if post_dir.exists():
        print(f"error: {post_dir} already exists", file=sys.stderr)
        return 1

    template = (ROOT / "posts" / "_template.qmd").read_text()
    body = (template
            .replace("TITLE HERE", args.title)
            .replace("AUTHOR NAME", args.author)
            .replace("9999-01-01", today.isoformat()))
    # Drop the explanatory comment at the top of the template
    body = re.sub(r"^---\n(#[^\n]*\n)+", "---\n", body)

    post_dir.mkdir(parents=True)
    (post_dir / "index.qmd").write_text(body)
    print(f"created {post_dir.relative_to(ROOT)}/index.qmd")
    rel = post_dir.relative_to(ROOT)
    print("next: 1. write the article; name its figures 01-short-description.png, 02-... (NAMING.md)")
    print(f"      2. make the two thumbnails:  scripts/new-thumbnail.sh {rel}")
    print("         (or by hand: prompts/thumbnails/README.md)")
    print("      3. fill in the header (authors, abstract, description, topics); a new author")
    print("         goes into authors/_authors.yml first (CITATIONS.md)")
    print(f"      4. set draft: false, then check everything and build the PDF:  scripts/check-article.sh {rel}")
    print(f"      5. read _site/{rel}/index.pdf once, `quarto preview`, then commit and push.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
