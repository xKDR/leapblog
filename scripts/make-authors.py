#!/usr/bin/env python3
"""Write the author pages, their pictures and the Authors page's cards from the
registry (authors/_authors.yml) and the articles on the site.

    .venv/bin/python scripts/make-authors.py            write them
    .venv/bin/python scripts/make-authors.py --check    write nothing; exit 1 if a page is out of date

An author gets a page when at least one article on the site carries their
name, so pages appear by themselves as articles are migrated or published.
The Authors page lists only those with five or more (articlelib.regulars()).
Run it after adding articles, after editing the registry, and after putting
a photograph in authors/photos/.

  authors/<page>.qmd       written from the template below: do not edit by
                           hand; change the registry (role, bio) and rerun
  authors/img/<page>.png   600 x 600, cropped square around the middle of
                           authors/photos/<page>.jpg (or .jpeg, .png). Only
                           for people with a photograph
  authors/index.qmd        only the cards are rewritten

A photograph is named exactly like the page: authors/photos/ajay-shah.jpg.
Any size from 600 px on the short side; the face near the middle.
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import articlelib as A
from PIL import Image, ImageOps

AUTHORS = A.ROOT / "authors"
PHOTOS = AUTHORS / "photos"
CARDS = re.compile(r"(<!-- cards -->\n)(.*?)(<!-- /cards -->)", re.S)

PAGE = '''---
title: "{name}"
toc: false
page-layout: full    # wide enough for the Figma 952px column
hide-title: true
listing:
  id: author-articles
  contents: ../posts/*/*/*/index.qmd
  include:
    author: "{match}"
  sort: "date desc"
  type: custom
  template: ../ejs/article-rows.ejs
---

<!-- Written by scripts/make-authors.py from authors/_authors.yml. Do not edit:
     change the registry and run the script again. -->

```{{=html}}
<div class="leap-page-banner leap-masthead leap-person">
  <div class="leap-person-head">
{photo}    <div class="leap-person-text">
      <div class="leap-person-kicker">Author</div>
      <h1 class="leap-person-name">{name_html}</h1>
{line}      <p class="leap-person-count">{count}</p>
    </div>
  </div>
  <noscript><style>.leap-person .leap-masthead-tools {{ visibility: hidden; }}</style></noscript>
  <div class="leap-masthead-bar">
    <div class="leap-masthead-bar-inner">
      <div class="leap-masthead-tools">
        <div class="leap-topics" data-leap-topics></div>
        <label>Sort <select id="leap-sort" aria-label="Sort articles">
          <option value="latest">Latest first</option>
          <option value="oldest">Oldest first</option>
        </select></label>
      </div>
    </div>
    <div class="leap-masthead-state" data-leap-state="article|articles" hidden></div>
  </div>
</div>
```

::: {{#author-articles}}
Loading articles…
:::
'''


def photograph(page):
    return next((PHOTOS / f"{page}{x}" for x in (".jpg", ".jpeg", ".png") if (PHOTOS / f"{page}{x}").exists()), None)


def crop(page):
    """authors/img/<page>.png from the photograph."""
    im = ImageOps.exif_transpose(Image.open(photograph(page))).convert("RGB")
    (AUTHORS / "img").mkdir(exist_ok=True)
    ImageOps.fit(im, (600, 600), Image.LANCZOS, centering=(0.5, 0.4)).save(AUTHORS / "img" / f"{page}.png")


def author_pages():
    """{page: (author, the names they are bylined by)} for everyone with an article."""
    reg = A.registry()
    pages = {}
    for article in A.articles():
        for x in article.authors:
            if x.name not in reg:
                sys.exit(f"{article.folder}: '{x.name}' is not in authors/_authors.yml")
            pages.setdefault(x.key, set()).add(x.name)
    data = A.yaml.safe_load((AUTHORS / "_authors.yml").read_text(encoding="utf-8"))["authors"]
    out = {}
    for page, names in sorted(pages.items()):
        # the page takes the latest form of the name; older bylines still list here
        e = data.get(page)
        name = (e.get("literal") or f"{e['given']} {e['family']}") if e else sorted(names)[0]
        out[page] = (reg[name], sorted(names | {name}))
    return out


def page_text(page, author, names):
    esc = html.escape
    match = names[0] if len(names) == 1 else "{" + ",".join(names) + "}"
    n = len(A.by(author))
    line = author.bio or author.role
    photo = (f'    <img class="leap-person-photo" src="/authors/img/{page}.png" alt="Photograph of {esc(author.name)}" '
             'width="600" height="600">\n') if photograph(page) else ""
    return PAGE.format(
        name=author.name.replace('"', '\\"'), name_html=esc(author.name), match=match.replace('"', '\\"'),
        photo=photo, line=f'      <p class="leap-person-line">{esc(line)}</p>\n' if line else "",
        count="1 article" if n == 1 else f"{n} articles")


def index_text():
    """The Authors page with its cards: five or more articles, in alphabetical order."""
    cards = "".join(A.author_card(a, mine, show=2, say=True) + "\n"
                    for a, mine in sorted(A.regulars(), key=lambda p: A.topic_slug(p[0].name)))
    text = (AUTHORS / "index.qmd").read_text(encoding="utf-8")
    m = CARDS.search(text)
    if not m:
        sys.exit("authors/index.qmd: the <!-- cards --> ... <!-- /cards --> markers are missing")
    return text[:m.start(2)] + cards + text[m.end(2):]


def stale(path, text):
    return not path.exists() or path.read_text(encoding="utf-8") != text


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] and not check:
        sys.exit("usage: make-authors.py [--check]")
    pages = author_pages()
    old = []
    for page, (author, names) in pages.items():
        path, text = AUTHORS / f"{page}.qmd", page_text(page, author, names)
        if stale(path, text):
            old.append(path)
            if not check:
                path.write_text(text, encoding="utf-8")
        if photograph(page):
            if not check:
                crop(page)
            elif not (AUTHORS / "img" / f"{page}.png").exists():
                old.append(AUTHORS / "img" / f"{page}.png")
    # a page just written now has an address
    A.registry.cache_clear()
    A.articles.cache_clear()
    A.regulars.cache_clear()
    index, text = AUTHORS / "index.qmd", index_text()
    if stale(index, text):
        old.append(index)
        if not check:
            index.write_text(text, encoding="utf-8")
    # a page whose author no longer has an article on the site
    for f in sorted(AUTHORS.glob("*.qmd")):
        if f.stem != "index" and f.stem not in pages:
            print("no articles on the site (left alone):", f.relative_to(A.ROOT))
    if check:
        for f in old:
            print("out of date:", f.relative_to(A.ROOT))
        print(f"{len(old)} out of date" if old else "author pages are up to date")
        sys.exit(1 if old else 0)
    photos = sum(1 for p in pages if photograph(p))
    print(f"{len(pages)} author pages; {len(A.regulars())} listed; {photos} with a photograph; {len(old)} files changed")


if __name__ == "__main__":
    main()
