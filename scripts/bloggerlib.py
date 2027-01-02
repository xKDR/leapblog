"""Shared by the Blogger migration scripts (blogger-inventory.py,
blogger-convert.py, blogger-verify.py).

The source is the Google Takeout of the old blog:
  reference material for claude/old leap materials/Blogger/Blogs/The Leap Blog/feed.atom
plus, for posts published after the export, one JSON file per post under
migration/additions/ (the entry as Blogger's public feed gives it).

Run these scripts with /usr/bin/python3 or .venv/bin/python: the Homebrew
python3 on the editors' machine has a broken XML parser.
"""
import csv
import html
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEED = ROOT / "reference material for claude/old leap materials/Blogger/Blogs/The Leap Blog/feed.atom"
ADDITIONS = ROOT / "migration" / "additions"
TRACKER = ROOT / "migration" / "tracker.csv"
REGISTRY = ROOT / "authors" / "_authors.yml"
EXPORT_DATE = "2026-12-21"
IST = timezone(timedelta(hours=5, minutes=30))
NS = {"a": "http://www.w3.org/2005/Atom", "b": "http://schemas.google.com/blogger/2018"}

# What the tracker records. The columns after `new_path` are filled in by
# hand or by the scripts as each article passes that check: yes / no / n-a.
COLUMNS = ["n", "blogger_id", "date", "old_url", "title", "kind", "authors",
           "author_source", "labels", "words", "images", "tables", "needs_care",
           "batch", "new_path", "converted", "text_checked", "images_done",
           "citation_checked", "pdf_checked", "thumbnails", "reviewed", "notes"]
STATUS = COLUMNS[COLUMNS.index("batch"):]


def _ist(stamp):
    """Blogger's UTC timestamp -> the IST date the post carried on the blog."""
    d = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return d.astimezone(IST)


def load_posts():
    """Every live post, newest first: export, then additions not in it."""
    posts, seen = [], set()
    for e in ET.parse(FEED).getroot().findall("a:entry", NS):
        if e.findtext("b:type", namespaces=NS) != "POST":
            continue
        if e.findtext("b:status", namespaces=NS) != "LIVE":
            continue
        url = e.findtext("b:filename", namespaces=NS)
        seen.add(url)
        posts.append({
            "id": e.findtext("a:id", namespaces=NS).split("post-")[1],
            "title": (e.findtext("a:title", namespaces=NS) or "").strip(),
            "when": _ist(e.findtext("a:published", namespaces=NS)),
            "url": url,
            "labels": [c.attrib["term"] for c in e.findall("a:category", NS) if c.attrib.get("term")],
            "html": e.findtext("a:content", namespaces=NS) or "",
            "account": e.findtext("a:author/a:name", namespaces=NS) or "",
            "source": "export",
        })
    for f in sorted(ADDITIONS.glob("*.json")) if ADDITIONS.exists() else []:
        e = json.loads(f.read_text())
        url = re.sub(r"^https?://[^/]+", "", next(l["href"] for l in e["link"] if l["rel"] == "alternate"))
        if url in seen:
            continue
        posts.append({
            "id": e["id"]["$t"].split("post-")[1],
            "title": e["title"]["$t"].strip(),
            "when": _ist(e["published"]["$t"]),
            "url": url,
            "labels": [c["term"] for c in e.get("category", [])],
            "html": e["content"]["$t"],
            "account": e["author"][0]["name"]["$t"],
            "source": f.name,
        })
    posts.sort(key=lambda p: p["when"], reverse=True)
    return posts


# ---- the byline ------------------------------------------------------------
_BYLINE = re.compile(
    # up to 4,000 characters: five linked names are that long in the HTML.
    # What is accepted as names is judged on the text, in byline() below.
    # A <style> block may stand before it, and a new paragraph may open straight
    # after it with the byline's own never closed.
    r"(?is)^(?P<style>\s*<style\b[^>]*>.*?</style>)?\s*(?:<(?:div|p|i|em|span)[^>]*>(?:\s|&nbsp;)*)*by\s+(?P<names>.{2,4000}?)\.?\s*"
    r"(?:</(?:i|em|span)>\s*)*(?:</p>|</div>|<br\s*/?>\s*<br\s*/?>|<br\s*/?>\s*(?=<h\d)|(?:<br\s*/?>\s*)?(?=<p\b)|\n\s*\n)")
# what stands between two names ("vs." in a debate: both sides wrote it)
_BETWEEN = r"\s*,\s*and\s+|\s*,\s*|\s+and\s+|\s*&\s*|\s+vs\.?\s+"
_NOT_A_NAME = re.compile(r"\d|appeared|anonymous|:|\bLtd\b|\bthey\b|\bI have\b", re.I)


def strip_tags(h):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def _bare_byline(post_html):
    """(names, rest) for a byline written without "by": a first paragraph that
    holds nothing but names, at least two of them linked to their old author
    pages ("<a>A</a>, <a>B</a> and C"). ([], post_html) otherwise."""
    m = re.match(r"(?is)\s*(?:<div\b[^>]*>\s*)*<p\b[^>]*>(.*?)</p>", post_html)
    linked = r"""<a\b[^>]*href="[^"]*/author-[^"/]*\.html"""
    if not m or len(re.findall(linked, m.group(1))) < 2:
        # one linked name is enough where the line, closed by its full stop,
        # is two or more names and nothing else ("<a>A</a>, B and C.")
        m = re.match(r"(?is)\s*(?:<(?:div|p)\b[^>]*>\s*)*((?:(?!</?(?:p|div|br|table|h\d)\b).){5,900}?)\s*(?:</p>|</div>|<br\b[^>]*>)", post_html)
        line = strip_tags(m.group(1)).replace(" ,", ",").replace(" .", ".") if m else ""
        if not m or not re.search(linked, m.group(1)) or not line.endswith(".") or len(line) > 160:
            return [], post_html
        each = [n.strip() for n in re.split(_BETWEEN, line.rstrip(". ")) if n.strip()]
        if len(each) < 2 or any(not re.fullmatch(r"(?:[A-Z][\w.'-]*\s+){1,3}[A-Z][\w.'-]*", n) for n in each):
            return [], post_html
    names = [n.strip() for n in re.split(_BETWEEN,
                                         strip_tags(m.group(1).replace("</a>", "</a> ")).rstrip(". ").replace(" ,", ",")) if n.strip()]
    if any(_NOT_A_NAME.search(n) or len(n) > 40 or len(n.split()) > 4 for n in names):
        return [], post_html
    return names, post_html[m.end():]


def byline(post_html):
    """(names, html without the byline). names is [] when the post has no
    'by A, B and C.' line, or the line does not read as a list of names."""
    m = _BYLINE.match(post_html)
    lead = ""
    if not m:
        # a short line above the byline (a subtitle: "X by Y: A Review")
        first = re.match(r"(?is)\s*<p\b[^>]*>.*?</p>\s*", post_html)
        if first and len(strip_tags(first.group(0))) <= 200:
            m2 = _BYLINE.match(post_html[first.end():])
            if m2 and not strip_tags(first.group(0)).lower().startswith("by "):
                names, rest = byline(post_html[first.end():])
                if names:
                    return names, first.group(0) + rest
        return _bare_byline(post_html)
    text = strip_tags(m.group("names")).rstrip(". ")
    names = [n.strip() for n in re.split(_BETWEEN, text) if n.strip()]
    if not names or len(names) > 15 or any(_NOT_A_NAME.search(n) or len(n) > 40 or len(n.split()) > 5 for n in names):
        return [], post_html
    return names, (m.group("style") or "") + post_html[m.end():]


def kind(post):
    t, labels = post["title"].lower(), [l.lower() for l in post["labels"]]
    if re.search(r"/author-[^/]*\.html$", post["url"]):
        return "author-page"
    if "announcements" in labels or t.startswith("announcement"):
        return "announcement"
    if t.startswith("interesting readings"):
        return "readings"
    return "article"


def run_pandoc(text, args):
    """pandoc, called directly and through files.

    Not `quarto pandoc` with pipes: piped through Quarto's wrapper, the output
    now and then arrived with a piece of about 1,500 characters missing from
    its middle (two articles in the first two batches, a different one each
    run). The word check caught both. Files do not have the problem."""
    import shutil
    import subprocess
    import tempfile
    exe = shutil.which("pandoc")
    if not exe:
        q = shutil.which("quarto")
        if not q:
            raise SystemExit("neither pandoc nor quarto is on the PATH")
        tools = Path(q).resolve().parent / "tools"
        exe = next((str(p) for p in list(tools.glob("*/pandoc")) + [tools / "pandoc"] if p.is_file()), None)
        if not exe:
            raise SystemExit(f"no pandoc inside {tools}")
    with tempfile.TemporaryDirectory() as d:
        src, out = Path(d) / "in.txt", Path(d) / "out.txt"
        src.write_text(text, encoding="utf-8")
        r = subprocess.run([exe, str(src), "-o", str(out)] + args, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr)
        return out.read_text(encoding="utf-8")


def same_letters(post_html, old_url):
    """The post as the checker should read it. A repair may put a table's own
    words in a better place (a heading in two rows joined into one, two captions
    made one). Where the repaired post has exactly the letters and figures of
    the untouched one, none added and none lost, the article is compared with
    the repaired post; otherwise with the untouched one."""
    letters = lambda h: sorted(c for c in strip_tags(h) if c.isalnum())
    fixed = post_html
    for f in sorted((ROOT / "migration" / "repairs").glob("*.json")):
        fix = json.loads(f.read_text(encoding="utf-8"))
        if fix["old_url"] == old_url:
            for old, new in fix.get("replace", []):
                fixed = fixed.replace(old, new)
    if letters(fixed) != letters(post_html):
        fixed = post_html
    return mended_addresses(fixed, old_url)


def mended_addresses(post_html, old_url):
    """A repair file may list addresses that could never have worked as typed
    (no http://, a space in the middle) with the address that was meant. The
    checker uses this too, so that it expects exactly these and nothing else."""
    for f in sorted((ROOT / "migration" / "repairs").glob("*.json")):
        fix = json.loads(f.read_text(encoding="utf-8"))
        if fix["old_url"] != old_url:
            continue
        for old, new in fix.get("addresses", []):
            if not post_html.count(f'"{old}"'):
                raise SystemExit(f"{f.name}: this address is not in the post: {old}")
            post_html = post_html.replace(f'"{old}"', f'"{new}"')
    return post_html


def references_heading(post_html):
    """The one change of wording the migration makes, by the editors' rule:
    the closing list is headed "References" on this site, so a heading that
    reads "Bibliography" (or "Selected bibliography") is renamed. Used by the
    converter, and by the checker so that it expects exactly this and
    nothing else."""
    def swap(m):
        word = "references" if m.group(3).islower() else "References"
        return m.group(1) + (m.group(2) or "") + word + m.group(4)
    return re.sub(r"(?i)(<h[1-6][^>]*>\s*)(selected\s+)?(bibliography)(\s*</h[1-6]>)", swap, post_html)


def figures_in_tables(html_):
    """A table used only to lay out pictures, each under its own line
    "Figure N: ..." (a heading or bold), is not a table: every label and
    picture becomes a paragraph, and then a numbered figure like any other."""
    def plain(m):
        t = m.group(0)
        cells = re.split(r"(?i)</?t[dr]\b[^>]*>|</?table\b[^>]*>|</?tbody\b[^>]*>", t)
        labels, pics = [], []
        for c in cells:
            here = re.findall(r"(?is)(?:<a\b[^>]*>\s*)?<img\b[^>]*>(?:\s*</a>)?", c)
            words = strip_tags(c)
            if words and not re.match(r"(?:Figure|Fig\.?)\s*\d+\s*[:.]", words):
                return t
            if words:
                labels.append(words.replace("&", "&amp;").replace("<", "&lt;"))
            pics += here
        if not labels or len(labels) != len(pics):
            return t
        return "\n".join("<p><b>%s</b></p>\n<p>%s</p>" % pair for pair in zip(labels, pics))
    return re.sub(r"(?is)<table\b(?:(?!</?table\b).)*</table>", plain, html_)


def table_notes(post_html):
    """A note written between a table's caption and the table
    (<div class="table-note">) goes under the table, where the site sets
    notes. Used by the converter, and by the checker so that it expects the
    words in that order."""
    return re.sub(r'(?is)(<div class="table-note"[^>]*>(?:(?!</div>).)*</div>)(\s*)(<table\b.*?</table>)', r"\3\2\1", post_html)


def slug(s):
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ---- words, read straight from the HTML -------------------------------------
# An independent reading of the Blogger post (no pandoc), so the word-for-word
# check does not share a blind spot with the converter.
class _Words(HTMLParser):
    SKIP = {"script", "style"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        self.out.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        self.out.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


_PUNCT = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                        "\u2013": "-", "\u2014": "-", "\u2212": "-", "\u00a0": " ",
                        "\u2026": "...", "\u200b": "", "\ufeff": ""})


def normal(text):
    """Text with typographic variants folded, so 'smart' punctuation that the
    site adds on its own is not reported as a change of wording."""
    text = unicodedata.normalize("NFKC", text).translate(_PUNCT)
    text = re.sub(r"-{2,}", "-", text)
    return re.sub(r"\s+", " ", text).strip()


def words_of_html(h):
    p = _Words()
    p.feed(h)
    return normal("".join(p.out)).split()


# ---- the tracker -------------------------------------------------------------
def read_tracker():
    if not TRACKER.exists():
        return {}
    with TRACKER.open(newline="", encoding="utf-8") as f:
        return {r["blogger_id"]: r for r in csv.DictReader(f)}


def write_tracker(rows):
    TRACKER.parent.mkdir(exist_ok=True)
    with TRACKER.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})
