#!/usr/bin/env python3
"""Check the abstracts at the top of the articles.

  .venv/bin/python scripts/check-abstracts.py            every article
  .venv/bin/python scripts/check-abstracts.py --list     print each abstract with its word count

An article has `abstract:` (its authors' own words) or `editors-abstract:`
(written by the journal with prompts/abstracts/article-to-abstract.md).
The authors' own is only counted. The journal's must pass:

  length    under 100 words
  voice     no "we", "our", "I"; no "this article / post / blog"
  words     none of the words the journal asks authors to avoid
  marks     no question or exclamation mark, semicolon, or dash used as a bracket
  numbers   every number in the abstract is also in the article

Reads only. Exit status 1 if anything fails.
"""
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIMIT = 100
AVOID = ("novel", "rigorous", "rigorously", "comprehensive", "comprehensively", "robust", "crucial",
         "critical", "critically", "key", "important", "importantly", "interesting", "interestingly",
         "unique", "uniquely", "contribution", "contributions", "exercise", "landscape", "delve",
         "delves", "highlight", "highlights", "underscore", "underscores", "in-depth", "utilise",
         "utilises", "leverage", "leverages", "demonstrates", "approximately", "notably", "very")
VOICE = (r"\bwe\b", r"\bour\b", r"\bI\b", r"\bthis (article|post|blog|essay|paper|piece)\b", r"\bthe blog\b")


def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,/%-]*", text)


def numbers(text):
    """Numbers as written, without thousands commas: '1,200' and '1200' are the same number."""
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", text)
    return {n.replace(",", "").rstrip(".") for n in found}


def main():
    show = "--list" in sys.argv
    bad = total = own = ours = none = 0
    for qmd in sorted(ROOT.glob("posts/*/*/*/index.qmd")):
        text = qmd.read_text(encoding="utf-8")
        try:
            _, front, body = text.split("---\n", 2)
            meta = yaml.safe_load(front) or {}
        except Exception as e:                                   # noqa: BLE001
            print(f"ERROR  {qmd.relative_to(ROOT)}: front matter does not parse ({e})")
            bad += 1
            continue
        total += 1
        rel = qmd.parent.relative_to(ROOT)
        theirs, mine = meta.get("abstract"), meta.get("editors-abstract")
        if theirs:
            own += 1
            if show:
                print(f"\n{rel}  [authors' own, {len(words(str(theirs)))} words]\n  {' '.join(str(theirs).split())}")
            if mine:
                print(f"ERROR  {rel}: has both abstract and editors-abstract; delete the editors' one")
                bad += 1
            continue
        if not mine:
            none += 1
            print(f"ERROR  {rel}: no abstract")
            bad += 1
            continue
        ours += 1
        a = " ".join(str(mine).split())
        n = len(words(a))
        faults = []
        if n >= LIMIT:
            faults.append(f"{n} words (limit: under {LIMIT})")
        for pat in VOICE:
            m = re.search(pat, a) if pat == r"\bI\b" else re.search(pat, a, re.I)
            if m:
                faults.append(f"voice: “{m.group(0)}”")
        low = re.findall(r"[a-z-]+", a.lower())
        hit = sorted({w for w in low if w in AVOID})
        if hit:
            faults.append("words to avoid: " + ", ".join(hit))
        for mark, name in (("?", "question mark"), ("!", "exclamation mark"), (";", "semicolon"),
                           ("—", "dash"), (" – ", "dash"), (" - ", "dash")):
            if mark in a:
                faults.append(name)
        missing = sorted(numbers(a) - numbers(body) - numbers(str(meta.get("title", ""))))
        if missing:
            faults.append("numbers not in the article: " + ", ".join(missing))
        if show:
            print(f"\n{rel}  [{n} words]\n  {a}")
        for f in faults:
            print(f"ERROR  {rel}: {f}")
        bad += len(faults)
    print(f"\n{total} articles: {own} with the authors' own abstract, {ours} with the journal's, {none} with none. "
          f"{bad} error(s).")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
