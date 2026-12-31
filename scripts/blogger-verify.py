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
        out.append(re.sub(r"#gsc\.tab=0.*$", "", u))      # Blogger's search widget adds this
    return out


def check(post, folder):
    qmd = (folder / "index.qmd").read_text(encoding="utf-8")
    _, front, body = qmd.split("---\n", 2)
    meta = yaml.safe_load(front)
    names, src = B.byline(post["html"])
    src = B.references_heading(src)                         # the one rename the editors asked for
    problems = []

    # ---- words
    # the site prints "Figure N: " and "Table N: " itself, from {#fig-N} / {#tbl-N}
    body = re.sub(r"!\[(.*?)\]\(([^)\s]+)\)\{#fig-(\d+)[^}]*\}", r"![Figure \3: \1](\2)", body, flags=re.S)
    body = re.sub(r"(?m)^: (.*?) \{#tbl-(\d+)\}[ \t]*$", r": Table \2: \1", body)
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
    t_src = len(re.findall(r"<table\b", src, re.I)) - len(re.findall(r"tr-caption-container", src))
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
    return problems, len(a), n_src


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
