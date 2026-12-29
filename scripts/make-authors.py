#!/usr/bin/env python3
"""Write the author pages, their pictures and the Authors grid from the
registry (authors/_authors.yml) and the articles on the site.

    .venv/bin/python scripts/make-authors.py

An author gets a page when at least one article on the site carries their
name, so pages appear by themselves as articles are migrated or published.
Run it after adding articles, after editing the registry, and after putting
a photograph in authors/photos/.

  authors/<page>.qmd       written from the template below: do not edit by
                           hand; change the registry (role, bio) and rerun
  authors/img/<page>.png   600 x 600. From authors/photos/<page>.jpg (or
                           .jpeg, .png) when there is one: cropped square
                           around the middle. Otherwise a tile with the
                           person's initials.
  authors/index.qmd        only the grid of cards is rewritten

A photograph is named exactly like the page: authors/photos/ajay-shah.jpg.
Any size from 600 px on the short side; the face near the middle.
"""
import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bloggerlib as B
import yaml
from PIL import Image, ImageDraw, ImageFont, ImageOps

AUTHORS = B.ROOT / "authors"
PHOTOS = AUTHORS / "photos"
PANEL, INK = "#F2F1EC", "#161615"
FONT = B.ROOT / "assets" / "fonts" / "PublicSans-Variable.ttf"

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
<div class="leap-page-banner leap-masthead leap-masthead-author">
  <div class="leap-masthead-band">
    <div class="leap-masthead-inner">
      <div class="leap-masthead-text">
        <div class="leap-masthead-kicker">Author</div>
        <span class="leap-masthead-title" role="heading" aria-level="1">{name_html}</span>
{role}{bio}      </div>
      <img class="leap-masthead-photo{initials}" src="/authors/img/{page}.png" alt="{name_html}" />
    </div>
  </div>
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


def display(e):
    return e.get("literal") or f"{e['given']} {e['family']}"


def initials(name):
    words = [w for w in re.sub(r"^The\s+", "", name).split() if w[0].isalpha()]
    return (words[0][0] + (words[-1][0] if len(words) > 1 else "")).upper()


def tile(page, name):
    """authors/img/<page>.png: the photograph if there is one, else initials.
    Returns True when it is a photograph."""
    out = AUTHORS / "img" / f"{page}.png"
    photo = next((PHOTOS / f"{page}{x}" for x in (".jpg", ".jpeg", ".png") if (PHOTOS / f"{page}{x}").exists()), None)
    if photo:
        im = ImageOps.exif_transpose(Image.open(photo)).convert("RGB")
        ImageOps.fit(im, (600, 600), Image.LANCZOS, centering=(0.5, 0.4)).save(out)
        return True
    if out.exists():
        return bool(Image.open(out).getcolors(maxcolors=4096) is None)   # many colours: a photograph put there earlier
    im = Image.new("RGB", (600, 600), PANEL)
    font = ImageFont.truetype(str(FONT), 250)
    try:
        font.set_variation_by_axes([400])
    except Exception:
        pass
    d = ImageDraw.Draw(im)
    text = initials(name)
    box = d.textbbox((0, 0), text, font=font)
    d.text(((600 - (box[2] - box[0])) / 2 - box[0], (600 - (box[3] - box[1])) / 2 - box[1]), text, font=font, fill=INK)
    im.save(out)
    return False


def main():
    reg = yaml.safe_load(B.REGISTRY.read_text())["authors"]
    # who has written what is on the site
    pages = {}                                     # page -> {"names": set, "entry": registry entry of the page}
    for qmd in sorted((B.ROOT / "posts").glob("*/*/*/index.qmd")):
        meta = yaml.safe_load(qmd.read_text(encoding="utf-8").split("---\n", 2)[1])
        for a in meta.get("author") or []:
            n = a["name"] if isinstance(a, dict) else a
            name = n if isinstance(n, str) else (n.get("literal") or f"{n['given']} {n['family']}")
            key = B.slug(name)
            if key not in reg:
                sys.exit(f"{qmd.parent.relative_to(B.ROOT)}: '{name}' is not in authors/_authors.yml")
            page = reg[key].get("page", key)
            pages.setdefault(page, {"names": set(), "keys": []})
            pages[page]["names"].add(name)
            pages[page]["keys"].append(key)
    PHOTOS.mkdir(exist_ok=True)
    cards = []
    for page, info in sorted(pages.items(), key=lambda kv: kv[0]):
        e = reg.get(page) or reg[info["keys"][0]]
        # the page takes the latest form of the name; older bylines still list here
        name = display(e)
        names = sorted(info["names"] | {name})
        match = names[0] if len(names) == 1 else "{" + ",".join(names) + "}"
        role = next((reg[k].get("role") for k in [page] + info["keys"] if k in reg and reg[k].get("role")), "")
        bio = next((reg[k].get("bio") for k in [page] + info["keys"] if k in reg and reg[k].get("bio")), "")
        is_photo = tile(page, name)
        esc = html.escape
        (AUTHORS / f"{page}.qmd").write_text(PAGE.format(
            name=name.replace('"', '\\"'), name_html=esc(name), match=match.replace('"', '\\"'), page=page,
            role=f'        <div class="leap-masthead-role">{esc(role)}</div>\n' if role else "",
            bio=f'        <div class="leap-masthead-dek">{esc(bio)}</div>\n' if bio else "",
            initials="" if is_photo else " leap-initials"), encoding="utf-8")
        cards.append(
            f'  <a class="leap-author-card" href="/authors/{page}.html">\n'
            f'    <img{"" if is_photo else " class=\"leap-initials\""} src="/authors/img/{page}.png" alt="" />\n'
            f'    <h3>{esc(name)}</h3><p>{esc(role)}</p></a>')
    index = AUTHORS / "index.qmd"
    text = index.read_text(encoding="utf-8")
    m = re.search(r'(<div class="leap-author-grid">\n)(.*?)(\n</div>)', text, re.S)
    index.write_text(text[:m.start(2)] + "\n".join(cards) + text[m.end(2):], encoding="utf-8")
    # a page or picture whose author no longer has an article on the site
    for f in sorted(AUTHORS.glob("*.qmd")):
        if f.stem != "index" and f.stem not in pages:
            print("no articles on the site (left alone):", f.relative_to(B.ROOT))
    photos = sum(1 for p in pages if any((PHOTOS / f"{p}{x}").exists() for x in (".jpg", ".jpeg", ".png")))
    print(f"{len(pages)} author pages; {photos} with a photograph; {len(reg)} names in the registry")


if __name__ == "__main__":
    main()
