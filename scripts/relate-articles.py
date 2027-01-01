#!/usr/bin/env python3
"""Post-render: what follows an article.

Below every built article page: "Recommended articles", "More by [author]" and
"More on [topic]". Which articles, and the markup of a card, come from
scripts/articlelib.py; the look is section 17c of theme/leap.scss.

The block stands between </main> and the footer. Outside <main> it stays out of
the contents box, the rail (which leaves when <main> ends), highlight-to-share,
the citation script and the abstract labels.

Runs before scripts/optimize-site.py, which then sizes the pictures. Safe to run
twice: a block already there is replaced. A page not built is left alone.

    .venv/bin/python scripts/relate-articles.py
"""
import os
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import articlelib as A

ROOT = A.ROOT
OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
OUT = OUT if OUT.is_absolute() else ROOT / OUT

START, END = "<!-- leap:after -->", "<!-- /leap:after -->"
BLOCK = re.compile(re.escape(START) + ".*?" + re.escape(END) + r"\n?", re.S)
MAIN_END = "</main> <!-- /main -->"
FOOTER = '<footer class="leap-footer"'


def card(a, why):
    """The home page's card under its grey line. Everything below the line is
    wrapped, so the stylesheet can give the lines of a row one height and keep
    the pictures level."""
    picture(a)
    return (A.card(a, why).replace("</p>", '</p><div class="leap-card-body">', 1)
            .replace("</article>", "</div></article>"))


def picture(a):
    """The picture's address, after making sure the file is in the built site
    (a partial render copies only what the rendered pages name)."""
    source, built = ROOT / a.image.lstrip("/"), OUT / a.image.lstrip("/")
    if source.is_file() and not built.is_file():
        built.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, built)
    return a.image


def box(a, authors=False):
    url = A.esc(a.url)
    return ('<article class="leap-after-box">'
            f'<a class="leap-after-pic" href="{url}" tabindex="-1" aria-hidden="true">'
            f'<img src="{A.esc(picture(a))}" alt=""></a>'
            '<div class="leap-after-text">'
            f'<h3 class="leap-after-name"><a href="{url}">{A.typeset(a.title)}</a></h3>'
            + (f'<p class="leap-after-authors">{A.names(a.authors)}</p>' if authors and a.authors else "")
            + f'<p class="leap-after-date">{A.day(a.date)}</p></div></article>')


def head(title, all_url="", all_text="See all", all_label=""):
    link = (f'<a class="leap-after-all" href="{A.esc(all_url)}" aria-label="{A.esc(all_label)}">{all_text}</a>'
            if all_url else "")
    return f'<div class="leap-after-head"><h2 class="leap-after-title">{A.esc(title)}</h2>{link}</div>'


def column(heading, boxes):
    return f'<div class="leap-after-col">{heading}{"".join(boxes)}</div>'


def block(art):
    r = A.related(art)
    out = []
    if r.recommended:
        cards = [card(a, why) for a, why in r.recommended]
        out.append('<div class="leap-after-recommended">' + head("Recommended articles")
                   + f'<div class="leap-card-grid">{"".join(cards)}</div></div>')
    cols = []
    if r.by_author:
        total = len(A.by(r.author))            # as the author's page lists them
        more = r.author.url and total - 1 > len(r.by_author)
        cols.append(column(head(f"More by {r.author.name}", r.author.url if more else "",
                                f"See all {total}", f"See all {total} articles by {r.author.name}"),
                           [box(a) for a in r.by_author]))
    if r.on_topic:
        others = A.on(r.topic, [art] + [a for a in A.articles() if a.folder == A.DEMO])
        cols.append(column(head(f"More on {r.topic.name}", r.topic.url if len(others) > len(r.on_topic) else "",
                                "See all", f"See all articles on {r.topic.name}"),
                           [box(a, authors=True) for a in r.on_topic]))
    if cols:
        out.append(f'<div class="leap-after-more{" is-one" if len(cols) == 1 else ""}">{"".join(cols)}</div>')
    if not out:
        return ""
    return f'{START}\n<section class="leap-after" aria-label="More to read">{"".join(out)}</section>\n{END}\n'


def place(page, new):
    """The page with `new` between its </main> and the footer; None if it has neither."""
    page = BLOCK.sub("", page)
    at = page.rfind(MAIN_END)
    if at >= 0:
        at += len(MAIN_END)
        at += page[at:at + 1] == "\n"
    else:
        at = page.rfind(FOOTER)
    return None if at < 0 else page[:at] + new + page[at:]


def main():
    done = changed = 0
    for art in A.articles():
        path = OUT / art.folder / "index.html"
        if not path.is_file():
            continue
        old = path.read_text(encoding="utf-8")
        new = place(old, block(art))
        if new is None:
            print(f"relate-articles: no place in {art.folder}, left as it is", file=sys.stderr)
            continue
        done += 1
        if new != old:
            path.write_text(new, encoding="utf-8")
            changed += 1
    print(f"relate-articles: {done} article page(s), {changed} rewritten")


if __name__ == "__main__":
    main()
