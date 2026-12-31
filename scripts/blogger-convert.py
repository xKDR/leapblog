#!/usr/bin/env python3
"""Convert Blogger posts into articles of this site, mechanically.

    .venv/bin/python scripts/blogger-convert.py --batch 1
    .venv/bin/python scripts/blogger-convert.py /2026/10/some-post.html [new-folder-name]

The text is never retyped. pandoc turns the post's HTML into Markdown; this
script only does what the conventions in MIGRATION.md call for:

  - the "by A, B and C." line becomes `author:` (names as the registry,
    authors/_authors.yml, splits them: that is what makes the citation right)
  - the date is the Blogger date in IST; the labels become `categories`
  - an opening "Abstract" section becomes the `abstract:`; otherwise nothing
    is invented and `description` is the article's own first sentence
  - the lowest heading in the post becomes a section heading (##)
  - pictures are fetched at full size into the article's folder and named
    NN-name.ext; a Blogger caption stays the picture's caption, word for word
  - the old address is kept as an alias

It refuses to overwrite an article that exists, unless --redo is given: that
rebuilds index.qmd and the numbered pictures and leaves the thumbnails. Never
use --redo on an article somebody has since edited by hand. After converting, run
scripts/blogger-verify.py: nothing counts as migrated until that passes.
"""
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bloggerlib as B
import yaml

IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")
SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "vs", "with"}


def title_case(label):
    """A Blogger label as a topic: 'public finance' -> 'Public Finance'."""
    out = []
    for i, w in enumerate(label.strip().split()):
        if w.isupper() or (any(c.isupper() for c in w[1:])):
            out.append(w)                               # GDP, eKYC: leave alone
        elif i and w.lower() in SMALL:
            out.append(w.lower())
        else:                                           # "(tax)" -> "(Tax)"
            out.append(re.sub(r"[^\W\d_]", lambda m: m.group(0).upper(), w, count=1))
    return " ".join(out)


def registry():
    return yaml.safe_load(B.REGISTRY.read_text())["authors"] if B.REGISTRY.exists() else {}


def author_yaml(name, reg):
    """One `author:` entry. The registry decides how the name is split."""
    key = B.slug(name)
    a = reg.get(key)
    if a is None:
        raise SystemExit(f"'{name}' is not in authors/_authors.yml (key: {key}). "
                         f"Add the person there first: see CITATIONS.md.")
    if "literal" in a:
        return {"name": {"literal": a["literal"]}}
    return {"name": {"given": a["given"], "family": a["family"]}}


# ---- pictures ---------------------------------------------------------------
def full_size(url):
    """Blogger serves a resized copy unless the size part of the address says
    otherwise: /s320/, /w640-h480/ ... -> /s1600/ (the largest it keeps)."""
    return re.sub(r"/(?:s\d+(?:-[a-z0-9-]+)?|w\d+-h\d+(?:-[a-z0-9-]+)?)/(?=[^/]+$)", "/s1600/", url)


def fetch(url, dest):
    r = subprocess.run(["curl", "-sL", "-m", "90", "-A", "Mozilla/5.0", "-o", str(dest), url])
    if r.returncode or not dest.exists() or dest.stat().st_size < 200:
        raise SystemExit(f"could not fetch {url}")
    kind = subprocess.run(["file", "-b", "--mime-type", str(dest)], capture_output=True, text=True).stdout.strip()
    if not kind.startswith("image/"):
        raise SystemExit(f"{url} is not a picture ({kind})")
    return kind


def pictures(html_, folder):
    """Fetch every picture; return the HTML pointing at the local files."""
    # Blogger's captioned picture is a two-row table: make it a figure
    def figure(m):
        img = re.search(r"<img\b[^>]*>", m.group(0), re.I)
        cap = re.search(r'<td[^>]*class="tr-caption"[^>]*>(.*?)</td>', m.group(0), re.I | re.S)
        link = re.search(r'<a\b[^>]*href="([^"]+)"', m.group(0), re.I)
        if not img:
            return m.group(0)
        tag = img.group(0)
        if link and "data-full" not in tag:
            tag = tag[:-1].rstrip("/") + f' data-full="{link.group(1)}">'
        return f"<figure>{tag}<figcaption>{cap.group(1) if cap else ''}</figcaption></figure>"
    html_ = re.sub(r'<table\b[^>]*tr-caption-container.*?</table>', figure, html_, flags=re.I | re.S)

    # a picture wrapped in a link to its own full-size file: keep the picture
    def unwrap(m):
        href, tag = m.group(1), m.group(2)
        if re.search(r"(blogger\.googleusercontent|bp\.blogspot|\.(png|jpe?g|gif|webp)(\?|$))", href, re.I):
            return tag[:-1].rstrip("/") + f' data-full="{href}">'
        return m.group(0)
    html_ = re.sub(r'<a\b[^>]*href="([^"]+)"[^>]*>\s*(<img\b[^>]*>)\s*</a>', unwrap, html_, flags=re.I | re.S)

    n = [0]

    def local(m):
        tag = m.group(0)
        src = re.search(r'\bsrc="([^"]+)"', tag, re.I)
        full = re.search(r'data-full="([^"]+)"', tag)
        alt = re.search(r'\balt="([^"]*)"', tag, re.I)
        url = full_size((full or src).group(1))
        n[0] += 1
        stem = Path(urllib.parse.unquote(urllib.parse.urlparse(url).path)).stem
        stem = re.sub(r"^(image|img|unnamed|screenshot)?[-_ ]*$", "", B.slug(stem)) or "figure"
        tmp = folder / f"{n[0]:02d}-{stem}.download"
        mime = fetch(url, tmp)
        ext = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
               "image/webp": ".webp", "image/svg+xml": ".svg"}[mime]
        name = f"{n[0]:02d}-{stem[:48].strip('-')}{ext}"
        tmp.rename(folder / name)
        return f'<img src="{name}" alt="{alt.group(1) if alt else ""}">'
    return re.sub(r"<img\b[^>]*>", local, html_, flags=re.I), n[0]


# ---- text ---------------------------------------------------------------------
def pandoc(html_, to="markdown-raw_html-native_divs-native_spans-bracketed_spans-fenced_divs"
                      "-header_attributes-link_attributes-smart"):
    # Posts written for MathJax spell a money dollar as \$ so that it is not
    # taken for maths. HTML has no such escape, and pandoc would read
    # "\$86 per tonne of CO$" as a formula. Carry each \$ through as a word
    # and put it back as Markdown's own escaped dollar.
    html_ = html_.replace("\\$", "LEAPMONEYDOLLAR")
    # one paragraph a line: wrapped lines can begin with "2011." and be read
    # back as a numbered list (caught by blogger-verify.py)
    md = B.run_pandoc(html_, ["-f", "html+tex_math_dollars+tex_math_single_backslash",
                              "-t", to, "--wrap=none"])
    return md.replace("LEAPMONEYDOLLAR", "\\$")


def lift_headings(html_):
    """The post's lowest heading level becomes h2."""
    levels = sorted({int(x) for x in re.findall(r"<h([1-6])\b", html_, re.I)})
    if not levels or levels[0] == 2:
        return html_
    d = levels[0] - 2
    return re.sub(r"<(/?)h([1-6])\b", lambda m: f"<{m.group(1)}h{min(6, max(2, int(m.group(2)) - d))}", html_, flags=re.I)


def abstract_of(html_):
    """('abstract in Markdown', rest) when the post opens with an Abstract
    heading; ('', html) otherwise."""
    m = re.match(r"(?is)\s*<h[2-6][^>]*>\s*Abstract\s*</h[2-6]>(.*?)(?=<h[2-6]\b)", html_)
    if not m:
        return "", html_
    return pandoc(m.group(1)).strip(), html_[m.end():]


def first_sentence(md):
    for block in re.split(r"\n\s*\n", md):
        b = " ".join(block.split())
        if not b or b.startswith(("#", "!", "|", ":", "-", ">", "+", "```")) or re.match(r"\d+\.", b):
            continue
        plain = B.strip_tags(pandoc_plain(b))
        m = re.match(r"(.{40,}?[.?!])(?:\s|$)", plain)
        return (m.group(1) if m else plain)[:300].replace("$", "\\$")   # Quarto reads this as Markdown
    return ""


def pandoc_plain(md):
    return B.run_pandoc(md, ["-f", "markdown", "-t", "plain", "--wrap=none"])


def captions(md, folder):
    """A line 'Figure N: ...' next to a picture, or 'Table N: ...' next to a
    table, becomes that figure's or table's own caption, so the site sets it
    as one (and gives a table its card). The words stay: the site prints
    'Figure N: ' itself, from the number in {#fig-N}. Only done when the
    numbers run 1, 2, 3 ... in order, which is how the site will count them.
    A captioned picture is renamed after its caption."""
    blocks = []
    for b in re.split(r"\n\s*\n", md.strip()):
        # a pandoc table with blank lines between its rows opens and closes
        # with a line of dashes: it is one block, or its caption lands inside it
        rule = r"\s*-{3,}[- ]*"
        last = blocks[-1].split("\n") if blocks else [""]
        if blocks and re.fullmatch(rule, last[0]) and len(last) > 1 and not re.fullmatch(rule, last[-1]) \
                and last[0].startswith("  "):
            blocks[-1] += "\n\n" + b
        else:
            blocks.append(b)
    notes = []
    for kind, tag, is_it in (
            ("Figure", "fig", lambda b: re.fullmatch(r"!\[\]\(([^)\s]+)\)", b.strip())),
            # a pandoc table: pipes, a grid, or a header line over a line of dashes
            ("Table", "tbl", lambda b: b.lstrip().startswith(("|", "+-")) or re.search(r"(?m)^\s*-{3,}[- ]*$", b))):
        # "Figure 1: …", "*Figure 1: …*", "**Figure 1.** …": the label's styling is dropped, the words kept
        cap = re.compile(r"(?s)(\*{0,2})%s (\d+)\s*[:.]\*{0,2}\s*(.+?)\*{0,2}" % kind)
        pairs = []                                   # (index of the thing, index of its caption, N, words)
        for i, b in enumerate(blocks):
            m = cap.fullmatch(" ".join(b.split())) if "\n" not in b.strip() or kind == "Figure" else None
            if not m:
                continue
            for j in (i - 1, i + 1):                 # the picture or table is just above, or just below
                if 0 <= j < len(blocks) and is_it(blocks[j]) and all(p[0] != j for p in pairs):
                    pairs.append((j, i, int(m.group(2)), m.group(3).strip()))
                    break
        if not pairs:
            continue
        if [p[2] for p in sorted(pairs)] != list(range(1, len(pairs) + 1)):
            notes.append(f"{kind.lower()} captions left as text: numbers out of order")
            continue
        for thing, capi, n, text in pairs:
            if kind == "Figure":
                old = is_it(blocks[thing]).group(1)
                new = "%s-%s%s" % (old[:2], B.slug(text)[:48].rsplit("-", 1)[0] if len(B.slug(text)) > 48 else B.slug(text), Path(old).suffix)
                (folder / old).rename(folder / new)
                blocks[thing] = "![%s](%s){#fig-%d}" % (text, new, n)
            else:
                blocks[thing] = blocks[thing].rstrip() + "\n\n: %s {#tbl-%d}" % (text, n)
            blocks[capi] = None
        blocks = [b for b in blocks if b is not None]
    return "\n\n".join(blocks) + "\n", notes


REPAIRS = B.ROOT / "migration" / "repairs"


def repaired(html_, old_url):
    """A post whose HTML is broken in a way no rule here mends (a list never
    closed, italics opened outside a list and closed inside it) has a file in
    migration/repairs/: pieces of the post's HTML and what each should have
    been, tags only, so that pandoc sees what a browser shows. Each piece
    must be found exactly once, or the conversion stops. The words are still
    checked against the untouched post by blogger-verify.py."""
    for f in sorted(REPAIRS.glob("*.json")):
        fix = json.loads(f.read_text(encoding="utf-8"))
        if fix["old_url"] != old_url:
            continue
        for old, new in fix["replace"]:
            if html_.count(old) != 1:
                raise SystemExit(f"{f.name}: a piece to repair is in the post {html_.count(old)} times, not once")
            html_ = html_.replace(old, new)
    return html_


def lists(html_):
    """Some posts wrap each list item in a paragraph from the outside:
    <ol><p><li>...</p></li>. A browser throws the stray <p> away and numbers
    the items 1, 2, 3; pandoc makes the first stray <p> an empty item 1 and
    every real item comes out one number too high. The stray tags are dropped,
    as the browser drops them."""
    html_ = re.sub(r"(?i)<p>\s*(?=<li\b)", "", html_)
    html_ = re.sub(r"(?i)(<li\b[^>]*>(?:(?!<p\b|</li>).)*?)</p>(\s*</li>)", r"\1\2", html_, flags=re.S)
    # paragraphs written between two items, outside both: a browser shows them
    # in line with the item above and goes on numbering; pandoc loses the
    # list. They go into the item above.
    html_ = re.sub(r"(?is)</li>(?:\s*</p>)?((?:\s*<p\b[^>]*>(?:(?!<p\b|</p>|<li\b|</?[ou]l\b).)*</p>)+)(?=\s*(?:<li\b|</[ou]l>))",
                   r"\1</li>", html_)
    # the other half of the same wrapping: <li>...</li></p> before the next
    # item or the end of the list
    html_ = re.sub(r"(?i)(</li>)\s*</p>(?=\s*(?:<p>\s*)?(?:<li\b|</[ou]l>))", r"\1", html_)
    # text pasted from an e-mail wraps items in <span>s inside the list
    # (<ol><span><li>...</li></span><li>): a browser still shows a list of
    # items, pandoc loses it. The spans between items are dropped.
    return re.sub(r"(?i)(<[ou]l\b[^>]*>|</li>)((?:\s*</?span\b[^>]*>)+)(?=\s*(?:<li\b|</[ou]l>))", r"\1", html_)


def caption_attrs(md):
    """pandoc writes what a <table> tag carried (style="font-size: 90%") after
    the table's caption, in braces. Neither pandoc nor Quarto reads it back
    there: it would be printed as words that were never in the article. The
    styling is the old blog's, not the article's, and is dropped."""
    # <table class="tg", align="center"> (a stray comma) comes out as
    # {.tg ,="" align="center"}: the same styling, in a third form
    return re.sub(r'(?m)^(\s*: .*?)[ \t]*\{(?:(?:[\w-]+="[^"\n]*"|\.[\w-]+|,="")[ \t]*)+\}[ \t]*$', r"\1", md)


def table_rules(html_):
    """The old blog drew a table's lines with <hr> in the cells, sometimes in
    a row of their own, and put <style> blocks in or before the table. pandoc
    cannot write such a table and prints its cells as loose paragraphs. The
    lines and the styling are dropped (the site draws its own); a row that
    held nothing but a line goes with it. No words are in either."""
    html_ = re.sub(r"(?is)<style\b[^>]*>.*?</style>", "", html_)

    def shape(m):
        t = m.group(0)
        # an empty <tr> opened just before the next one: an empty row, unseen
        t = re.sub(r"(?i)<tr\b[^>]*>\s*(?=<tr\b)", "", t)
        # a second <thead> after the body (a table with a heading half way
        # down): pandoc gives the whole table up
        t = re.sub(r"(?is)(</tbody>.*?)<thead\b[^>]*>(.*?)</thead>", r"\1<tbody>\2</tbody>", t)
        # a <colgroup> listing fewer columns than the table has: pandoc trusts
        # it and gives the table up; a browser does not
        cols = len(re.findall(r"(?i)<col\b", t))
        wide = max((sum(int((re.search(r"""(?i)\bcolspan\s*=\s*["']?(\d+)""", c) or [0, 1])[1])
                        for c in re.findall(r"(?i)<t[hd]\b[^>]*>", r))
                    for r in re.split(r"(?i)<tr\b", t)), default=0)
        if 0 < cols < wide:
            t = re.sub(r"(?is)<colgroup\b.*?</colgroup>", "", t)
        return t

    def clean(m):
        t = m.group(0)
        if not re.search(r"(?i)<hr\b", t):
            return t
        cell = r"<t[hd]\b[^>]*>\s*<hr\b[^>]*>\s*(?:</t[hd]>)?\s*"
        t = re.sub(r"(?i)<tr\b[^>]*>\s*(?:%s)+</tr>" % cell, "", t)
        t = re.sub(r"(?i)%s(?=<tr\b|</thead>|</tbody>|</table>)" % cell, "", t)    # a line with no <tr> of its own
        t = re.sub(r"(?i)<hr\b[^>]*>", "", t)
        return re.sub(r"(?i)<tr\b[^>]*>\s*</tr>", "", t)
    html_ = re.sub(r"(?is)<table\b.*?</table>", clean, html_)
    return re.sub(r"(?is)<table\b.*?</table>", shape, html_)


def tables(html_):
    """Two repairs before pandoc reads a table. A paragraph or a centred line
    written straight inside <table> (browsers show it above the table) is
    moved above it. A
    table with no header cells at all has its first row taken as the header,
    which is what those rows are; the count is noted for the reviewer."""
    html_ = re.sub(r"(?is)<table([^>]*)>\s*(<p\b.*?</p>|<center\b.*?</center>)\s*(?=<thead|<tbody|<tr)", r"\2\n<table\1>", html_)
    n = [0]

    def head(m):
        t = m.group(0)
        if re.search(r"<th\b", t, re.I) or "tr-caption-container" in t:
            return t
        n[0] += 1
        rows = list(re.finditer(r"(?is)<tr\b.*?</tr>", t))
        # a cell of the first row that reaches down (rowspan="2") makes the
        # header that many rows deep; a shorter one shifts the row below
        deep = max([int(x) for x in re.findall(r"""(?i)\browspan\s*=\s*["']?(\d+)""", rows[0].group(0))] + [1])
        start, end = rows[0].start(), rows[min(deep, len(rows)) - 1].end()
        top = re.sub(r"(?i)<(/?)td\b", r"<\1th", t[start:end])
        if deep == 1:
            return t[:start] + top + t[end:]
        # pandoc keeps only one row in a header it has to guess, and breaks the
        # rowspan: say which rows are the header
        rest = t[:start] + t[end:]
        body = re.search(r"(?i)<tbody\b", rest)
        at = body.start() if body and body.start() < start else start
        return rest[:at] + "<thead>" + top + "</thead>" + rest[at:]
    html_ = re.sub(r"(?is)<table\b.*?</table>", head, html_)
    # the <table> tag carries only the old blog's styling, sometimes mistyped
    # (style='...';width: 500px"), which pandoc would print as words
    return re.sub(r"(?i)<table\b(?![^>]*tr-caption-container)[^>]*>", "<table>", html_), n[0]


# words that a closing line about the authors has, and the last paragraph of an
# argument seldom does: who they are, where they work, whom they thank
_ABOUT = re.compile(r"(?i)\b(authors?|thank(s|ful)?|grateful|acknowledge|researchers?|research (associate|fellow|scholar|director|lead)|fellows?"
                    r"|professors?|student|scholar|director|founder|candidate|advocate|consultant|economist|lawyer|counsel|partner|associate"
                    r"|teach(es)?|works? (at|with|for|as|in)|is (at|with)|are (at|with)|historian|university|school of|college|institute|forum|NIPFP|XKDR|IGIDR)\b")


def end_note(md):
    """The post's closing lines about its authors, set off by a blank line or
    a rule on the old blog, become the article's author note: the site sets
    it in italics above the citation. The words are untouched."""
    blocks = re.split(r"\n\s*\n", md.strip())
    cut = max((i for i, b in enumerate(blocks) if b.strip() in ("\\", "------------------------------------------------------------------------") or re.fullmatch(r"-{5,}", b.strip())), default=-1)
    tail = blocks[cut + 1:]
    # no rule or blank line before it: the last paragraph, when it plainly is about the authors
    # (an empty line pasted above it in the same paragraph is not part of it)
    if blocks[-1].startswith("\\\n"):
        blocks[-1] = re.sub(r"\A(?:\\\n)+", "", blocks[-1])
    if cut < 0 and re.match(r"(The authors? (is|are|thanks?|would)\b|[A-Z][\w.\- ]{2,60}? (is|are) (a|an|the|researchers?|with|at)\b)", blocks[-1]) \
            and len(blocks[-1]) <= 900 and _ABOUT.search(blocks[-1]):     # not "This is a field ..."
        return "\n\n".join(blocks[:-1] + ["::: {.leap-author-note}", blocks[-1], ":::"]) + "\n", True
    if cut < 0 or not 1 <= len(tail) <= 2 or sum(len(b) for b in tail) > 900 or any(b.lstrip().startswith(("#", "|", "!", "-", "[^")) for b in tail):
        # set off by line breaks alone, just above the references: a block of
        # empty lines around one sentence about the authors
        for i, b in enumerate(blocks):
            lines = [l.rstrip("\\").strip() for l in b.split("\n")]
            said = [l for l in lines if l]
            if len(said) == 1 and len(lines) > 1 and len(said[0]) <= 900 \
                    and re.match(r"The authors? (is|are|thanks?|would)\b", said[0]) \
                    and (i == len(blocks) - 1 or re.match(r"#+ (Selected )?(References|Bibliography)\s*$", blocks[i + 1])):
                return "\n\n".join(blocks[:i] + ["::: {.leap-author-note}", said[0], ":::"] + blocks[i + 1:]) + "\n", True
        return md, False
    return "\n\n".join(blocks[:cut] + ["::: {.leap-author-note}"] + tail + [":::"]) + "\n", True


def front_matter(meta, cats, url):
    """Written out by hand so every article's header reads the same way."""
    q = lambda t: __import__("json").dumps(t, ensure_ascii=False)
    out = ["title: " + q(meta["title"]), "author:"]
    for a in meta["author"]:
        out.append("  - name:")
        out += ["      %s: %s" % (k, q(v) if re.search(r"[:#\"']|^\W", v) else v) for k, v in a["name"].items()]
    out.append("date: " + meta["date"])
    if meta.get("abstract"):
        out.append("abstract: |")
        out += ["  " + l if l else "" for l in meta["abstract"].strip().split("\n")]
    out.append("description: " + q(meta["description"]))
    out.append("image: thumbnail.png              # 16:9: link-preview cards only")
    out.append("image-square: thumbnail-square.png  # 1:1: the picture the site shows, everywhere")
    out.append("categories: [%s]" % ", ".join(cats))
    out += ["aliases:", "  - " + url]
    return "\n".join(out) + "\n"


def convert(post, row, reg, name=None):
    # Blogger marks a repeated address with _2, _8 ...; folder names here use hyphens only (NAMING.md)
    folder_name = name or Path(post["url"]).stem.replace("_", "-")
    folder = B.ROOT / "posts" / post["when"].strftime("%Y/%m") / folder_name
    if (folder / "index.qmd").exists() and "--redo" not in sys.argv:
        raise SystemExit(f"{folder.relative_to(B.ROOT)} exists: not overwriting")
    if folder.exists() and "--redo" in sys.argv:
        for f in folder.iterdir():
            if f.name == "index.qmd" or re.match(r"\d\d-", f.name):
                f.unlink()
    names, body = B.byline(post["html"])
    body = repaired(body, row["old_url"])
    # what the author commented out was never published; taken out first, so
    # that a <table> inside a comment is not repaired as if it were one
    body = re.sub(r"(?s)<!--.*?-->", "", body)
    if not names:
        names = [n for n in row["authors"].split("; ") if n]
    if not names:
        raise SystemExit(f"{post['url']}: no author found; set `authors` in the tracker first")
    authors = [author_yaml(n, reg) for n in names]            # fails before anything is written
    # an address typed with a space at either end (href="https://… "): browsers
    # ignore the space, pandoc would keep it as %20 and break the link
    body = re.sub(r'(?i)(\bhref\s*=\s*")\s*([^"]*?)\s*(")', r"\1\2\3", body)
    # a line break or tab inside an address: a browser takes it out; pandoc
    # would keep it as %0A and break the link
    body = re.sub(r'(?i)(\b(?:href|src)\s*=\s*")([^"]*)(")',
                  lambda m: m.group(1) + re.sub(r"[\t\r\n]", "", m.group(2)) + m.group(3), body)
    # a bare & in an address (…?id=1&reg=3): a browser leaves "&reg" alone
    # inside an attribute, pandoc reads it as the ® sign. Spell the & out.
    body = re.sub(r'(?i)(\b(?:href|src)\s*=\s*")([^"]*)(")',
                  lambda m: m.group(1) + re.sub(r"&(?!(?:#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);)", "&amp;", m.group(2)) + m.group(3),
                  body)
    # <a ...><i>Title</a></i>: closed in the wrong order. A browser still
    # makes the link; pandoc drops it
    body = re.sub(r"(?is)(<a\b[^>]*>\s*<(i|em|b|strong)\b[^>]*>(?:(?!</?a\b|</?\2\b).)*)</a>\s*</\2>", r"\1</\2></a>", body)
    folder.mkdir(parents=True, exist_ok=True)
    body, n_img = pictures(body, folder)
    body = lift_headings(B.references_heading(body))
    body, promoted = tables(table_rules(body))
    body = lists(body)
    abstract, body = abstract_of(body)
    md, notes = captions(caption_attrs(pandoc(body)), folder)
    md, noted = end_note(md)
    if promoted:
        notes.append(f"first row of {promoted} table(s) taken as the header: check")
    if not noted:
        notes.append("no closing author note found: check the ending")

    # one Blogger label sometimes holds several topics, split by semicolons
    cats = [title_case(t) for l in post["labels"] if not l.lower().startswith("author")
            for t in l.split(";") if t.strip()]
    meta = {"title": post["title"], "author": authors, "date": post["when"].strftime("%Y-%m-%d")}
    if abstract:
        meta["abstract"] = abstract + "\n"
    meta["description"] = first_sentence(abstract or md)
    front = front_matter(meta, cats, post["url"])
    if not cats:
        notes.append("no labels on the old blog: topics to be chosen")
    for n in notes:
        if n not in row["notes"]:
            row["notes"] = (row["notes"] + "; " + n).strip("; ")
    note = ("<!-- Migrated from The Leap Blog (%s). The text is the\n"
            "     published post, converted mechanically; the byline moved into the header. -->\n\n"
            % ("Blogger export of " + B.EXPORT_DATE if post["source"] == "export"
               else "the live blog, after the export of " + B.EXPORT_DATE))
    (folder / "index.qmd").write_text("---\n" + front + "---\n\n" + note + md, encoding="utf-8")
    row.update(new_path=str(folder.relative_to(B.ROOT)), converted="yes",
               images_done="n-a" if not n_img else "no")
    print(f"  {row['new_path']}  ({len(md.split())} words, {n_img} pictures)")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rows = B.read_tracker()
    posts = {p["url"]: p for p in B.load_posts()}
    reg = registry()
    if "--batch" in sys.argv:
        b = sys.argv[sys.argv.index("--batch") + 1]
        todo = [(r["old_url"], None) for r in rows.values()
                if r["batch"] == b and (r["converted"] != "yes" or "--redo" in sys.argv)]
    else:
        todo = [(args[0], args[1] if len(args) > 1 else None)]
    try:
        for url, name in todo:
            post = posts[url]
            row = rows[post["id"]]
            convert(post, row, reg, name or (row["new_path"].rsplit("/", 1)[-1] if row["new_path"] else None))
    finally:
        B.write_tracker(sorted(rows.values(), key=lambda r: int(r["n"])))


if __name__ == "__main__":
    main()
