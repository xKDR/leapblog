#!/usr/bin/env python3
"""Post-render: the home page opens on the newest article.

Quarto builds the page from index.qmd: the newest article at the top, the six
cards after it, the announcement. This adds what a listing template cannot:

1. Names, in the top panel and on the cards, linked to their author pages.
2. The opening of the newest article: its first two or three plain paragraphs,
   taken from the article's built page, the last one fading out, with "Continue
   reading". That is a plain link to the article; with JavaScript a click on it
   unfolds the whole article in place instead (js/unfold-article.js).
3. The "About the author" box beside them.
4. The "Authors" section under Latest Articles: a card for everyone who writes
   often, three shown (js/home-slides.js turns them over).

Safe to run twice. Does nothing if the home page has not been built.

    scripts/open-home.py --article posts/2026/11/some-slug    # for tests only:
        open on that article (use QUARTO_PROJECT_OUTPUT_DIR for a copy of _site)
"""
import copy
import html
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import articlelib as A
from bs4 import BeautifulSoup, Comment

OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
OUT = OUT if OUT.is_absolute() else A.ROOT / OUT
HOME = OUT / "index.html"
esc = A.esc

OPENING = re.compile(r"(<!-- leap:opening -->).*?(<!-- /leap:opening -->)", re.S)
AUTHORS = re.compile(r"(<!-- leap:authors -->).*?(<!-- /leap:authors -->)", re.S)
TOP = re.compile(r'class="leap-newest-title(?: is-long)?"[^>]*>\s*<a href="([^"]+)"')
NOTE_START = re.compile(r"^(sources?|notes?|table notes?|figure notes?)\s*:", re.I)
KEEP = {"a", "em", "i", "strong", "b", "sup", "sub", "code"}
LONG = 1300        # characters: two paragraphs this long are enough, a third is not added


def folder_of(href):
    return re.sub(r"^(\./|/)+|/index\.html.*$", "", html.unescape(href))


def link_names(page):
    """The names in the top panel and on every card, linked."""
    by_folder = {a.folder: a for a in A.articles()}
    done = 0

    def fill(block, cls, href):
        nonlocal done
        art = by_folder.get(folder_of(href))
        if not art or not art.authors:
            return block
        done += 1
        return re.sub(rf'(<p class="{cls}">).*?(</p>)',
                      lambda m: m.group(1) + A.names(art.authors) + m.group(2), block, count=1, flags=re.S)

    page = re.sub(r'<article class="leap-card">.*?</article>',
                  lambda m: fill(m.group(0), "leap-card-authors",
                                 re.search(r'class="leap-card-link" href="([^"]+)"', m.group(0)).group(1)),
                  page, flags=re.S)
    top = TOP.search(page)
    return fill(page, "leap-newest-authors", top.group(1)), done


def plain_paragraphs(main):
    """The article's paragraphs of running text, in order: directly in the body
    or in one of its sections. Anything inside a box of any kind (figure, table,
    note, quotation, list, callout, column, title block, appendix) is passed over."""
    for p in main.find_all("p"):
        parents = list(p.parents)
        if any(x.name != "section" for x in parents[:parents.index(main)]):
            continue
        if p.get("class") or p.find(["img", "br", "svg", "iframe"]) or p.find(class_="math"):
            continue
        text = " ".join(p.get_text().split())
        if not text or NOTE_START.match(text) or (text.endswith(":") and len(text) < 100):
            continue
        # wholly in italics or bold: an editor's note or a heading in disguise
        if any(" ".join(t.get_text().split()) == text for t in p.find_all(["em", "strong", "i", "b"], recursive=False)):
            continue
        yield p


def opening_of(paragraphs):
    shown = paragraphs[:3]
    if len(shown) == 3 and sum(len(p.get_text()) for p in shown[:2]) > LONG:
        shown = shown[:2]
    return shown


def clean(p, art_url):
    """A paragraph as it reads on the home page: words, links and italics."""
    p = copy.copy(p)
    for c in p.find_all(string=lambda s: isinstance(s, Comment)):
        c.extract()
    for a in p.find_all("a"):
        if not a.parent:
            continue
        href = a.get("href", "")
        mark = re.fullmatch(r"\s*\[?\d+\]?\s*", a.get_text())
        if "footnote-ref" in a.get("class", []) or a.get("role") == "doc-noteref" or (href.startswith("#") and mark):
            a.decompose()
        elif a.get("role") == "doc-biblioref" or not href:
            a.unwrap()
        else:
            if href.startswith("#"):
                href = art_url + href
            elif not re.match(r"^([a-z][a-z0-9+.-]*:|/)", href, re.I):
                href = os.path.normpath(os.path.join(os.path.dirname(art_url), href))
            a.attrs = {"href": href}
    for t in p.find_all(True):
        if t.name not in KEEP:
            t.unwrap()
        elif t.name != "a":
            t.attrs = {}
    return p.decode_contents().strip()


def about(art):
    one = len(art.authors) == 1
    head = "About the author" if one else "About the authors"
    out = f'<aside class="leap-about" aria-label="{head}"><h2 class="leap-about-head">{head}</h2><div class="leap-about-body">'
    for x in art.authors:
        name = f'<a href="{esc(x.url)}">{esc(x.name)}</a>' if x.url else esc(x.name)
        out += f'<div class="leap-about-person"><p class="leap-about-name">{name}</p>'
        out += (f'<p class="leap-about-role">{esc(x.role)}</p>' if x.role else "") + "</div>"
    out += "</div>"
    if one:
        out += also_by(art, art.authors[0])
    return out + "</aside>"


ARROW = ('<svg aria-hidden="true" width="16" height="16" viewBox="0 0 18 18" fill="none" stroke="currentColor" '
         'stroke-width="1.2"><path d="%s"/></svg>')
TURN = ARROW.replace('"16"', '"18"').replace('"1.2"', '"1.3"')      # in the arrow buttons
LEFT, RIGHT = "M15 9H3M8 4L3 9l5 5", "M3 9h12M10 4l5 5-5 5"


def also_by(art, author):
    """The foot of the box: three other articles, a row each, and the way to all."""
    out = ""
    demo = tuple(a for a in A.articles() if a.folder == A.DEMO)
    also = A.by(author, (art,) + demo)[:3]
    if also:
        out += f'<p class="leap-about-by">Also by {esc(author.name)}</p><ul class="leap-about-rows">'
        out += "".join(f'<li><a href="{esc(a.url)}"><span><span class="leap-about-title">{A.typeset(a.title)}</span>'
                       f'<span class="leap-about-date">{A.day(a.date)}</span></span>{ARROW % RIGHT}</a></li>' for a in also) + "</ul>"
    if author.url:
        total = len(A.by(author))          # as on the author's card
        words = f"All {total} articles" if total > 1 else "Author page"
        label = f"All {total} articles by {author.name}" if total > 1 else f"Author page of {author.name}"
        out += f'<p class="leap-about-all"><a href="{esc(author.url)}" aria-label="{esc(label)}">{words}</a></p>'
    return out


def authors():
    """The Authors section and its button. Everyone is in the page; all but the
    first three are hidden until js/home-slides.js turns to them."""
    people = A.regulars()
    button = ('<div class="leap-button-row leap-home-authors-row"><a class="btn-leap btn-leap-grey" href="/authors/index.html">'
              'See all authors<span class="leap-arrow" aria-hidden="true"></span></a></div>')
    if not people:
        return button
    cards = ""
    for i, (author, mine) in enumerate(people):
        card = A.author_card(author, mine, show=3)
        cards += card if i < 3 else card.replace("<article ", "<article hidden ", 1)
    nav = ""
    if len(people) > 1:
        turn = "".join(f'<button type="button" class="leap-slide-btn" aria-label="{say} authors">'
                       + (TURN % path) + "</button>"
                       for say, path in (("Previous", LEFT), ("Next", RIGHT)))
        nav = ('<div class="leap-slide-nav" hidden><span class="leap-slide-where" aria-live="polite">'
               f'1 to {min(3, len(people))} of {len(people)}</span>{turn}</div>')
    return ('<section class="leap-home-authors" aria-labelledby="leap-home-authors-head"><div class="leap-home-authors-head">'
            f'<h2 id="leap-home-authors-head">Authors</h2>{nav}</div><div class="leap-writers">{cards}</div></section>' + button)


def opening(art):
    """The block for the home page, from the article's built page."""
    page = OUT / art.url.lstrip("/")
    if not page.is_file():
        sys.exit(f"open-home: the article's page is not built ({page}); render it, then the home page")
    main = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser").find("main")
    shown = opening_of(list(plain_paragraphs(main))) if main else []
    body = ""
    if shown:
        paras = [clean(p, art.url) for p in shown]
        body = ('<section class="leap-opening" aria-label="The newest article">'
                + "".join(f"<p>{p}</p>" for p in paras[:-1]) + f'<p class="leap-opening-fade">{paras[-1]}</p>'
                + f'<a class="leap-continue" href="{esc(art.url)}"><span class="leap-continue-label">Continue reading</span>'
                  f'<span class="visually-hidden">: {esc(art.title)}</span></a></section>')
    return f'<div class="leap-open">{about(art) if art.authors else ""}{body}</div>', len(shown)


def main():
    if not HOME.is_file():
        print("open-home: no home page built, nothing to do")
        return
    page = HOME.read_text(encoding="utf-8")
    top = TOP.search(page)
    if not top or not OPENING.search(page):
        sys.exit("open-home: the home page has no newest article or no place for its opening; check index.qmd")
    # the article the listing put at the top, not our own idea of the newest:
    # two articles may share a date
    want = folder_of(top.group(1))
    if "--article" in sys.argv:                  # tests only
        want = sys.argv[sys.argv.index("--article") + 1].strip("/")
    art = next((a for a in A.articles() if a.folder == want), None)
    if not art:
        sys.exit(f"open-home: the home page opens on {want}, which is no published article; render index.qmd again")
    page, linked = link_names(page)
    block, n = opening(art)
    page = OPENING.sub(lambda m: m.group(1) + block + m.group(2), page)
    if not AUTHORS.search(page):
        sys.exit("open-home: the home page has no place for its authors; check index.qmd")
    section = authors()
    page = AUTHORS.sub(lambda m: m.group(1) + section + m.group(2), page)
    HOME.write_text(page, encoding="utf-8")
    print(f"open-home: opened on {art.folder} ({n} paragraphs), linked names in {linked} places")


if __name__ == "__main__":
    main()
