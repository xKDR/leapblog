#!/usr/bin/env python3
"""Check migrated articles against the Blogger posts they came from.

    .venv/bin/python scripts/blogger-verify.py --batch 1
    .venv/bin/python scripts/blogger-verify.py posts/2026/10/some-article

For each article it compares, with the old post:

  words     every word, in order. The Blogger HTML is read directly (no
            pandoc), the article is rendered from its .qmd, so the two sides
            do not share a blind spot. Only typography is forgiven: curly or
            straight quotes, the kind of dash, spacing.
  links     every address linked from the post is linked from the article
  pictures  as many pictures, each one a file in the article's folder
  tables    as many tables

It sets `text_checked` (and `images_done`) in migration/tracker.csv to yes or
no. Exit status 1 if any article differs. A difference is not always a
mistake (a caption that became a real caption, say): read it, then either fix
the article or record why in the tracker's notes and set the cell by hand.
"""
import difflib
import html
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bloggerlib as B
import yaml

WORD = re.compile(r"[^\W_]+(?:[.,'/:\-][^\W_]+)*|[$%&@#+=<>]")


def published_abstract(meta):
    """The abstract as the post published it. Where the journal has cut an
    authors' abstract to 100 words (prompts/abstracts/README.md), the
    published text is kept in `abstract-as-published` and checked from there."""
    return meta.get("abstract-as-published") or meta.get("abstract")


def words(text):
    return WORD.findall(B.normal(text))


def render(md):
    return B.run_pandoc(md, ["-f", "markdown", "-t", "html", "--wrap=none", "--mathjax"])


def attr_text(u):
    """An attribute's value as a browser reads it. Unlike html.unescape, a
    name with no semicolon is left alone: in href="…&sectionId=1" the &sect
    is part of the address, not a section sign."""
    return re.sub(r"&(#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);", lambda m: html.unescape(m.group(0)), u)


def hrefs(h):
    out = []
    # href="…", href='…' or href=… : old posts use all three
    for u in (a or b or c for a, b, c in re.findall(r"""<a\b[^>]*\bhref\s*=\s*(?:"([^"]+)"|'([^']+)'|([^\s>]+))""", h, re.I)):
        # as a browser reads an address: line breaks and tabs inside it are
        # taken out, and a space is sent as %20. Both sides are read this way.
        u = re.sub(r"[\t\r\n]", "", attr_text(u)).strip().replace(" ", "%20")
        if u.startswith("#") or "#fn" in u:
            continue
        u = re.sub(r"#gsc\.tab=0.*$", "", u)               # Blogger's search widget adds this
        # brackets and the like are the same address written out or as %5B
        out.append(re.sub(r'[\[\]{}<>()"|^`]', lambda m: "%%%02X" % ord(m.group(0)), re.sub(r"%[0-9a-fA-F]{2}", lambda m: m.group(0).upper(), u)))
    return out


def check(post, folder):
    qmd = (folder / "index.qmd").read_text(encoding="utf-8")
    _, front, body = qmd.split("---\n", 2)
    meta = yaml.safe_load(front)
    names, src = B.byline(post["html"])
    src = B.same_letters(src, post["url"])
    src = B.figures_in_tables(src)                          # pictures laid out in a table are figures
    src = B.table_notes(B.references_heading(src))          # the one rename, and a table's note under it
    # "Table 3:Average": the site prints a numbered caption's label itself, with
    # a space after the colon. The space is the only difference allowed.
    for kind, n in re.findall(r"\{#(fig|tbl)-(\d+)[ }]", body):
        label = "Table" if kind == "tbl" else r"(?:Figure|Fig\.?)"
        src = re.sub(r"\b(%s\s*%s\s*:)(?=[^\s\d<&])" % (label, n), r"\1 ", src)
    # a <caption> typed after the rows is shown above them all the same
    src = re.sub(r"(?is)(<table\b[^>]*>)((?:(?!</?table\b|<caption\b).)+)(<caption\b.*?</caption>)", r"\1\3\2", src)
    problems = []

    # ---- words
    # the site prints "Figure N: " and "Table N: " itself, from {#fig-N} / {#tbl-N}
    def figure_label(m):        # "Fig 1:" in the post is numbered, and printed, as Figure 1
        short = re.search(r"\bFig\.?\s*%s\s*[:.]" % m.group(3), B.strip_tags(post["html"]))
        return "![%s %s: %s](%s)" % ("Fig" if short else "Figure", m.group(3), m.group(1), m.group(2))
    body = re.sub(r"!\[((?:(?!!\[).)*?)\]\(([^)\s]+)\)\{#fig-(\d+)[^}]*\}", figure_label, body, flags=re.S)
    body = re.sub(r"(?m)^([ \t]*): ((?:.*\\\n)*.*?) \{#tbl-(\d+)\}[ \t]*$", r"\1: Table \3: \2", body)
    target_html = render((published_abstract(meta) or "") + "\n\n" + body)
    target_html = re.sub(r'<a href="#fnref\d+"[^>]*>.*?</a>', "", target_html, flags=re.S)   # footnote back-arrows
    # maths: the marks around it ($x$, \(x\), $$x$$) are not words. Take them
    # off both sides and compare what is inside. A dollar sign that is money
    # (\$86, or $5 with a digit after the closing sign) is left in place,
    # by the same rule pandoc uses to tell the two apart.
    target_html = re.sub(r'<span class="math inline">\\\((.*?)\\\)</span>', r"\1", target_html, flags=re.S)
    src = src.replace("$$", " ")
    src = re.sub(r"(?<![\\$])\$(?=[^\s$])((?:[^$\\\n]|\\.){0,300}?)(?<=[^\s\\])\$(?!\d)", r"\1", src)
    src = re.sub(r"<!--.*?-->", "", src, flags=re.S)        # text the author had commented out was never published
    a = words(" ".join(B.words_of_html(src)))
    b = words(" ".join(B.words_of_html(target_html)))
    if published_abstract(meta) and a[:1] == ["Abstract"]:
        a = a[1:]                                           # the heading became the abstract block
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        problems.append("words  %-7s blog: «%s»  site: «%s»   (after: …%s)" % (
            op, " ".join(a[i1:i2])[:140], " ".join(b[j1:j2])[:140], " ".join(a[max(0, i1 - 6):i1])))

    # ---- stray backslashes: an escape that survived as a visible character
    def slashes(h, source):
        h = re.sub(r"(?is)<(pre|code)\b.*?</\1>", " ", h)
        if source:
            h = h.replace("\\$", "$")
            h = re.sub(r"(?s)\\\(.*?\\\)|\\\[.*?\\\]", " ", h)
            h = re.sub(r"(?<!\$)\$(?=[^\s$])(?:[^$\n]){0,300}?(?<=\S)\$(?!\d)", " ", h)
        else:
            h = re.sub(r'(?s)<span class="math[^"]*">.*?</span>', " ", h)
        return " ".join(B.words_of_html(h)).count("\\")
    raw_target = render((published_abstract(meta) or "") + "\n\n" + body)
    extra = slashes(raw_target, False) - slashes(B.byline(post["html"])[1], True)
    if extra > 0:
        problems.append(f"words  {extra} backslash(es) show in the article that the post did not show")
    if "\\" in str(meta.get("description", "")).replace("\\$", ""):
        problems.append("words  a backslash shows in the description")

    # ---- leftover styling in a caption: pandoc writes a <table>'s style after
    # its caption in braces and reads it back in silence, but the site prints
    # it as words ("Table 5: ... {style="font-size: 90%"}")
    for line in re.findall(r'(?m)^\s*: .*\{[^}#]*=[^}]*\}[ \t]*$', body):
        problems.append("words  a caption ends in styling the site will print: " + line.strip()[-60:])

    # ---- links
    src_no_img = re.sub(r'<a\b[^>]*>\s*<img\b[^>]*>\s*</a>', "", src, flags=re.I | re.S)
    want, have = hrefs(src_no_img), hrefs(target_html)
    for u in sorted(set(want)):
        if want.count(u) > have.count(u):
            problems.append(f"links  missing or fewer: {u}")
    for u in sorted(set(have)):
        if have.count(u) > want.count(u):
            problems.append(f"links  not in the post: {u}")

    # ---- pictures
    n_src = len(re.findall(r"<img\b", src, re.I))
    files = re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', target_html, re.I)
    if n_src != len(files):
        problems.append(f"pictures  {n_src} in the post, {len(files)} in the article")
    for f in files:
        if not (folder / f).exists():
            problems.append(f"pictures  {f} is not in the folder")
    # ---- tables (Blogger's captioned picture is a table in its HTML: not counted)
    # nor is a table that only lays out photographs, with no word in it
    t_src = sum(1 for t in re.findall(r"(?is)<table\b(?:(?!<table\b).)*", src) if "tr-caption-container" not in t.split(">")[0]
                and not ("<img" in t and not B.strip_tags(t.split("</table>")[0]).replace("\u00a0", " ").strip()))
    t_have = len(re.findall(r"<table\b", target_html, re.I))
    if t_src != t_have:
        problems.append(f"tables  {t_src} in the post, {t_have} in the article")

    # ---- list items: as many as the post has, none of them empty (an empty
    # item where the post has none pushes every number after it up by one)
    def items(h):
        found = re.findall(r"(?is)<li\b[^>]*>(.*?)(?=<li\b|</li>|</[ou]l>)", h)
        return len(found), sum(1 for x in found if not re.sub(r"(?s)<[^>]+>|&nbsp;|\s", "", x))
    (li_src, empty_src), (li_have, empty_have) = items(src), items(target_html)
    if li_src != li_have:
        problems.append(f"lists  {li_src} items in the post, {li_have} in the article")
    if empty_have > empty_src:
        problems.append(f"lists  {empty_have - empty_src} empty item(s) the post does not have")
    problems += layout(src, target_html)
    return problems, len(a), n_src


def header_rows(h):
    """For each table, the words of its header cells: the rows of <thead>, or
    the rows of <th> at the top."""
    out = []
    for t in re.findall(r"(?is)<table\b.*?</table>", h):
        if "tr-caption" in t:
            continue
        head = re.search(r"(?is)<thead\b[^>]*>(.*?)</thead>", t)
        rows = re.findall(r"(?is)<tr\b[^>]*>(.*?)(?=<tr\b|</tr>|</table>|</thead>|</tbody>)", head.group(1) + "</thead>" if head else t)
        if not head:
            top = []
            for r in rows:
                if not re.search(r"(?i)<th\b", r) or re.search(r"(?i)<td\b", r):
                    break
                top.append(r)
            rows = top if len(top) < len(rows) else []
        out.append(words(" ".join(B.words_of_html(" ".join(rows)))))
    return out


def layout(src, target):
    """Faults the word check cannot see."""
    found = []
    want, have = header_rows(src), header_rows(target)
    tables = [t for t in re.findall(r"(?is)<table\b.*?</table>", target) if "tr-caption" not in t]
    for i, (w, h) in enumerate(zip(want, have)):
        # a title row that became the caption, or a heading lower down set in
        # bold, is not lost
        kept = words(" ".join(B.words_of_html(" ".join(
            re.findall(r"(?is)<(?:caption|strong)\b[^>]*>(.*?)</(?:caption|strong)>", tables[i]))))) if i < len(tables) else []
        lost = [x for x in w if x not in h and x not in kept]
        if lost:
            found.append(f"header  table {i + 1}: header cells of the post are not header cells here: " + " ".join(lost)[:120])
    if re.search(r"(?is)<h[1-6]\b[^>]*>\s*(?:<[^>]+>\s*)*</h[1-6]>", target):
        found.append("headings  an empty heading")
    ids = set(re.findall(r'\bid="([^"]+)"', target))
    for x in sorted(set(re.findall(r'href="#([^"]*)"', target)) - ids):
        found.append(f"links  #{x} points to a place that is not in the article")
    plain = re.sub(r'(?is)<(pre|code)\b.*?</\1>|<span class="math[^"]*">.*?</span>', " ", target)
    stars = lambda h: " ".join(B.words_of_html(h)).count("*")
    if stars(plain) > stars(src):
        found.append(f"words  {stars(plain) - stars(src)} asterisk(s) show that the post did not show: broken italics")
    for x in re.findall(r"(?is)<su[bp]\b[^>]*>(.*?)</su[bp]>", target):
        if len(B.strip_tags(x)) > 30:
            found.append("layout  a long superscript or subscript, which cannot break: " + B.strip_tags(x)[:60])
    return found


def main():
    rows = B.read_tracker()
    posts = {p["id"]: p for p in B.load_posts()}
    if "--batch" in sys.argv:
        b = sys.argv[sys.argv.index("--batch") + 1]
        todo = [r for r in rows.values() if r["batch"] == b and r["new_path"]]
    else:
        want = {a.rstrip("/") for a in sys.argv[1:]}
        todo = [r for r in rows.values() if r["new_path"] in want]
    bad = 0
    for r in todo:
        problems, n, n_img = check(posts[r["blogger_id"]], B.ROOT / r["new_path"])
        wordy = [p for p in problems if not p.startswith("pictures")]
        if r["batch"] != "0":     # batch 0 was edited by hand on purpose: reported, never re-ticked
            r["text_checked"] = "no" if wordy else "yes"
            if n_img:
                r["images_done"] = "no" if any(p.startswith("pictures") for p in problems) else "yes"
        print(("DIFFERS " if problems else "same    ") + r["new_path"] + f"  ({n} words, {n_img} pictures)")
        for p in problems[:40]:
            print("    " + p)
        if len(problems) > 40:
            print(f"    … and {len(problems) - 40} more")
        bad += bool(problems)
    B.write_tracker(sorted(rows.values(), key=lambda r: int(r["n"])))
    print(f"{len(todo) - bad} of {len(todo)} the same")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
