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
  - an article converted again (--redo) keeps the header fields finished by
    hand (see keep_header)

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
    # a header two rows deep fits only a grid table: pandoc's other tables have
    # one header row and would put the second into the body. Such a table is
    # converted on its own, with only grid tables allowed.
    grids = []

    def aside(m):
        head = re.search(r"(?is)<thead\b.*?</thead>", m.group(0))
        if not head or len(re.findall(r"(?i)<tr\b", head.group(0))) < 2 or re.search(r"(?i)(col|row)span", m.group(0)):
            return m.group(0)
        grids.append(m.group(0))
        return "<p>LEAPGRID%dENDGRID</p>" % (len(grids) - 1)
    if "-simple_tables" not in to:
        html_ = re.sub(r"(?is)<table\b.*?</table>", aside, html_)
    # one paragraph a line: wrapped lines can begin with "2011." and be read
    # back as a numbered list (caught by blogger-verify.py)
    md = B.run_pandoc(html_, ["-f", "html+tex_math_dollars+tex_math_single_backslash",
                              "-t", to, "--wrap=none"])
    for i, t in enumerate(grids):
        grid = pandoc(t, to + "-simple_tables-multiline_tables-pipe_tables").strip("\n")
        md = md.replace("LEAPGRID%dENDGRID" % i, grid)
    md = re.sub(r"LEAPANCHOR([0-9a-f]+)ENDANCHOR", lambda m: "[]{#%s}" % bytes.fromhex(m.group(1)).decode(), md)
    return md.replace("LEAPMONEYDOLLAR", "\\$")


def tidy(html_):
    """Small breakages of the old editor, read as a browser shows them."""
    # line breaks or spaces just inside the end (or start) of bold or italics
    # (<i>words<br><br></i>): Markdown cannot close there and prints asterisks
    gap = r"(?:\s|&nbsp;|<br\b[^>]*>)"
    for _ in range(3):
        html_ = re.sub(r"(?i)(%s*<br\b[^>]*>%s*)(</(?:i|em|b|strong)>)" % (gap, gap), r"\2\1", html_)
        html_ = re.sub(r"(?i)(<(?:i|em|b|strong)>)(%s*<br\b[^>]*>%s*)" % (gap, gap), r"\2\1", html_)
    # a footnote's asterisk set bold on its own (<b>*</b>57 cases): Markdown
    # cannot close bold there and prints more asterisks. The mark stays.
    html_ = re.sub(r"(?i)<(b|strong|i|em)\b[^>]*>(\s*\*+\s*)</\1>", r"\2", html_)
    # a footnote paragraph written inside <sup> or <sub> is small text, not a
    # superscript: as one it becomes a single line that cannot break
    # It is marked, and becomes a paragraph of class leap-small-note.
    def plain(m):
        inside = m.group(3)
        if len(B.strip_tags(re.sub(r"LEAPANCHOR[0-9a-f]+ENDANCHOR", "", inside))) > 30 or (m.group(1).lower() != "small" and re.search(r"(?i)<(p|br)\b", inside)):
            return "LEAPSMALLON" + inside + "LEAPSMALLOFF"
        return m.group(0)
    html_ = re.sub(r"(?is)<(su[bp]|small)\b([^>]*)>((?:(?!<(?:su[bp]|small)\b).)*?)</\1>", plain, html_)
    html_ = re.sub(r'(?is)<div class="table-note"[^>]*>((?:(?!</div>).)*)</div>', r"<p>LEAPSMALLON\1LEAPSMALLOFF</p>", html_)
    # a paragraph inside a heading loses the heading; a heading with nothing
    # in it leaves a blank line in the contents
    html_ = re.sub(r"(?is)(<h([1-6])\b[^>]*>)(.*?)(</h\2>)",
                   lambda m: m.group(1) + re.sub(r"(?i)</?(?:p|div)\b[^>]*>", "", m.group(3)) + m.group(4), html_)
    return re.sub(r"(?is)<h([1-6])\b[^>]*>(?:\s|&nbsp;|<br\b[^>]*>|</?(?:span|b|strong|i|em|u|a)\b[^>]*>)*</h\1>", "", html_)


def anchors(html_):
    """A link to a place in the same post (href="#citation1") needs the place:
    pandoc drops the id of a paragraph. A mark is left where it stood, and
    becomes an empty anchor, []{#citation1}, after conversion."""
    for name in dict.fromkeys(re.findall(r"""(?i)\bhref\s*=\s*["']#([A-Za-z][\w.:-]*)["']""", html_)):
        html_ = re.sub(r"""(?is)(<(?:p|div|li|span|sup|a|h[1-6])\b[^>]*?\b(?:id|name)\s*=\s*["']%s["'][^>]*>)""" % re.escape(name),
                       lambda m: m.group(1) + "LEAPANCHOR" + name.encode().hex() + "ENDANCHOR", html_, count=1)
    return html_


def small_notes(md):
    """What tidy() marked as small print: a whole paragraph (or several) goes
    into a block of class leap-small-note, a run inside a paragraph into a
    span of that class."""
    blocks = re.split(r"\n\s*\n", md.strip("\n"))
    i = 0
    while i < len(blocks):
        if "LEAPSMALLON" in blocks[i]:
            j = next((k for k in range(i, len(blocks)) if "LEAPSMALLOFF" in blocks[k]), i)
            if blocks[i].lstrip().startswith("LEAPSMALLON") and re.search(r"LEAPSMALLOFF[\s\\]*$", blocks[j]):
                pad = blocks[i][:len(blocks[i]) - len(blocks[i].lstrip(" "))]
                blocks[i] = blocks[i].replace("LEAPSMALLON", "", 1)
                blocks[j] = re.sub(r"LEAPSMALLOFF[\s\\]*$", "", blocks[j])
                blocks[i:j + 1] = [pad + "::: {.leap-small-note}"] + blocks[i:j + 1] + [pad + ":::"]
                i = j + 2
            else:
                for k in range(i, j + 1):
                    blocks[k] = blocks[k].replace("LEAPSMALLON", "[").replace("LEAPSMALLOFF", "]{.leap-small-note}")
        i += 1
    return "\n\n".join(blocks) + "\n"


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


_IMAGE = r"(\[?)!\[\]\(([^)\s]+)\)(\]\([^)\s]+\))?"      # a picture, with or without a link round it
_LABEL = {"Figure": r"(?:Figure|Fig\.?)", "Table": "Table"}


def _indent(b):
    """A block inside a list item is indented: (the indent, the block without it)."""
    pad = min(len(l) - len(l.lstrip(" ")) for l in b.split("\n") if l.strip())
    return " " * pad, "\n".join(l[pad:] for l in b.split("\n"))


def _is_table(b):
    """a pandoc table: pipes, a grid, or a header line over a line of dashes"""
    d = _indent(b)[1]
    return d.startswith(("|", "+-", "+:")) or (bool(re.search(r"(?m)^\s*-{3,}[- ]*$", d)) and len(d.split("\n")) > 1)


def _caption_of(b, kind):
    """(N, the words after the label) when the block reads "Table N: ..." or
    "Figure N: ..." ("Fig 1:", "Fig. 1:"), whatever bold or italics it has."""
    text = " ".join(b.split())
    text = re.sub(r"\A: ", "", text)
    m = re.fullmatch(r"(\*{0,3})%s\s*(\d+)\s*[:.](\*{0,3})\s*(.+)" % _LABEL[kind], text)
    if not m:
        return None
    opened, n, closed, rest = m.groups()
    if opened and not closed and rest.endswith(opened):       # "*Table 1: words*": the wrapping goes with the label
        rest = rest[:-len(opened)]
    return int(n), rest.strip()


def captions(md, folder):
    """A line "Table N: ..." or "Figure N: ..." beside a table or a picture,
    and a table's own <caption> that begins so, become that table's or
    figure's numbered caption, so the site sets it in its card. The words stay:
    the site prints "Table N: " itself, from the number in {#tbl-N}. That is
    only done when the numbers run 1, 2, 3 ... in order, which is how the site
    counts; otherwise the line is attached as a plain caption, word for word.
    A numbered picture is renamed after its caption."""
    blocks = []
    for b in re.split(r"\n\s*\n", md.strip("\n")):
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
    for kind, tag in (("Figure", "fig"), ("Table", "tbl")):
        if kind == "Figure":
            is_it = lambda b: re.fullmatch(_IMAGE, b.strip())
        else:
            is_it = _is_table
        real = [k for k, b in enumerate(blocks) if b is not None and b.strip() not in ("", "\\")]
        pairs, used = [], set()                  # (the thing, the caption's block, N, words)
        for r, i in enumerate(real):
            b = blocks[i]
            own = _indent(b)[1].startswith(": ")             # the table's own <caption>
            if own and kind == "Figure":
                continue
            cap = _caption_of(b, kind)
            if not cap or (kind == "Table" and not own and "\n" in b.strip()):
                continue
            look = [r - 1] if own else [r - 1, r + 1]
            for q in look:
                if 0 <= q < len(real) and real[q] not in used and is_it(blocks[real[q]]):
                    pairs.append((real[q], i, cap[0], cap[1]))
                    used.add(real[q])
                    break
        if not pairs:
            continue
        pairs.sort()
        numbered = [p[2] for p in pairs] == list(range(1, len(pairs) + 1))
        if not numbered:
            notes.append(f"{kind.lower()} captions not numbered by the site: the post's numbers do not run 1, 2, 3")
        for thing, capi, n, text in pairs:
            pad = _indent(blocks[thing])[0]
            if len(pad) < 3:                                 # a simple table's own indent, not a list item's
                pad = ""
            whole = re.sub(r"\A: ", "", " ".join(blocks[capi].split()))
            said = text if numbered else whole
            if kind == "Figure":
                m = is_it(blocks[thing])
                old = m.group(2)
                new = old
                if numbered:
                    name = B.slug(text)[:48].rsplit("-", 1)[0] if len(B.slug(text)) > 48 else B.slug(text)
                    new = "%s-%s%s" % (old[:2], name, Path(old).suffix)
                    (folder / old).rename(folder / new)
                blocks[thing] = "%s%s![%s](%s)%s%s" % (pad, m.group(1), said, new, "{#fig-%d}" % n if numbered else "",
                                                       m.group(3) or "")
            else:
                blocks[thing] = blocks[thing].rstrip() + "\n\n%s: %s%s" % (pad, said, " {#tbl-%d}" % n if numbered else "")
            blocks[capi] = None
        blocks = [b for b in blocks if b is not None]
    return "\n\n".join(blocks) + "\n", notes


def frames(md):
    """A picture with no caption is still a figure, in the journal's frame:
    Quarto wraps only a captioned one, so the wrapper is written out."""
    def frame(m):
        pad = m.group(1)
        return "%s::: {.quarto-figure .quarto-figure-center}\n%s%s\n%s:::" % (pad, pad, m.group(2), pad)
    return re.sub(r"(?m)^([ \t]*)(%s)[ \t]*$" % _IMAGE, frame, md)


def empty_lines(md):
    """The old blog's empty lines come out as lines holding only a backslash,
    which open wide gaps. A run of them is one paragraph break."""
    out = []
    for b in re.split(r"\n\s*\n", md.strip("\n")):
        lines = b.split("\n")
        blank = lambda l: l.strip(" \t") == "\\" or re.fullmatch(r"[ \t]*(?:(?:&nbsp;|\u00a0)[ \t]*)+\\?", l)
        while lines and blank(lines[-1]):
            lines.pop()
        while lines and blank(lines[0]):
            lines.pop(0)
        if lines and lines[-1].endswith("\\") and not lines[-1].endswith("\\\\"):
            lines[-1] = lines[-1][:-1].rstrip()
        if lines and "".join(lines).strip():
            out.append("\n".join(lines))
    return "\n\n".join(out) + "\n"


def references_line(md):
    """A line that reads only "References" (or "Reference", "References:")
    just above the closing list is its heading, so the site folds the list."""
    return re.sub(r"(?m)^\*{0,3}(References?:?)\*{0,3}[ \t]*\n(?=\n)", r"## \1\n", md)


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
        # a row with nothing in any cell (a spacer) shows as a doubled line: it
        # is dropped, unless a cell from above reaches into it
        reach, gone = 0, []
        for r in re.finditer(r"(?is)<tr\b[^>]*>(.*?)</tr>", t):
            cells = re.findall(r"(?is)<t[hd]\b[^>]*>", r.group(1))
            spans = [int(x) for c in cells for x in re.findall(r"""(?i)\browspan\s*=\s*["']?(\d+)""", c)]
            if cells and reach == 0 and not spans and not B.strip_tags(r.group(1)) \
                    and not re.search(r"(?i)<(img|a|input|iframe)\b", r.group(1)):
                gone.append(r.span())
            reach = max([reach - 1, 0] + [x - 1 for x in spans])
        for a, b in reversed(gone):
            t = t[:a] + t[b:]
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

    def titled(m):
        # a first row that is one cell across the table, reading "Table N: ...",
        # is the table's caption
        t = m.group(0)
        row = re.search(r"(?is)<tr\b[^>]*>(.*?)</tr>", t)
        if not row or re.search(r"(?i)<caption\b", t):
            return t
        cells = re.findall(r"(?is)<t[hd]\b([^>]*)>(.*?)</t[hd]>", row.group(1))
        if len(cells) != 1 or not re.search(r"(?i)\bcolspan", cells[0][0]) \
                or not re.match(r"Table\s*\d+\s*[:.]", B.strip_tags(cells[0][1])):
            return t
        words = re.sub(r"(?i)</?(?:p|center|div)\b[^>]*>", "", cells[0][1]).strip()
        t = t[:row.start()] + t[row.end():]
        under = re.compile(r"(?is)<tr\b[^>]*>(.*?)</tr>").search(t, row.start())
        if under and not re.search(r"(?i)<th\b", t):
            inside = re.findall(r"(?is)<td\b[^>]*>(.*?)</td>", under.group(1))
            said = [c for c in inside if B.strip_tags(c)]
            if said and all(re.match(r"(?is)\s*(?:<(?:p|center|span)\b[^>]*>\s*)*<(?:b|strong)\b", c) for c in said):
                head_row = "<thead>" + re.sub(r"(?i)<(/?)td\b", r"<\1th", under.group(0)) + "</thead>"
                t = t[:under.start()] + t[under.end():]
                body = re.search(r"(?i)<tbody\b[^>]*>", t)
                at = body.start() if body and body.start() < under.start() else under.start()
                t = t[:at] + head_row + t[at:]
        return re.sub(r"(?i)(<table\b[^>]*>)", lambda o: o.group(1) + "<caption>" + words + "</caption>", t, count=1)

    html_ = re.sub(r"(?is)<table\b.*?</table>", titled, html_)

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
    def heading_rows(m):
        # rows of <th> at the top are the header. pandoc takes them for body
        # rows when there are two, or when they stand inside <tbody>
        t = m.group(0)
        if re.search(r"(?i)<thead\b", t) or "tr-caption-container" in t:
            return t
        rows = list(re.finditer(r"(?is)<tr\b.*?</tr>", t))
        top = 0
        while top < len(rows) and re.search(r"(?i)<th\b", rows[top].group(0)) and not re.search(r"(?i)<td\b", rows[top].group(0)):
            top += 1
        if not top or top == len(rows):
            return t
        start, end = rows[0].start(), rows[top - 1].end()
        # a second header row holding only the last column's second line: a
        # pipe or simple table has one header row, so it joins the cell above
        cells = [list(re.finditer(r"(?is)<th\b[^>]*>(.*?)</th>", r.group(0))) for r in rows[:top]]
        if top == 2 and len(cells[0]) == len(cells[1]) and not re.search(r"(?i)(col|row)span", t[start:end]) \
                and [bool(B.strip_tags(c.group(1))) for c in cells[1]] == [False] * (len(cells[1]) - 1) + [True]:
            first, above = rows[0].group(0), cells[0][-1]
            joined = first[:above.end(1)].rstrip() + "<br>" + cells[1][-1].group(1) + first[above.end(1):]
            t = t[:start] + joined + t[end:]
            end = start + len(joined)
        body = re.search(r"(?i)<tbody\b[^>]*>", t[:start])
        at = body.start() if body else start
        return t[:at] + "<thead>" + t[start:end] + "</thead>" + t[at:start] + t[end:]
    html_ = re.sub(r"(?is)<table\b.*?</table>", heading_rows, html_)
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


# the header keys this script writes; any other key in an article's header was
# put there by hand
OWN_KEYS = ("title", "author", "date", "abstract", "description", "image", "image-square", "categories", "aliases")


def header_blocks(front):
    """A header as [(key, its lines)], in order."""
    out = []
    for line in front.rstrip("\n").split("\n"):
        m = re.match(r"([A-Za-z][\w-]*):", line)
        if m:
            out.append((m.group(1), [line]))
        elif out:
            out[-1][1].append(line)
    return out


def keep_header(front, old_front, has_labels):
    """(the new header, the keys kept from the old one). An article converted
    again keeps what was finished by hand: the journal's abstract, the
    two-line summary (`description`), a thumbnail's credit and any other key
    this script never writes; the title, whatever was changed in it; and the
    topics of a post the old blog gave none."""
    new, old = header_blocks(front), header_blocks(old_front)
    was = dict(old)
    a, b = yaml.safe_load(front), yaml.safe_load(old_front)
    kept = [k for k, _ in old if k not in OWN_KEYS or k == "description"]
    if "title" in was:                       # capitals and punctuation are set by hand
        kept.append("title")
    if not has_labels and b.get("categories"):
        kept.append("categories")
    if "abstract-as-published" in was and "abstract" in was:     # the journal cut the authors' abstract
        kept.append("abstract")
    for i, (k, lines) in enumerate(old):
        if k not in kept:
            continue
        names = [n for n, _ in new]
        if k in names:
            new[names.index(k)] = (k, lines)
        else:                                                    # where it stood before
            before = [n for n, _ in old[:i] if n in names]
            new.insert(names.index(before[-1]) + 1 if before else len(new), (k, lines))
    out = "".join("\n".join(v) + "\n" for _, v in new)
    yaml.safe_load(out)
    return out, kept


def convert(post, row, reg, name=None):
    # Blogger marks a repeated address with _2, _8 ...; folder names here use hyphens only (NAMING.md)
    folder_name = name or Path(post["url"]).stem.replace("_", "-")
    folder = B.ROOT / "posts" / post["when"].strftime("%Y/%m") / folder_name
    if (folder / "index.qmd").exists() and "--redo" not in sys.argv:
        raise SystemExit(f"{folder.relative_to(B.ROOT)} exists: not overwriting")
    old_front = ""      # read before anything is removed
    if (folder / "index.qmd").exists():
        old_front = (folder / "index.qmd").read_text(encoding="utf-8").split("---\n", 2)[1]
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
    body = lift_headings(B.references_heading(tidy(anchors(B.table_notes(body)))))
    body, promoted = tables(table_rules(body))
    body = lists(body)
    abstract, body = abstract_of(body)
    md, notes = captions(caption_attrs(pandoc(body)), folder)
    md, noted = end_note(md)
    md = small_notes(frames(empty_lines(references_line(md))))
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
    kept = []
    if old_front:
        front, kept = keep_header(front, old_front, bool(cats))
    if not cats and "categories" not in kept:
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
    if old_front:
        print("    kept from the header: " + (", ".join(kept) or "nothing"))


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
