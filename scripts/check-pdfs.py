#!/usr/bin/env python3
"""Check that every article's PDF is right. It reads; it changes nothing.

    .venv/bin/python scripts/check-pdfs.py                        # every article
    .venv/bin/python scripts/check-pdfs.py posts/2026/11/my-slug  # one, or several
    .venv/bin/python scripts/check-pdfs.py --batch 2              # a migration batch

The PDFs are the ones in _site/ (build them with `quarto render` or
scripts/build-pdfs.py). Each is judged by what is in the file, not by how it
was made. Exit status 1 if any article fails. What is checked:

  header      the article's header has what every label is made from: a
              title, an author, a date (YYYY-MM-DD) and an abstract (the
              authors' own or the journal's). No topics is printed as "look"
  there       _site/posts/YYYY/MM/slug/index.pdf exists and opens
  size        5 MB or less (Google Scholar indexes nothing larger)
  fonts       every font is embedded, and none is of the kind called Type 3,
              which Google Scholar asks publishers to avoid (pdffonts)
  metadata    what the file says about itself, which search engines and
              reference managers read. In the Info dictionary: Title, Author,
              Subject and Keywords are the article's title, authors (all, in
              order), abstract (the one on the first page; the description
              where there is none) and keywords (or topics); the Creator
              names The Leap Journal. In the XMP packet: the same title,
              abstract and keywords, one entry for each author in order, the
              date of publication, the journal as publication and publisher,
              the language (en-IN) and the article's address
  readable    the text a machine takes out of the file has no character that
              stands for nothing (a letter the font could not name)
  first page  begins with the title (and subtitle, if there is one), then
              the authors, before anything else
  citation    "Cite as", the note at the foot of the first page, is the
              Chicago author-date citation, character for
              character: the one scripts/check-citations.py composes, and the
              one on the built web page when the site has been built
  abstract    an article with an abstract (the authors' own or the journal's)
              has it on the first page, under "Abstract"; no "Keywords" line
              is printed (the topics are in the metadata only)
  contents    where there is a table of contents, each page number in it is
              the page its heading is on
  references  the reference list, when the article has one, is headed
              "References"
  text        no words are lost: every paragraph, heading, caption, table
              cell, list item and footnote of the article is looked for in
              the text of the PDF (letters and digits only, so hyphenation,
              ligatures, line and page breaks, section and page numbers and
              where a footnote lands do not matter), and each piece of the PDF's text
              can answer for one piece of the article only. A run of about
              three words or more that cannot be found is a failure; a
              shorter one is printed as "look" and does not fail the check.
  symbols     currency and mathematical signs in the article's text (the
              rupee sign, for one) appear in the PDF at least as often: a
              font without the glyph would drop them silently
  margins     nothing is printed outside the text block (a line, a table or
              a picture running into the margin, text running down into the
              page number), on any page; and no page before the last is left
              almost empty
  numbers     every numbered table and figure has the number it has on the
              built web page
  columns     two figures side by side in a table are two figures in the
              PDF, not run together into one (the columns of a table too wide
              for its page)

What is deliberately not looked for in the PDF: content marked for the web
only (`content-visible when-format="html"`), scripts and styles, the alt text
of pictures, mathematics (its printed form is not its source), and the code
of executed chunks (posts/_metadata.yml sets `echo: false` for the PDF).
PDF.md says what the check cannot see.
"""
import html
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import bloggerlib as B  # noqa: E402
import yaml  # noqa: E402

_spec = importlib.util.spec_from_file_location("check_citations", ROOT / "scripts" / "check-citations.py")
CC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CC)        # the reference composition of the citation

MAX_BYTES = 5_000_000
# the page of theme/pdf/preamble.tex, in millimetres (A4, a text block of
# 140 by 237, the page number 12 below it)
PAGE_W, PAGE_H = 210.0, 297.0
COLUMN_LEFT, COLUMN_RIGHT = 35.0, 175.0
TEXT_TOP, TEXT_BOTTOM = 30.0, 267.0
HEAD_TOP, FOOT_BOTTOM = 27.0, 281.0     # above the first line, below the page number
FOLIO_TOP = 275.5                       # where the page number begins
SLACK = 1.0                             # mm: hanging punctuation, anti-aliasing
MIN_RUN = 12        # letters and digits: about three words
REFS = re.compile(r"(?im)^#{1,6}\s*(selected\s+)?(references|bibliography)\s*(\{[^}]*\})?\s*$")


def tool(name):
    exe = shutil.which(name) or shutil.which(name, path="/opt/homebrew/bin:/usr/local/bin")
    if not exe:
        raise SystemExit(f"{name} is not installed (it comes with poppler)")
    return exe


def run(args):
    r = subprocess.run(args, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


# ---- text, reduced to what must survive typesetting ------------------------
QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-", " ": " "})


def fold(s):
    """For comparing metadata: typographic quotes and dashes, and spacing, set aside."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(s)).translate(QUOTES)).strip()


def squeeze(s):
    """Letters and digits only, lower case: hyphenation, ligatures, spacing and
    punctuation cannot make two texts differ."""
    return "".join(ch for ch in unicodedata.normalize("NFKC", s).lower() if ch.isalnum())


def nospace(s):
    return re.sub(r"\s+", "", fold(s))


# ---- the article, as the pieces of text a reader must find ------------------
FOR_PDF = {"pdf", "latex"}


def keep_div(classes, attrs):
    a = dict(attrs)
    if "content-visible" in classes:
        if "when-format" in a:
            return a["when-format"] in FOR_PDF
        if "unless-format" in a:
            return a["unless-format"] not in FOR_PDF
    if "content-hidden" in classes:
        if "when-format" in a:
            return a["when-format"] not in FOR_PDF
        if "unless-format" in a:
            return a["unless-format"] in FOR_PDF
        return False
    return True


class Pieces:
    """Walks pandoc's JSON. `text` is a list of strings; `rows` a list of
    lists of cell strings. A footnote, a formula and a cross-reference each
    end a piece: what is printed at that point is not what was typed."""

    def __init__(self):
        self.text, self.rows, self.skipped_code = [], [], 0

    def inlines(self, xs):
        pieces, cur, notes = [], [], []

        def cut():
            if cur:
                pieces.append("".join(cur))
                cur.clear()

        def go(items):
            for x in items:
                t, c = x["t"], x.get("c")
                if t == "Str":
                    cur.append(c)
                elif t in ("Space", "SoftBreak", "LineBreak"):
                    cur.append(" ")
                elif t in ("Emph", "Strong", "Underline", "Strikeout", "Superscript", "Subscript", "SmallCaps"):
                    go(c)
                elif t == "Quoted":
                    go(c[1])
                elif t == "Code":
                    cur.append(c[1])
                elif t in ("Link", "Span"):
                    go(c[1])
                elif t == "Note":
                    cut()
                    notes.append(c)
                elif t in ("Math", "Cite", "RawInline"):
                    cut()
                # Image: the alt text is not printed
        go(xs)
        cut()
        return pieces, notes

    def add_inlines(self, xs):
        pieces, notes = self.inlines(xs)
        self.text.extend(pieces)
        for n in notes:
            self.blocks(n)

    def cell_text(self, blocks):
        sub = Pieces()
        sub.blocks(blocks)
        self.skipped_code += sub.skipped_code
        self.rows.extend(sub.rows)
        return sub.text

    def html(self, text):
        clean = re.sub(r"(?is)<!--.*?-->|<script.*?</script>|<style.*?</style>", "", text)
        if not clean.strip():
            return
        doc = json.loads(B.run_pandoc(clean, ["-f", "html", "-t", "json"]))
        self.blocks(doc["blocks"])

    def blocks(self, bs):
        for b in bs:
            t, c = b["t"], b.get("c")
            if t in ("Para", "Plain"):
                self.add_inlines(c)
            elif t == "Header":
                if not re.fullmatch(r"(selected )?(references|bibliography)", B.normal(self.plain(c[2])).lower()):
                    self.add_inlines(c[2])
            elif t == "CodeBlock":
                classes = c[0][1]
                if "leap-executed" in classes:
                    self.skipped_code += 1          # an executed chunk: echo is off in the PDF
                else:
                    self.text.extend(line for line in c[1].split("\n") if line.strip())
            elif t == "RawBlock":
                if c[0].startswith("html"):
                    self.html(c[1])
            elif t == "BlockQuote":
                self.blocks(c)
            elif t == "Div":
                if keep_div(c[0][1], c[0][2]):
                    self.blocks(c[1])
            elif t == "OrderedList":
                for item in c[1]:
                    self.blocks(item)
            elif t == "BulletList":
                for item in c:
                    self.blocks(item)
            elif t == "DefinitionList":
                for term, defs in c:
                    self.add_inlines(term)
                    for d in defs:
                        self.blocks(d)
            elif t == "LineBlock":
                for line in c:
                    self.add_inlines(line)
            elif t == "Figure":
                self.blocks(c[1][1])
                self.blocks(c[2])
            elif t == "Table":
                self.blocks(c[1][1])
                rows = list(c[3][1])
                for body in c[4]:
                    rows += list(body[2]) + list(body[3])
                rows += list(c[5][1])
                for row in rows:
                    cells = [" ".join(self.cell_text(cell[4])) for cell in row[1]]
                    if any(x.strip() for x in cells):
                        self.rows.append(cells)

    @staticmethod
    def plain(xs):
        p = Pieces()
        pieces, _ = p.inlines(xs)
        return " ".join(pieces)


CELL = re.compile(r"(?m)^(\s*`{3,})\s*\{[A-Za-z0-9_]+(?:[ ,][^}]*)?\}\s*$")


def stringify(xs):
    """pandoc.utils.stringify, for a list of inlines or blocks in JSON."""
    out = []
    for x in xs:
        t, c = x["t"], x.get("c")
        if t == "Str":
            out.append(c)
        elif t in ("Space", "SoftBreak", "LineBreak"):
            out.append(" ")
        elif t in ("Code", "Math", "RawInline"):
            out.append(c[1])
        elif t in ("Emph", "Strong", "Underline", "Strikeout", "Superscript", "Subscript", "SmallCaps",
                   "Para", "Plain"):
            out.append(stringify(c))
        elif t in ("Quoted", "Link", "Span", "Image", "Cite"):
            out.append(("“%s”" if t == "Quoted" and c[0]["t"] == "DoubleQuote" else
                        "‘%s’" if t == "Quoted" else "%s") % stringify(c[1]))
    return "".join(out)


def as_read(value):
    """A header value as Quarto reads it: Markdown, then plain text
    (`\\$1 trillion` in the header is "$1 trillion" on the page)."""
    if not value:
        return ""
    doc = json.loads(B.run_pandoc(str(value), ["-f", "markdown", "-t", "json"]))
    return re.sub(r"\s+", " ", " ".join(stringify([b]) for b in doc["blocks"])).strip()


def article_pieces(qmd_text, meta):
    body = qmd_text.split("---\n", 2)[2] if qmd_text.startswith("---\n") else qmd_text
    # an executed chunk opens with ```{python}, which only Quarto reads as code
    body = CELL.sub(lambda m: m.group(1) + "{.leap-executed}", body)
    doc = json.loads(B.run_pandoc(body, ["-f", "markdown", "-t", "json"]))
    p = Pieces()
    # the abstract printed on the first page: the authors' own, or the journal's
    abstract = meta.get("abstract") or meta.get("editors-abstract")
    if abstract:
        p.blocks(json.loads(B.run_pandoc(str(abstract), ["-f", "markdown", "-t", "json"]))["blocks"])
    p.blocks(doc["blocks"])
    return p


# ---- is it in the PDF? ------------------------------------------------------
class Hay:
    """The text of the PDF, squeezed. What has been matched is crossed out, so
    a phrase the article uses twice must be in the PDF twice: a heading that
    is missing cannot hide behind the same words in the next paragraph."""

    def __init__(self, text):
        self.s = squeeze(text)

    def take(self, piece, after=0):
        """Cross out `piece` where it first stands at or after `after`.
        Returns the place just past it, or 0 when it is not there."""
        i = self.s.find(piece, after)
        if i < 0:
            return 0
        self.s = self.s[:i] + "\0" * len(piece) + self.s[i + len(piece):]
        return i + len(piece)

    def uncovered(self, s):
        """The runs of `s` (squeezed) that are not in the PDF: [(start, end)].
        The text is matched in the longest pieces that can be found, so a
        page break, a float or a footnote in the middle of a paragraph does
        not matter."""
        n, pos, gaps = len(s), 0, []
        piece = MIN_RUN - 2
        while pos < n:
            need = min(piece, n - pos)
            if s[pos:pos + need] in self.s:
                lo, hi = need, n - pos
                while lo < hi:                      # the longest piece from here that is in the PDF
                    mid = (lo + hi + 1) // 2
                    if s[pos:pos + mid] in self.s:
                        lo = mid
                    else:
                        hi = mid - 1
                self.take(s[pos:pos + lo])
                pos += lo
            else:
                if gaps and gaps[-1][1] == pos:
                    gaps[-1][1] = pos + 1
                else:
                    gaps.append([pos, pos + 1])
                pos += 1
        return [(a, b) for a, b in gaps]


def show(original, a, b):
    """The stretch of `original` whose squeezed form is [a, b)."""
    count, start, end = 0, None, None
    for i, ch in enumerate(original):
        if unicodedata.normalize("NFKC", ch).lower().isalnum() or any(
                x.isalnum() for x in unicodedata.normalize("NFKC", ch)):
            k = sum(1 for x in unicodedata.normalize("NFKC", ch).lower() if x.isalnum())
            if start is None and count + k > a:
                start = i
            count += k
            if count >= b:
                end = i + 1
                break
    if start is None:
        return original[:80]
    text = original[max(0, start - 30):(end or len(original)) + 30]
    return re.sub(r"\s+", " ", text).strip()


def check_text(pieces, pdf_text):
    hay, bad, small = Hay(pdf_text), [], []

    def look(seg, what=""):
        s = squeeze(seg)
        if not s:
            return
        if len(s) < MIN_RUN:
            if not hay.take(s):
                bad.append(f"{what}missing: “{seg.strip()}”")
            return
        for a, b in hay.uncovered(s):
            line = f"{what}missing ({b - a} characters): …{show(seg, a, b)}…"
            (bad if b - a >= MIN_RUN else small).append(line)

    # tables first: a row is looked for whole, cells in order, and must not be
    # robbed of a figure by a sentence that happens to quote it. Nor may a
    # row rob a sentence: a short row ("UK", a tick, a cross) is looked for
    # after the row above it, where the table is, before anywhere else, or
    # it would cross out the same word in a paragraph earlier in the article.
    at = 0
    for cells in pieces.rows:
        row = squeeze(" ".join(cells))
        if not row:
            continue
        found = hay.take(row, at) or hay.take(row)
        if found:
            at = found
            continue
        for cell in cells:                            # cells wrapped over lines: one at a time
            s = squeeze(cell)
            if s and len(s) < MIN_RUN:
                found = hay.take(s, at) or hay.take(s)
                if found:
                    at = found
                else:
                    bad.append(f"table cell, missing: “{cell.strip()}”")
            else:
                look(cell, "table cell, ")
    for seg in pieces.text:
        look(seg)
    return bad, small


NUMBER = re.compile(r"[+\-−–]?[\d][\d,.]*%?")


def check_columns(pieces, pdf_text):
    """Two figures side by side in a table row must be two figures in the
    PDF. When the columns of a table are too narrow, they run together and
    print as one ("1,23,4561,34,567"), which the text check cannot see."""
    text = unicodedata.normalize("NFKC", pdf_text).replace("−", "-").replace("–", "-")
    out = []
    for cells in pieces.rows:
        cells = [unicodedata.normalize("NFKC", c).strip().replace("−", "-").replace("–", "-") for c in cells]
        for a, b in zip(cells, cells[1:]):
            if NUMBER.fullmatch(a) and NUMBER.fullmatch(b) and (a + b) in text \
                    and not re.search(re.escape(a) + r"\s+" + re.escape(b), text):
                out.append(f"table columns run together: “{a}” and “{b}” are printed as “{a + b}”")
    return out[:5]


def check_symbols(pieces, pdf_text):
    want = {}
    for seg in pieces.text + [c for r in pieces.rows for c in r]:
        for ch in seg:
            if unicodedata.category(ch) in ("Sc", "Sm", "So") and ch not in "$+<>=|~^":
                want[ch] = want.get(ch, 0) + 1
    out = []
    for ch, n in sorted(want.items()):
        # the heavy tick and cross are printed as the plain ones (preamble.tex)
        got = pdf_text.count(ch) + pdf_text.count({"✔": "✓", "✖": "✗", "✘": "✗"}.get(ch, "\0"))
        if got < n:
            out.append(f"the sign {ch} (U+{ord(ch):04X}) is in the article {n} time(s) and in the PDF {got}")
    return out


# ---- the citation -----------------------------------------------------------
def unwrap(lines, stop):
    """Lines of the PDF back into one string. Hyphenation is off in the
    citation, so a hyphen at a line end is the word's own; an address broken
    across lines has no space in it."""
    acc = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if not acc:
            acc = line
        elif acc.endswith("-") or re.search(r"https?:(//\S*)?$", acc):
            acc += line
        else:
            acc += " " + line
        if acc.endswith(stop) or len(acc) > 2000:
            break
    return acc


def check_citation(first_page, meta, people, url, rel):
    want = CC.expected(meta, people, url)
    m = re.search(r"(?m)^Cite as:\s*", first_page)
    if not m:
        return ["no “Cite as” on the first page"]
    got = unicodedata.normalize("NFC", unwrap(first_page[m.end():].split("\n"), url + "."))
    out = []
    t0, t1 = want.index("“"), want.rindex("”")
    if "“" not in got or "”" not in got:
        return [f"citation differs\n      pdf:  {got[:300]}\n      want: {want}"]
    g0, g1 = got.index("“"), got.rindex("”")
    if got[:g0] != want[:t0] or got[g1:] != want[t1:]:
        out.append(f"citation differs\n      pdf:  {got}\n      want: {want}")
    elif CC.loose(got[g0:g1]) != CC.loose(re.sub(r"\*([^*]+)\*", r"\1", want[t0:t1])):
        out.append(f"title differs in the citation\n      pdf:  {got[g0:g1]}\n      want: {want[t0:t1]}")
    page = ROOT / "_site" / rel / "index.html"
    if page.exists():
        m = re.search(r'<div[^>]*class="[^"]*quarto-appendix-citeas[^"]*"[^>]*>(.*?)</div>',
                      page.read_text(encoding="utf-8"), re.S)
        if m:
            web = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))).strip()
            if unicodedata.normalize("NFC", web) != got:
                out.append(f"citation is not the one on the web page\n      pdf:  {got}\n      web:  {web}")
    return out


# ---- the table of contents ---------------------------------------------------
def check_numbers(rel, pdf_text):
    """Tables and figures: a caption of the web page stands here under the same number.
    A caption worded differently for paper (a still in place of an animation) is let be."""
    page = ROOT / "_site" / rel / "index.html"
    if not page.exists():
        return []
    def bare(s):
        return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKD", s)).lower()
    pdf, out = bare(pdf_text), []
    for cap in re.findall(r"<figcaption[^>]*quarto-float-caption[^>]*>(.*?)</figcaption>",
                          page.read_text(encoding="utf-8"), re.S):
        said = " ".join(html.unescape(re.sub(r"<[^>]+>", "", cap)).split())
        m = re.match(r"(Table|Figure) (\d+): (.+)", said)
        if m and bare(m.group(3))[:30] in pdf and bare(said)[:len(bare(m.group(1) + m.group(2))) + 30] not in pdf:
            out.append(f"{m.group(1)} {m.group(2)} on the web page has another number here: {said[:90]}")
    return out


def check_contents(raw):
    """Where the PDF has a table of contents, each entry's page number is the
    page its heading is on. (LaTeX writes the numbers one run late: a build
    that stopped a run short prints the numbers of a layout that has moved.)"""
    pages = raw.split("\f")
    at = next((i for i, p in enumerate(pages[:2]) if re.search(r"(?m)^Contents\s*$", p)), None)
    if at is None:
        return []
    lines = pages[at].split("Contents", 1)[1].split("\n")
    out, held = [], ""
    for line in lines:
        line = re.sub(r"(\.\s*){3,}", " ", line).strip()
        if not line:
            continue
        m = re.match(r"^(?:\d+(?:\.\d+)*\s+)?(.+?)\s+(\d{1,3})$", (held + " " + line).strip())
        if not m:
            held = (held + " " + line).strip() if len(held) < 200 else ""
            continue
        held = ""
        title, n = squeeze(m.group(1)), int(m.group(2))
        if len(title) < 6 or n < 1 or n > len(pages):
            continue
        if title in squeeze(pages[n - 1]):
            continue
        elsewhere = [i + 1 for i, p in enumerate(pages) if i != at and title in squeeze(p)]
        if elsewhere:
            out.append(f"the contents put “{m.group(1)}” on page {n}; it is on page {elsewhere[0]}")
    return out


# ---- the page: nothing outside the text block --------------------------------
def check_margins(pdf):
    try:
        from PIL import Image
    except ImportError:
        return ["margins not checked: Pillow is not installed"], 0
    out = []
    with tempfile.TemporaryDirectory() as d:
        dpi = 72
        rc, _, err = run([tool("pdftoppm"), "-r", str(dpi), "-gray", str(pdf), str(Path(d) / "p")])
        if rc:
            return [f"could not draw the pages: {err.strip()[:200]}"], 0
        pages = sorted(Path(d).glob("p*.pgm"))
        px = dpi / 25.4
        for n, f in enumerate(pages, 1):
            with Image.open(f) as im:
                if im.width > im.height:       # a page turned sideways for a wide table
                    im = im.rotate(90, expand=True)
                w, h = im.size
                if abs(w - PAGE_W * px) > 3 or abs(h - PAGE_H * px) > 3:
                    out.append(f"page {n} is not A4 ({w} x {h} points)")
                    continue
                dark = im.point(lambda v: 255 if v < 200 else 0)
                bands = {
                    "left margin": (0, 0, int((COLUMN_LEFT - SLACK) * px), h),
                    "right margin": (int((COLUMN_RIGHT + SLACK) * px) + 1, 0, w, h),
                    "top margin": (0, 0, w, int(HEAD_TOP * px)),
                    "bottom margin": (0, int(FOOT_BOTTOM * px), w, h),
                    # between the last line and the page number: text that
                    # has run off the foot of the page lands here
                    "space above the page number": (0, int((TEXT_BOTTOM + 2.5) * px) + 1, w, int(FOLIO_TOP * px)),
                }
                for name, box in bands.items():
                    hit = dark.crop(box).getbbox()
                    if hit:
                        out.append(f"page {n}: something is printed in the {name}")
                # a page that is not the last and is all but empty: a page break gone wrong
                body = dark.crop((0, int(TEXT_TOP * px), w, int((TEXT_BOTTOM - 1) * px))).getbbox()
                if n < len(pages) and (body is None or body[3] < 0.2 * (TEXT_BOTTOM - 1 - TEXT_TOP) * px):
                    out.append(f"page {n} is almost empty: a page break has gone wrong")
    return out, len(pages)


# ---- the XMP packet ----------------------------------------------------------
def check_xmp(xmp, title, names, subject, kw, date, url):
    """The second place a PDF describes itself, and the one newer readers use."""
    out = []

    def entries(tag):
        m = re.search(rf"<{tag}\b[^>]*>(.*?)</{tag}>", xmp, re.S)
        if not m:
            return None
        items = re.findall(r"<rdf:li\b[^>]*>(.*?)</rdf:li>", m.group(1), re.S)
        return [html.unescape(x) for x in (items or [m.group(1)])]

    def want(tag, what, expected):
        got = entries(tag)
        if got is None:
            out.append(f"the XMP metadata has no {what} ({tag})")
        elif [fold(x) for x in got] != [fold(x) for x in expected]:
            out.append(f"the XMP metadata's {what} ({tag}) differs\n      pdf:  {got}\n      want: {expected}")

    want("dc:title", "title", [title])
    want("dc:creator", "authors", names)
    if subject:
        want("dc:description", "abstract", [subject])
    keys = [as_read(k) for k in (kw if isinstance(kw, list) else [kw])]
    if keys:
        want("dc:subject", "keywords", keys)
    if re.fullmatch(r"\d{4}-\d\d-\d\d", date):
        want("dc:date", "date of publication", [date])
    want("dc:publisher", "publisher", [CC.JOURNAL])
    want("prism:publicationName", "publication", [CC.JOURNAL])
    want("dc:language", "language", ["en-IN"])
    want("dc:identifier", "address", [url])
    want("prism:url", "address", [url])
    return out


# ---- one article ------------------------------------------------------------
def check(folder, reg):
    rel = folder.relative_to(ROOT).as_posix()
    pdf = ROOT / "_site" / rel / "index.pdf"
    bad, small = [], []
    if not pdf.is_file():
        return rel, ["no PDF: build it (scripts/build-pdfs.py), then check again"], [], "", ""
    size = pdf.stat().st_size
    rc, info_out, err = run([tool("pdfinfo"), "-enc", "UTF-8", str(pdf)])
    if rc:
        return rel, [f"the PDF does not open: {err.strip()[:200]}"], [], "", ""
    info = dict(re.findall(r"(?m)^([A-Za-z ]+):[ \t]*(.*)$", info_out))
    pages = info.get("Pages", "?")
    if size > MAX_BYTES:
        bad.append(f"{size / 1e6:.2f} MB: over the 5 MB limit")

    # fonts
    _, fonts, _ = run([tool("pdffonts"), str(pdf)])
    rows = fonts.splitlines()[2:]
    if not rows:
        bad.append("no fonts: the text is not text")
    for line in rows:
        f = line.split()
        if len(f) >= 6 and f[-5] != "yes":
            bad.append(f"font not embedded: {f[0]}")
        if "Type 3" in line:
            bad.append(f"a Type 3 font, which Google Scholar asks publishers to avoid: {f[0]} "
                       "(a chart drawn by matplotlib needs pdf.fonttype 42: theme/charts/leaptheme.py sets it)")

    # the article
    text = (folder / "index.qmd").read_text(encoding="utf-8")
    meta = yaml.safe_load(text.split("---\n", 2)[1])
    names = [CC.name_of(a) for a in meta.get("author") or []]
    people = [CC.entry_for(n, reg) or ({"literal": n}) for n in names]

    # the header: every label in the PDF and on the web page is made from it,
    # so a field missing here is a label missing everywhere
    gone = []
    if not as_read(meta.get("title")):
        gone.append("the header has no title")
    if not names:
        gone.append("the header has no author")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(meta.get("date") or "")[:10]):
        gone.append("the header has no date written as YYYY-MM-DD")
    if gone:     # without these there is no citation to compose and nothing to compare
        return rel, bad + gone + ["the rest of the check needs the title, an author and the date: "
                                  "fill them in, build the PDF again, check again"], [], "", ""
    if not (meta.get("abstract") or meta.get("editors-abstract")):
        bad.append("the header has no abstract: the authors' own (abstract:) or the journal's "
                   "(editors-abstract:, prompts/abstracts/README.md)")
    if not (meta.get("keywords") or meta.get("categories")):
        small.append("the header has no topics (categories:), so the PDF carries no keywords")
    url = f"{CC.SITE}/{rel}/"

    # metadata
    def same(key, want):
        got = info.get(key, "")
        if fold(got) != fold(want):
            bad.append(f"{key} differs\n      pdf:  {got}\n      want: {fold(want)}")
    title = as_read(meta.get("title", ""))
    same("Title", title)
    same("Author", ", ".join(names))
    subject = (as_read(meta.get("abstract")) or as_read(meta.get("editors-abstract"))
               or as_read(meta.get("description")))
    same("Subject", subject)
    kw = meta.get("keywords") or meta.get("categories") or []
    same("Keywords", ", ".join(as_read(k) for k in (kw if isinstance(kw, list) else [kw])))
    if CC.JOURNAL not in info.get("Creator", ""):
        bad.append(f"Creator does not name {CC.JOURNAL}: {info.get('Creator', '')}")
    _, xmp, _ = run([tool("pdfinfo"), "-meta", str(pdf)])
    bad += check_xmp(xmp, title, names, subject, kw, str(meta.get("date") or "")[:10], url)

    # first page: title, then authors, before anything else
    _, first, _ = run([tool("pdftotext"), "-f", "1", "-l", "1", "-raw", "-enc", "UTF-8", str(pdf), "-"])
    head = nospace(first)
    t, authors = nospace(title + as_read(meta.get("subtitle"))), nospace(" ".join(names))
    if not head.startswith(t):
        bad.append(f"the first page does not begin with the title: it begins “{fold(first)[:80]}”")
    elif not head[len(t):].startswith(authors):
        bad.append("the authors do not follow the title directly: after it comes "
                   f"“{fold(first)[len(fold(title + as_read(meta.get('subtitle')))):][:80].strip()}”")
    if CC.JOURNAL not in fold(first):
        bad.append(f"the first page does not name {CC.JOURNAL}")
    if url not in nospace(first):
        bad.append("the first page does not give the article's address")
    bad += check_citation(first, meta, people, url, rel)
    if (meta.get("abstract") or meta.get("editors-abstract")) and not re.search(r"(?m)^Abstract\s*$", first):
        bad.append("the article has an abstract and the first page has no “Abstract”")
    if re.search(r"(?m)^Keywords:", first):
        bad.append("the first page prints a “Keywords” line: the topics belong in the metadata only")

    # the whole text
    _, raw, _ = run([tool("pdftotext"), "-raw", "-enc", "UTF-8", str(pdf), "-"])
    if REFS.search(text) or meta.get("bibliography"):
        # (pdftotext ends a page with a form feed, not a new line)
        if not re.search(r"(?m)^\s*References\s*$", raw.replace("\f", "\n")):
            bad.append("the reference list is not headed “References”")
    odd = sorted({c for c in raw if c == "\ufffd" or "\ue000" <= c <= "\uf8ff"})
    if odd:
        bad.append("the text taken out of the PDF has characters that stand for nothing: "
                   + " ".join(f"U+{ord(c):04X}" for c in odd[:8]))
    pieces = article_pieces(text, meta)
    b, s = check_text(pieces, raw)
    bad += b
    small += s
    bad += check_symbols(pieces, raw)
    bad += check_columns(pieces, raw)
    bad += check_contents(raw)
    bad += check_numbers(rel, raw)
    m, _ = check_margins(pdf)
    bad += m
    note = f"{pieces.skipped_code} code chunk(s) not printed" if pieces.skipped_code else ""
    return rel, bad, small, f"{pages:>3} pages  {size / 1e6:5.2f} MB", note


def main():
    args = sys.argv[1:]
    folders = []
    if "--batch" in args:
        n = args[args.index("--batch") + 1]
        rows = B.read_tracker()
        folders = [ROOT / r["new_path"] for r in rows.values() if r["batch"] == n and r["new_path"]]
        if not folders:
            raise SystemExit(f"no articles in batch {n}")
    elif args:
        for a in args:
            f = (ROOT / a.rstrip("/")).resolve()
            folders.append(f.parent if f.name == "index.qmd" else f)
    else:
        folders = [q.parent for q in (ROOT / "posts").glob("*/*/*/index.qmd")]
    reg = yaml.safe_load(B.REGISTRY.read_text())["authors"]
    failed = 0
    rows = B.read_tracker()                           # the sheet: its pdf_checked column is ticked here
    by_path = {r["new_path"]: r for r in rows.values() if r.get("new_path")}
    for folder in sorted(folders):
        if not (folder / "index.qmd").is_file():
            print(f"FAIL  {folder}: no index.qmd")
            failed += 1
            continue
        rel, bad, small, facts, note = check(folder, reg)
        print(f"{'FAIL' if bad else 'ok  '}  {rel}  {facts}" + (f"  ({note})" if note else "")
              + (f"  [{len(small)} to look at]" if small else ""))
        for x in bad:
            print("      " + x)
        for x in small:
            print("      look: " + x)
        failed += bool(bad)
        if rel in by_path:
            by_path[rel]["pdf_checked"] = "no" if bad else "yes"
    if rows:
        B.write_tracker(sorted(rows.values(), key=lambda r: int(r["n"])))
    print(f"\n{len(folders) - failed} of {len(folders)} PDFs pass" + (f"; {failed} fail" if failed else ""))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
