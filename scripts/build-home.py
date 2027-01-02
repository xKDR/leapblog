#!/usr/bin/env python3
"""Post-render: the home page.

index.qmd holds the welcome, the feed's listing and two empty places. This
fills them from the articles' and announcements' headers:

1. Four lead slides: the newest article, then the 4th, 5th and 6th newest.
2. Two picture tiles: the 2nd and 3rd.
3. "Latest Articles": the next six.
4. The newest announcement.
5. "More to Read": the next five, and home-pile.json, the pile "Shuffle"
   deals from (every article not already above).
6. "Authors": a card for everyone who writes often.

js/home.js moves the lead and deals the shuffle; js/cards.js turns the authors
and fits long titles. Without them the newest article shows, and the rest is
all there to read and swipe. Safe to run twice.
"""
import html
import importlib.util
import json
import os
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import articlelib as A
import yaml

OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
OUT = (OUT if OUT.is_absolute() else A.ROOT / OUT).resolve()
HOME = OUT / "index.html"
PILE = OUT / "home-pile.json"
esc = A.esc

TOP = re.compile(r"(<!-- leap:home -->).*?(<!-- /leap:home -->)", re.S)
FOOT = re.compile(r"(<!-- leap:more -->).*?(<!-- /leap:more -->)", re.S)


def svg(path, width="1.3", size=18):
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 18 18" fill="none" stroke="currentColor" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg>')


SHUFFLE = ("M2 5h2.6c1.5 0 2.5.7 3.3 1.9l2.2 4.2c.8 1.2 1.8 1.9 3.3 1.9H16M2 13h2.6c1.3 0 2.2-.5 2.9-1.4"
           "M10.5 6.4c.7-.9 1.6-1.4 2.9-1.4H16M13.8 2.8L16 5l-2.2 2.2M13.8 10.8L16 13l-2.2 2.2")
ARROW = "M3 9h12M10 4l5 5-5 5"


def served(path):
    """A file of the repository, copied into the site if Quarto did not bring it."""
    source, built = A.ROOT / path.lstrip("/"), OUT / path.lstrip("/")
    if source.is_file() and (not built.is_file() or built.stat().st_size != source.stat().st_size):
        built.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, built)
    return path


def picture(path, cls, wide=False, extra=""):
    """An <img>; scripts/optimize-site.py gives it its sizes, and a square one its box."""
    mark = f' class="{cls}"' if cls else ""
    img = f'<img{mark} src="{esc(served(path))}" alt=""{extra}>'
    return f'<span class="leap-pic leap-linen">{img}</span>' if wide else img


def date(a):
    return f'<p class="leap-date">{A.day(a.date)}</p>'


def who(a):
    return f'<p class="leap-who">{A.names(a.authors)}</p>' if a.authors else ""


def say(a):
    return f'<p class="leap-say">{A.typeset(a.summary)}</p>' if a.summary else ""


def topics(a, cls="leap-strip", most=None):
    # an article with no topics keeps the empty line: Shuffle may deal one with some
    return f'<p class="{cls}">' + "".join(
        f'<a href="{esc(t.url)}">{esc(t.name)}</a>' for t in a.topics[:most]) + "</p>"


def title(a, level, fit=True):
    mark = " data-fit" if fit else ""
    return f'<h{level}{mark}><a class="leap-cover" href="{esc(a.url)}">{A.typeset(a.title)}</a></h{level}>'


def lead(articles):
    slides = ""
    for i, a in enumerate(articles):
        pic = picture(a.wide, "leap-wide leap-first" if not i else "leap-wide", wide=True)
        slides += (f'<article class="leap-slide" aria-label="{i + 1} of {len(articles)}">{pic}'
                   f'<div class="leap-slide-text">{date(a)}{title(a, 2, fit=False)}{who(a)}{say(a)}{topics(a, "leap-slide-tags")}</div></article>')
    return ('<section class="leap-lead" aria-label="Newest articles">'
            f'<div class="leap-slides" role="group" aria-label="Newest articles, slides sideways" tabindex="0">{slides}</div>'
            '<div class="leap-lead-tools"><button type="button" class="leap-pause" aria-label="Pause" hidden>'
            f'{svg("M6.5 4v10M11.5 4v10")}</button></div></section>')


def side_tile(a):
    long = " is-long" if len(", ".join(x.name for x in a.authors)) > 40 else ""
    return (f'<article class="leap-tile leap-tile-side{long}">'
            f'<a class="leap-tile-pic" href="{esc(a.url)}" tabindex="-1" aria-hidden="true">{picture(a.image, "")}</a>'
            f'<div class="leap-tile-words">{date(a)}{title(a, 3)}{who(a)}</div>'
            f'<div class="leap-tile-tags">{topics(a)}</div>{say(a)}</article>')


def tile(a):
    """A card of words, its topics along the foot."""
    return (f'<article class="leap-tile"><div class="leap-tile-body">{date(a)}{title(a, 3)}{who(a)}{say(a)}</div>'
            f'<div class="leap-tile-foot"{"" if a.topics else " hidden"}>{topics(a, "leap-strip is-foot")}</div></article>')


def big_tile(a):
    return (f'<article class="leap-tile leap-tile-big">'
            f'<a class="leap-tile-pic" href="{esc(a.url)}" tabindex="-1" aria-hidden="true">{picture(a.image, "")}</a>'
            f'<div class="leap-tile-body">{date(a)}{title(a, 3)}{who(a)}<div class="leap-tile-tags">{topics(a)}</div>{say(a)}</div></article>')


def head(name, ident, tools=""):
    return f'<div class="leap-head"><h2 id="{ident}">{name}</h2>{tools}</div>'


def button(url, words):
    return f'<p class="leap-home-more"><a class="leap-button" href="{url}">{words}{svg(ARROW, "1.2")}</a></p>'


def turners(what):
    return ('<div class="leap-turn-nav" hidden><span class="leap-turn-where" aria-live="polite"></span>'
            f'<button type="button" class="leap-turn" data-way="-1" aria-label="Previous {what}">{svg("M15 9H3M8 4L3 9l5 5")}</button>'
            f'<button type="button" class="leap-turn" data-way="1" aria-label="Next {what}">{svg(ARROW)}</button></div>')


def latest(articles):
    return ('<section class="leap-home-part leap-latest" aria-labelledby="leap-latest-head">'
            + head("Latest Articles", "leap-latest-head", turners("article"))
            + f'<div class="leap-latest-row" data-turn="ends">{"".join(map(tile, articles))}</div>'
            + '<div class="leap-latest-more">' + button("/articles/index.html", "See all articles") + "</div></section>")


def announcement():
    found = []
    for qmd in A.ROOT.glob("announcements/*/*/*/index.qmd"):
        meta = yaml.safe_load(qmd.read_text(encoding="utf-8").split("---\n", 2)[1]) or {}
        if not meta.get("draft"):
            found.append((str(meta.get("date")), qmd.parent, meta))
    if not found:
        return ""
    _, folder, meta = max(found, key=lambda x: (x[0], str(x[1])))
    base = "/" + folder.relative_to(A.ROOT).as_posix()
    url = base + "/index.html"
    pic = ""
    if meta.get("image"):
        pic = (f'<a class="leap-news-pic" href="{esc(url)}" tabindex="-1" aria-hidden="true">'
               f'{picture(base + "/" + meta["image"], "leap-wide", wide=True)}</a>')
    facts = "".join(f"<div><dt>{name}</dt><dd>{esc(str(meta[key]))}</dd></div>"
                    for name, key in (("Date", "event-date"), ("Venue", "venue"), ("Mode", "mode")) if meta.get(key))
    text = " ".join(str(meta.get("description") or "").split())
    return ('<section class="leap-home-part leap-news-part" aria-labelledby="leap-news-head">'
            + head("Announcements", "leap-news-head")
            + f'<article class="leap-tile leap-news">{pic}<div class="leap-news-text">'
              f'<h3><a class="leap-cover" href="{esc(url)}">{A.typeset(str(meta["title"]))}</a></h3>'
            + (f"<p>{A.typeset(text)}</p>" if text else "")
            + (f"<dl>{facts}</dl>" if facts else "") + "</div></article></section>")


def more(articles):
    if not articles:
        return ""
    shuffle = f'<button type="button" class="leap-shuffle" hidden>{svg(SHUFFLE)}Shuffle</button>'
    return ('<section class="leap-home-part leap-more" aria-labelledby="leap-more-head">'
            + head("More to Read", "leap-more-head", shuffle)
            + '<p class="visually-hidden" role="status" data-mix-say></p>'
            + f'<div class="leap-mix" data-pile="/{PILE.name}">{big_tile(articles[0])}{"".join(map(tile, articles[1:]))}</div>'
            + button("/articles/index.html", "See all articles") + "</section>")


def authors():
    """The Authors section. Everyone is in the row; js/cards.js turns it."""
    people = A.regulars()
    if not people:
        return button("/authors/index.html", "See all authors")
    cards = "".join(A.author_card(author, mine) for author, mine in people)
    return ('<section class="leap-home-part leap-home-authors" aria-labelledby="leap-home-authors-head">'
            + head("Authors", "leap-home-authors-head", turners("authors"))
            + f'<div class="leap-writers is-row" data-turn="wrap">{cards}</div>'
            + button("/authors/index.html", "See all authors") + "</section>")


def optimiser():
    spec = importlib.util.spec_from_file_location("optimize_site", HERE / "optimize-site.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pile(articles):
    """What "Shuffle" deals from, with a screen-sized picture for the large card."""
    tools = optimiser()
    out = []
    for a in articles:
        src = served(a.image)
        if tools.Image is not None and (OUT / src.lstrip("/")).is_file():
            small = tools.encode(OUT / src.lstrip("/"), 800, False)
            if small:
                src = "/" + small.relative_to(OUT).as_posix()
        out.append({"date": A.day(a.date), "title": html.unescape(A.typeset(a.title)), "url": a.url,
                    "by": [[x.name, x.url] for x in a.authors], "topics": [[t.name, t.url] for t in a.topics],
                    "say": html.unescape(A.typeset(a.summary)), "image": src})
    PILE.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def main():
    if not HOME.is_file():
        print("build-home: no home page built, nothing to do")
        return
    page = HOME.read_text(encoding="utf-8")
    if not TOP.search(page) or not FOOT.search(page):
        sys.exit("build-home: the home page has no place for its sections; check index.qmd")
    # the demonstration page is never offered as reading (articlelib.DEMO)
    articles = [a for a in A.articles() if a.folder != A.DEMO]
    top = (lead(articles[:1] + articles[3:6])
           + f'<div class="leap-home-part leap-pair">{"".join(map(side_tile, articles[1:3]))}</div>'
           + latest(articles[6:12]))
    foot = announcement() + more(articles[12:17]) + authors()
    page = TOP.sub(lambda m: m.group(1) + top + m.group(2), page)
    page = FOOT.sub(lambda m: m.group(1) + foot + m.group(2), page)
    HOME.write_text(page, encoding="utf-8")
    pile(articles[12:])
    print(f"build-home: {min(len(articles), 17)} articles on the home page, {max(len(articles) - 12, 0)} in the pile")


if __name__ == "__main__":
    main()
