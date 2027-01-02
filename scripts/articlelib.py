"""Shared by the scripts that put articles beside one another
(build-home.py, make-authors.py,
relate-articles.py): every article with its authors, topics and
addresses, which other articles go with it, and the markup of a card.

Everything comes from the articles' headers and from authors/_authors.yml, when
the site is built. Nothing is worked out in the reader's browser, and nothing
about the reader is used.

    .venv/bin/python scripts/articlelib.py            # what follows each article, as text
    .venv/bin/python scripts/articlelib.py some-slug  # one article
"""
import collections
import datetime
import functools
import html
import pathlib
import re
import sys
import unicodedata

try:
    import yaml
except ImportError:
    sys.exit("This script needs PyYAML. Run it with the project's Python: .venv/bin/python " + " ".join(sys.argv))

ROOT = pathlib.Path(__file__).resolve().parent.parent
esc = functools.partial(html.escape, quote=True)


def typeset(text):
    """Text for a page, with the quotation marks Quarto would print: curly."""
    text = re.sub(r"(^|[\s(\[\u2018\u201c])\"", "\\1\u201c", text).replace('"', "\u201d")
    text = re.sub(r"(^|[\s(\[\u201c])'", "\\1\u2018", text).replace("'", "\u2019")
    return esc(text)

# the page that shows what the platform can do: published, but never offered as reading
DEMO = "posts/2026/12/platform-capabilities-demonstration"

# url: "" without an author page; say: one line about them, or ""; bio: a sentence, or ""; photo, email: an address, or ""
Author = collections.namedtuple("Author", "name role url key say bio photo email", defaults=("", "", "", "", ""))
Topic = collections.namedtuple("Topic", "name url")
# image: the square picture; wide: the 16:9 one, for the home page's lead
Article = collections.namedtuple("Article", "folder url title date summary authors topics image wide")


def topic_slug(name):
    """As leapSlug() in js/listing-controls.js: a topic's name in an address."""
    name = "".join(c for c in unicodedata.normalize("NFD", name.lower()) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", name).strip("-")


def topic_url(name):
    return "/articles/index.html?topic=" + topic_slug(name)


def one_line(name, bio, role):
    """A line about an author for a card: their role, else their bio without its "NAME is a", else nothing."""
    m = re.match(re.escape(name) + r"\s+is\s+(?:an?\s+)?(.+?)\.?$", bio)
    line = role or (m.group(1) if m else "")
    return line[:1].upper() + line[1:]


@functools.lru_cache(None)
def registry():
    """Every known author, by the name printed in a byline. Two bylines of one
    person share a page, and so a key: they are one author here."""
    data = yaml.safe_load((ROOT / "authors/_authors.yml").read_text(encoding="utf-8"))["authors"]
    out = {}
    for key, e in data.items():
        name = e.get("literal") or f"{e['given']} {e['family']}"
        page = e.get("page") or key
        url = f"/authors/{page}.html" if (ROOT / f"authors/{page}.qmd").exists() else ""
        both = [x for x in (data.get(page), e) if x]
        role = next((x["role"] for x in both if x.get("role")), "")
        bio = next((x["bio"] for x in both if x.get("bio")), "")
        photo = next((f"/authors/img/{page}.png" for x in (".jpg", ".jpeg", ".png")
                      if (ROOT / f"authors/photos/{page}{x}").exists()), "")
        out[name] = Author(name, role, url, page, one_line(name, bio, role), bio, photo)
    return out


def byline(meta):
    out = []
    for a in meta.get("author") or []:
        n = a.get("name") if isinstance(a, dict) else a
        if isinstance(n, dict):
            n = n.get("literal") or f"{n.get('given', '')} {n.get('family', '')}".strip()
        out.append(registry().get(n) or Author(n, "", ""))
    return out


@functools.lru_cache(None)
def articles():
    """Every published article, newest first (as the site's own lists sort them)."""
    out = []
    for qmd in ROOT.glob("posts/*/*/*/index.qmd"):
        meta = yaml.safe_load(qmd.read_text(encoding="utf-8").split("---\n", 2)[1]) or {}
        if meta.get("draft"):
            continue
        folder = qmd.parent.relative_to(ROOT).as_posix()
        day = meta["date"]
        day = day if isinstance(day, datetime.date) else datetime.date.fromisoformat(str(day)[:10])
        out.append(Article(folder, f"/{folder}/index.html", " ".join(str(meta["title"]).split()), day,
                           " ".join(str(meta.get("description") or "").split()), tuple(byline(meta)),
                           tuple(Topic(str(t), topic_url(str(t))) for t in meta.get("categories") or []),
                           f"/{folder}/{meta.get('image-square') or meta.get('image')}",
                           f"/{folder}/{meta.get('image') or meta.get('image-square')}"))
    return sorted(out, key=lambda a: (a.date, a.folder), reverse=True)


@functools.lru_cache(None)
def count():
    """How many articles carry each topic."""
    return collections.Counter(t.name for a in articles() for t in a.topics)


def by(author, but=()):
    return [a for a in articles() if a not in but and any((x.key or x.name) == (author.key or author.name) for x in a.authors)]


REGULAR = 5                     # an author with this many articles is listed (the owner's rule)


@functools.lru_cache(None)
def regulars():
    """[(author, their articles, newest first)] for everyone with REGULAR or more;
    whoever wrote last comes first. The name is the one on their author page."""
    data = yaml.safe_load((ROOT / "authors/_authors.yml").read_text(encoding="utf-8"))["authors"]
    people = {}
    for a in articles():
        for x in a.authors:
            people.setdefault(x.key or x.name, x)
    out = []
    for key, x in people.items():
        e = data.get(key)
        name = (e.get("literal") or f"{e['given']} {e['family']}") if e else x.name
        x = registry().get(name) or x
        mine = by(x)
        if len(mine) >= REGULAR and x.url:
            out.append((x, mine))
    return sorted(out, key=lambda p: (p[1][0].date, len(p[1])), reverse=True)


def on(topic, but=()):
    return [a for a in articles() if a not in but and any(t.name == topic.name for t in a.topics)]


Related = collections.namedtuple("Related", "author by_author topic on_topic recommended")


def related(art, each=3):
    """What follows an article. No article appears twice, and never its own.

    by_author    others by the first author in the byline who has any
    on_topic     others on its rarest topic with three others to show; if no
                 topic has three, the one with the most
    recommended  [(article, why)]: ranked by the topics they share, a rare topic
                 counting for more, newest first when equal; gaps filled with
                 the newest articles
    """
    used = [art] + [a for a in articles() if a.folder == DEMO]
    author, mine = None, []
    for x in art.authors:
        mine = by(x, used)
        if mine:
            author = x
            break
    mine = mine[:each]
    used += mine

    topic, same = None, []
    left = [(t, on(t, used)) for t in art.topics]
    full = [p for p in left if len(p[1]) >= each]
    if full:
        topic, same = min(full, key=lambda p: (count()[p[0].name], art.topics.index(p[0])))
    elif any(p[1] for p in left):
        topic, same = max(left, key=lambda p: (len(p[1]), -art.topics.index(p[0])))
    same = same[:each]
    used += same

    names = [t.name for t in art.topics]
    scored = []
    for a in articles():
        shared = [t.name for t in a.topics if t.name in names]
        if a not in used and shared:
            shared.sort(key=lambda n: (count()[n], n))
            scored.append((sum(1 / count()[n] for n in shared), a.date, a, shared))
    scored.sort(key=lambda s: (s[0], s[1]), reverse=True)
    picks = [(a, "Also on " + " and ".join(shared[:2])) for _, _, a, shared in scored[:each]]
    used += [a for a, _ in picks]
    picks += [(a, "New") for a in articles() if a not in used][:each - len(picks)]
    return Related(author, mine, topic, same, picks)


# ---- markup -----------------------------------------------------------------
def day(date):
    return date.strftime("%B %d, %Y")          # as date-format in _quarto.yml


def names(authors, link=True):
    """The names as a byline: "A, B and C", each linked where there is a page."""
    each = [f'<a href="{esc(a.url)}">{esc(a.name)}</a>' if link and a.url else esc(a.name) for a in authors]
    return each[0] if len(each) == 1 else ", ".join(each[:-1]) + " and " + each[-1] if each else ""


def tags(topics, most=3):
    if not topics:
        return ""
    return '<p class="leap-tags">' + "".join(
        f'<a class="leap-tag" href="{esc(t.url)}">{esc(t.name)}</a>' for t in topics[:most]) + "</p>"


def card(a, why=""):
    """A full card, used after an article (scripts/relate-articles.py)."""
    return ('<article class="leap-card">'
            + (f'<p class="leap-card-why">{esc(why)}</p>' if why else "")
            + f'<a class="leap-card-link" href="{esc(a.url)}"><div class="leap-card-image">'
              f'<img src="{esc(a.image)}" alt=""></div><h3 class="leap-card-title">{typeset(a.title)}</h3></a>'
            + (f'<p class="leap-card-authors">{names(a.authors)}</p>' if a.authors else "")
            + (f'<p class="leap-card-summary">{typeset(a.summary)}</p>' if a.summary else "")
            + tags(a.topics)
            + f'<p class="leap-card-date">{day(a.date)}</p></article>')


def author_card(author, mine, show=3, why="", title_level=3):
    """An author's card: the name, one line about them, their latest titles and
    a link to them all. The same on the home page and the Authors page; on an
    author's page it says why that person is there, over one title."""
    rows = "".join(f'<li><a href="{esc(a.url)}"><span data-fit>{typeset(a.title)}</span></a></li>' for a in mine[:show])
    pic = f'<img class="leap-writer-photo" src="{esc(author.photo)}" alt="">' if author.photo else ""
    line = f'<p class="leap-writer-say">{typeset(author.say)}</p>' if author.say else ""
    over = f'<p class="leap-writer-why">{esc(why)}</p>' if why else ""
    total = len(by(author))
    every = f"All {total} articles" if total > 1 else "Author page"
    label = f"All {total} articles by {author.name}" if total > 1 else f"Author page of {author.name}"
    long = " is-long" if len(author.name) > 20 else ""      # the home page sets a long name smaller
    return (f'<article class="leap-writer{long}" data-name="{esc(author.name)}" data-say="{esc(author.say)}">{over}'
            f'<div class="leap-writer-head">{pic}<div><h{title_level}><a href="{esc(author.url)}">{esc(author.name)}</a></h{title_level}>{line}</div></div>'
            f'<ul>{rows}</ul><p class="leap-writer-all"><a href="{esc(author.url)}" aria-label="{esc(label)}">{every}</a></p></article>')


def main():
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    for a in articles():
        if want not in a.folder:
            continue
        r = related(a)
        print(f"\n{a.title}\n  {', '.join(x.name for x in a.authors)} | {', '.join(t.name for t in a.topics) or 'no topics'}")
        print(f"  more by {r.author.name if r.author else '(nobody)'}: " + "; ".join(x.title[:50] for x in r.by_author))
        print(f"  more on {r.topic.name if r.topic else '(nothing)'}: " + "; ".join(x.title[:50] for x in r.on_topic))
        for x, why in r.recommended:
            print(f"  recommended: {x.title[:60]}  [{why}]")


if __name__ == "__main__":
    main()
