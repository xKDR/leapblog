"""Shared by make-audio.py and add-audio.py: which words of an article are read
aloud, in what order, and the record of its recordings. AUDIO.md is the guide.
"""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import date

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"
PAUSE = {"heading": .9, "text": .55}                      # seconds of silence after each
SKIP = {"posts/2026/12/platform-capabilities-demonstration"}   # a demonstration, not an article
LISTS = re.compile(r"^(references?|bibliography|works cited|citations?|end ?notes|footnotes)\W*$", re.I)


# ---- from the article to the words that are read --------------------------

def words(inlines):
    out = ""
    for x in inlines:
        t, c = x["t"], x.get("c")
        if t == "Str":
            out += c
        elif t in ("Space", "SoftBreak", "LineBreak"):
            out += " "
        elif t in ("Emph", "Strong", "Underline", "SmallCaps", "Superscript", "Subscript"):
            out += words(c)
        elif t in ("Quoted", "Link", "Span"):
            out += words(c[1])
        elif t == "Code":
            out += c[1]
        elif t == "Math":
            out += "the formula shown in the article" if len(c[1]) > 12 else re.sub(r"[\\${}]", "", c[1])
        elif t == "Cite":
            kind = c[0][0]["citationId"].split("-")[0]
            out += {"fig": "the figure", "tbl": "the table", "sec": "the section"}.get(kind, "")
        # footnotes, pictures, crossed-out words and raw HTML are not read
    return out


def blocks(bs):
    """(kind, words) for each paragraph worth hearing, in order."""
    in_list = False                                       # inside the references
    for b in bs:
        t, c = b["t"], b.get("c")
        if t == "Header":
            s = words(c[2]).strip()
            in_list = bool(LISTS.match(s))
            if s and not in_list:
                yield "heading", s
            continue
        if t == "Div":
            (ident, classes, keys), inner = c
            keys = dict(keys)
            if ident == "refs" or "content-hidden" in classes or "quarto-figure" in classes:
                continue
            if "content-visible" in classes and ("unless-format" in keys or keys.get("when-format", "html") != "html"):
                continue
            if not in_list or "leap-author-note" in classes:
                yield from blocks(inner)
            continue
        if in_list:
            continue
        if t in ("Para", "Plain"):
            s = words(c).strip()
            if [x["t"] for x in c] == ["Math"]:
                yield "text", "There is a formula here. Please see the article."
            elif LISTS.match(s):                            # "References" set in bold, not as a heading
                in_list = True
            elif re.search(r"\w", s):
                yield ("heading" if len(c) == 1 and c[0]["t"] == "Strong" else "text"), s
        elif t == "BulletList":
            for item in c:
                yield from blocks(item)
        elif t == "OrderedList":
            for item in c[1]:
                yield from blocks(item)
        elif t == "BlockQuote":
            yield from blocks(c)
        elif t == "LineBlock":
            yield "text", ", ".join(words(line) for line in c)
        elif t == "Table":
            yield "text", "There is a table here. Please see the article."


def sayings():
    d = yaml.safe_load((AUDIO / "pronunciation.yml").read_text())
    say = {}
    for group in d.values():
        for word, sound in (group or {}).items():
            say[word] = sound
            if not word.endswith("s"):
                say[word + "'s"] = sound + ("s" if sound[-1] in "ptkfθ" else "ɪz" if sound[-1] in "szʃʧʤ" else "z")
    pattern = "|".join(re.escape(w) for w in sorted(say, key=len, reverse=True))
    return say, re.compile(rf"(?<![\w\[])({pattern})(?![\w\]])")


def spoken(s, say):
    """Written English to spoken English: money, ranges, dashes, hard words."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u00a0", " ").replace("[", "(").replace("]", ")")
    s = re.sub(r"\{\{<.*?>\}\}|https?://\S+", "", s)
    big = r"( lakh crores?| lakhs?| crores?| trillion| billion| million| bn| mn|B)?"
    full = {"B": " billion", " bn": " billion", " mn": " million", " lakhs": " lakh", " crores": " crore", " lakh crores": " lakh crore"}
    money = lambda unit: lambda m: m[1] + (full.get(m[2], m[2]) if m[2] else "") + " " + unit
    s = re.sub(r"(?:\bRs\.?|\bINR|₹)\s?(\d[\d,]*(?:\.\d+)?)(?!\d)" + big + r"(?: rupees)?\b", money("rupees"), s)
    s = re.sub(r"(?:\bUS\s?|\bUSD\s?)?\$\s?(\d[\d,]*(?:\.\d+)?)(?!\d)" + big + r"\b", money("dollars"), s)
    s = re.sub(r"\bRs\b\.?|₹", "rupees", s)
    s = s.replace("`", "'").replace("\\", "").replace(" = ", " equals ")
    s = re.sub(r"[*~^|]", " ", s)
    s = re.sub(r"#(?=\d)", "number ", s).replace("#", "")
    s = re.sub(r"(?<=\w)–(?=[A-Za-z])", "-", s)
    s = re.sub(r"\b((?:19|20)\d\d)\s?[-–]\s?((?:19|20)\d\d)\b", r"\1 to \2", s)
    s = re.sub(r"\b(20)(\d\d)\s[-–]\s(\d\d)\b(?![%\d])", r"\1\2 to 20\3", s)
    s = re.sub(r"(\d%?)\s?[-–]\s?(\d[\d.,]*%)", r"\1 to \2", s)
    s = re.sub(r"(\d)–(\d)", r"\1 to \2", s)
    s = re.sub(r"between (\d[\d.,]*%?) to (\d)", r"between \1 and \2", s)
    s = re.sub(r"\s*—\s*|\s+[-–]+\s+", ", ", s)
    s = re.sub(r"\be\.g\.,?", "for example,", s)
    s = re.sub(r"\bi\.e\.,?", "that is,", s)
    s = re.sub(r"\bet al\b\.?", "and others", s)
    s = re.sub(r"\s*\((?:see )?the (?:figure|table|section)\)|\s*\(\s*\)", "", s)
    words_, pattern = say
    s = pattern.sub(lambda m: f"[{m[1]}](/{words_[m[1]]}/)", s)
    s = re.sub(r"\s+([,.;:?!])", r"\1", " ".join(s.split())).rstrip(":;,")
    return s if s.endswith((".", "?", "!")) else s + "."


def pieces(text, size=220):
    """A paragraph in lengths of two or three sentences: what Kokoro reads best."""
    out = [""]
    for sentence in re.split(r"(?<=[.?!]) (?=[A-Z\[(\d\"])", text):
        if out[-1] and len(out[-1]) + len(sentence) > size:
            out.append("")
        out[-1] = (out[-1] + " " + sentence).strip()
    return out


def header(meta):
    val = lambda m: m["c"] if isinstance(m["c"], str) else words(m["c"])
    people = []
    for a in meta["author"]["c"] if meta["author"]["t"] == "MetaList" else [meta["author"]]:
        n = a["c"].get("name", a) if a["t"] == "MetaMap" else a
        if n["t"] == "MetaMap":
            n = n["c"]
            people.append(val(n["literal"]) if "literal" in n else f"{val(n['given'])} {val(n['family'])}" if "given" in n else val(n["family"]))
        else:
            people.append(val(n))
    d = date.fromisoformat(val(meta["date"])[:10])
    names = people[0] if len(people) == 1 else ", ".join(people[:-1]) + " and " + people[-1]
    return val(meta["title"]), f"By {names}. Published in The Leap Journal on {d.day} {d:%B %Y}. Narrated by a computer-generated voice."


def script(folder, say):
    """(title, [(kind, words as they are to be said)])"""
    with tempfile.TemporaryDirectory() as tmp:            # through a file: a long article is cut short in a pipe
        js = pathlib.Path(tmp) / "article.json"
        r = subprocess.run(["quarto", "pandoc", str(ROOT / folder / "index.qmd"), "-f", "markdown", "-t", "json", "-o", str(js)],
                           capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"{folder}: pandoc could not read it\n{r.stderr}")
        doc = json.loads(js.read_text())
    title, byline = header(doc["meta"])
    parts = [("heading", title), ("text", byline), *blocks(doc["blocks"])]
    out = []
    for kind, s in parts:
        s = spoken(s, say)
        if re.search(r"\w", s) and not (out and s == out[-1][1]):
            out.append((kind, s))
    return title, out


def plain(text):
    """Spoken text without the marks that say how a word sounds."""
    return re.sub(r"\[([^\]]+)\]\(/.*?/\)", r"\1", text)


def stamp(parts):
    """Changes when a recording would sound different."""
    return hashlib.sha256(json.dumps([parts, PAUSE]).encode()).hexdigest()[:16]


def words_stamp(parts):
    """Changes only when the words do: a recording that fails this no longer matches the page."""
    return hashlib.sha256(json.dumps([plain(t) for _, t in parts]).encode()).hexdigest()[:16]


def notes(folder):
    """The committed record of an article's recordings, or an empty one."""
    p = AUDIO / f"{folder}.json"
    return json.loads(p.read_text()) if p.exists() else {}


def articles():
    """Every published article, newest first."""
    found = []
    for q in (ROOT / "posts").glob("*/*/*/index.qmd"):
        folder = q.parent.relative_to(ROOT).as_posix()
        meta = yaml.safe_load(q.read_text().split("\n---", 1)[0].lstrip("-"))
        if folder not in SKIP and not meta.get("draft"):
            found.append((str(meta["date"])[:10], folder))
    return [f for _, f in sorted(found, reverse=True)]
