#!/usr/bin/env python3
"""Post-render: connect each article page to its recordings.

An article with a recording (audio/<its path>.json, made by
scripts/make-audio.py) gets two things, which the player reads:

1. Before </body>, for each voice its name, the MP3's address, its length, and
   the second at which each paragraph begins:
       <script type="application/json" id="leap-audio">{"default": "george", "voices": {...}}</script>
2. data-say="N" on each element that is read aloud: N is its place in "starts",
   so the player can show the paragraph being read, or start from one.

A recording is left out, with a warning, when the article's words have changed
since it was made or when its MP3 cannot be found. Any page without a recording
gets nothing, and so shows no player.

Where the MP3s are:
  - LEAP_AUDIO_BASE is set, to the address of the host that keeps them: pages
    link there, and each file is checked to be there, in the right version.
  - not set: the MP3s on this computer are put into _site/audio/.

Idempotent, and safe after a partial render.
"""
import concurrent.futures
import json
import os
import pathlib
import re
import shutil
import sys
import urllib.request
from html.parser import HTMLParser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import audiolib as L

OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
OUT = OUT if OUT.is_absolute() else L.ROOT / OUT
BASE = os.environ.get("LEAP_AUDIO_BASE", "").rstrip("/")
VOICES = {"george": ("George", "Male"), "lily": ("Lily", "Female")}
BLOCK = re.compile(r'<script type="application/json" id="leap-audio">.*?</script>\n?', re.S)
READ = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table", "dt", "dd"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    """The elements of an article page that might be read: (where the tag's name ends, tag, own words)."""

    def __init__(self, text):
        super().__init__()
        self.lines = [0]
        for m in re.finditer("\n", text):
            self.lines.append(m.end())
        self.found, self.open, self.quiet = [], [], 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        item = None
        if self.quiet or tag in ("script", "style", "nav", "footer", "figcaption", "pre") or "footnote-ref" in cls \
                or a.get("id") in ("refs", "footnotes", "quarto-appendix"):
            self.quiet += 1
        elif (tag in READ or "leap-gist-body" in cls) and not any(o[1] and o[1][1] == "table" for o in self.open):
            line, col = self.getpos()
            item = [self.lines[line - 1] + col + 1 + len(tag), "byline" if "leap-authors" in cls else tag, ""]
            self.found.append(item)
        self.open.append((tag, item))

    def handle_endtag(self, tag):
        if tag not in [t for t, _ in self.open]:
            return
        while self.open:
            t, item = self.open.pop()
            if self.quiet:
                self.quiet -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if not self.quiet:
            for _, item in reversed(self.open):
                if item:
                    item[2] += data
                    break


def bag(text):
    """The first words of a text, for comparing: letters and figures only."""
    return set(re.findall(r"[a-z0-9]+", text.lower().replace("\u2019", "").replace("'", ""))[:40])


def mark(text, parts):
    """(the page with data-say on what is read, the parts that were not found on it)"""
    text = re.sub(r' data-say="\d+"', "", text)
    found = Page(text).found
    says = [("table" if t.startswith("There is a table here") else "byline" if i == 1 else "", bag(L.plain(t)))
            for i, (_, t) in enumerate(parts)]
    els = [(tag, bag(words)) for _, tag, words in found]

    def alike(say, el):
        if say[0] or el[0] in ("table", "byline"):        # by its kind, not its words
            return 1.0 if say[0] == el[0] else 0
        if not say[1] or not el[1]:
            return 0
        r = len(say[1] & el[1]) / len(say[1] | el[1])
        return r if r >= .55 else 0

    # the best matching that keeps both in order
    m, n = len(says), len(els)
    best = [[0.0] * (n + 1) for _ in range(m + 1)]
    score = [[alike(s, e) for e in els] for s in says]
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            best[i][j] = max(best[i + 1][j], best[i][j + 1], score[i][j] + best[i + 1][j + 1] if score[i][j] else 0)
    i = j = 0
    at, lost = {}, []
    while i < m:
        if j < n and score[i][j] and best[i][j] == score[i][j] + best[i + 1][j + 1]:
            at[found[j][0]] = i
            i, j = i + 1, j + 1
        elif j < n and best[i][j] == best[i][j + 1]:
            j += 1
        else:
            if parts[i][1] != L.CLOSING:                  # the closing line is only heard
                lost.append(i)
            i += 1
    for pos in sorted(at, reverse=True):
        text = f'{text[:pos]} data-say="{at[pos]}"{text[pos:]}'
    return text, lost


def there(rel, size):
    """Is this MP3 where the page will look for it, and the one the times belong to?"""
    if BASE:
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{BASE}/{rel}", method="HEAD"), timeout=15) as r:
                return int(r.headers.get("Content-Length") or size) == size
        except (OSError, ValueError):
            return False
    src, dst = L.AUDIO / rel, OUT / "audio" / rel
    if not src.exists() or src.stat().st_size != size:
        return False
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    return True


def connect(page):
    """Write one page. Returns (has a recording, warnings)."""
    folder = page.parent.relative_to(OUT).as_posix()
    made = L.notes(folder).get("voices", {})
    old = page.read_text(encoding="utf-8")
    new, voices, warn, first = BLOCK.sub("", old), {}, [], None
    if made:
        parts = L.script(folder, L.sayings())[1]
        now = L.words_stamp(parts)
        for key, (name, kind) in VOICES.items():
            v, rel = made.get(key), f"{folder}-{key}.mp3"
            if not v:
                continue
            if v["words"] != now:
                warn.append(f"{name}: the article has changed since it was recorded")
            elif not there(rel, v["bytes"]):
                warn.append(f"{name}: the MP3 is missing, or is not the latest")
            else:
                voices[key] = {"name": name, "kind": kind, "src": f"{BASE or '/audio'}/{rel}?v={v['stamp']}",
                               "seconds": v["seconds"], "starts": v["starts"]}
    if voices:
        new, lost = mark(new, parts)
        if lost:
            warn.append(f"read aloud but not found on the page: {', '.join(repr(L.plain(parts[i][1])[:50]) for i in lost)}")
        data = json.dumps({"default": next(iter(voices)), "voices": voices}, separators=(",", ":")).replace("<", "\\u003c")
        head, _, tail = new.rpartition("</body>")
        new = f'{head}<script type="application/json" id="leap-audio">{data}</script>\n</body>{tail}'
    else:
        new = re.sub(r' data-say="\d+"', "", new)
    if new != old:
        page.write_text(new, encoding="utf-8")
    return bool(voices), [f"{folder}: {w}" for w in warn]


def main():
    pages = sorted(OUT.glob("posts/*/*/*/index.html"))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        done = list(pool.map(connect, pages))
    for w in (w for _, ws in done for w in ws):
        print(f"add-audio: WARNING {w}", file=sys.stderr)
    print(f"add-audio: {sum(has for has, _ in done)} article page(s) with a recording")


if __name__ == "__main__":
    main()
