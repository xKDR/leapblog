#!/usr/bin/env python3
"""Check the abstracts at the top of the articles, and each `description`.

  .venv/bin/python scripts/check-abstracts.py            every article
  .venv/bin/python scripts/check-abstracts.py --list     print each abstract with its word count

An article has `abstract:` (its authors' own words) or `editors-abstract:`
(written by the journal with prompts/abstracts/article-to-abstract.md).
The authors' own must be 100 words or less (a longer one is cut by the
journal, and the published text kept in `abstract-as-published`). The
journal's must pass:

  length    100 words or less
  voice     written as the author: "we" only if the article says "we",
            "I" only if it says "I"; never "the author", "the reviewer",
            "this article / post / blog"; no passive account of the work
            ("data were used")
  words     none of the words the journal asks authors to avoid
  marks     no em dash or en dash; no question or exclamation mark,
            semicolon or bracket
  numbers   every number in the abstract is also in the article

It also points (LOOK, not an error) at an abstract with more than three
numbers: the prompt asks for the one figure that carries the answer, two at
most, so a longer string of them is usually detail that should go.

Every article also has a `description`, the two-line summary shown under its
title in lists and search results (prompts/abstracts/article-to-summary.md).
It must pass:

  length    140 to 200 characters
  marks     ends with a full stop; no em dash or en dash
  words     never "this article", "this paper" or "the author(s)", nor a word
            the journal asks authors to avoid ("key", "crucial", "robust"...)
  own       not the article's first sentence
  numbers   one at most, and it is also in the article: the summary gives the
            gist, and a figure without its setting tells a reader nothing

and it gets a LOOK for each adverb in -ly.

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
VOICE = (r"\bthe authors?\b", r"\bthe reviewer\b", r"\b(?:this|the) (article|post|blog|essay|piece)\b",
         r"\bthis paper\b")
WE = r"\b(?:[Ww]e|[Oo]ur)\b"
I = r"\bI (?=[a-z])"
PASSIVE = (r"\b(?:was|were|is|are) (?:used|examined|analysed|studied|tested|reviewed|compared|collected|"
           r"grouped|assessed|measured|surveyed|scored|coded|classified)\b")
MANY = 3
SHORT, LONG = 140, 200          # characters in a `description`
NOT_IN_SUMMARY = (r"\bthis (?:article|paper|study|post|essay)\b", r"\bthe authors?\b", r"\bthe study\b")
NOT_ADVERBS = {"only", "supply", "family", "apply", "reply", "early", "rely", "july", "italy", "daily",
               "monthly", "yearly", "comply", "imply", "multiply", "monopoly", "assembly", "elderly", "fly"}


def words(text):
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’.,/%-]*", text)


def numbers(text):
    """Numbers as written, without thousands commas: '1,200' and '1200' are the same number."""
    found = re.findall(r"\d[\d,]*(?:\.\d+)?", text)
    return {n.replace(",", "").rstrip(".") for n in found}


def first_sentence(body):
    """The first sentence of the first paragraph of prose, markdown taken off."""
    body = re.sub(r"<!--.*?-->|^(```|~~~).*?^\1[^\n]*$", "", body, flags=re.S | re.M)
    for block in re.split(r"\n\s*\n", body):
        block = "\n".join(l for l in block.splitlines() if not l.lstrip().startswith(":::")).strip()
        if not block or block.startswith(("#", "<", "!", "|", ">", "{", "[^", "$$")):
            continue
        block = re.sub(r"\[\^[^\]]*\]", "", block)                       # footnote marks
        block = re.sub(r"\[([^\]]*)\](?:\([^)]*\)|\{[^}]*\})", r"\1", block)   # links and spans
        return re.split(r"(?<=[.?!])[\"”’)]*\s+(?=[\"“(]?[A-Z])", " ".join(block.split()))[0]
    return ""


def bare(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def summary_faults(meta, body):
    """What is wrong with an article's `description`, and the adverbs in it."""
    d = " ".join(str(meta.get("description") or "").split())
    if not d:
        return ["no description"], []
    faults = []
    if not SHORT <= len(d) <= LONG:
        faults.append(f"{len(d)} characters (wanted: {SHORT} to {LONG})")
    if not d.endswith("."):
        faults.append("does not end in a full stop")
    for mark, name in (("—", "em dash"), ("–", "en dash")):
        if mark in d:
            faults.append(name)
    for pat in NOT_IN_SUMMARY:
        m = re.search(pat, d, re.I)
        if m:
            faults.append(f"voice: “{m.group(0)}”")
    avoid = sorted({w.lower() for w in words(d)} & set(AVOID))
    if avoid:
        faults.append("words to avoid: " + ", ".join(avoid))
    if bare(d) == bare(first_sentence(body)):
        faults.append("is the article's first sentence")
    article = " ".join([body] + [str(meta.get(k) or "") for k in ("title", "abstract", "abstract-as-published")])
    missing = sorted(numbers(d) - numbers(article))
    if missing:
        faults.append("numbers not in the article: " + ", ".join(missing))
    figures = re.findall(r"\d[\d,]*(?:\.\d+)?", d)
    if len(figures) > 1:
        faults.append(f"{len(figures)} numbers (one at most): " + ", ".join(figures))
    return faults, sorted({w for w in re.findall(r"\b[A-Za-z]+ly\b", d) if w.lower() not in NOT_ADVERBS})


def main():
    show = "--list" in sys.argv
    bad = total = own = ours = none = look = 0
    d_bad = d_fail = d_look = 0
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
        faults, adverbs = summary_faults(meta, body)
        for f in faults:
            print(f"ERROR  {rel}: description: {f}")
        d_bad += len(faults)
        d_fail += bool(faults)
        if adverbs:
            d_look += 1
            print(f"LOOK   {rel}: description: does it need “{'”, “'.join(adverbs)}”?")
        theirs, mine = meta.get("abstract"), meta.get("editors-abstract")
        if theirs:
            own += 1
            if show:
                print(f"\n{rel}  [authors' own, {len(words(str(theirs)))} words]\n  {' '.join(str(theirs).split())}")
            if len(words(str(theirs))) > LIMIT:
                print(f"ERROR  {rel}: the authors' abstract is {len(words(str(theirs)))} words (limit: {LIMIT}); "
                      f"cut it and keep the published text in abstract-as-published")
                bad += 1
            if "—" in str(theirs):
                look += 1
                print(f"LOOK   {rel}: an em dash in the authors' own abstract")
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
        if n > LIMIT:
            faults.append(f"{n} words (limit: {LIMIT})")
        for pat in VOICE:
            m = re.search(pat, a, re.I)
            if m:
                faults.append(f"voice: “{m.group(0)}”")
        if re.search(WE, a) and not re.search(WE, body):
            faults.append("voice: the abstract says “we” but the article does not")
        if re.search(I, a) and not re.search(I, body):
            faults.append("voice: the abstract says “I” but the article does not")
        m = re.search(PASSIVE, a, re.I)
        if m:
            faults.append(f"passive: “{m.group(0)}”")
        low = re.findall(r"[a-z-]+", a.lower())
        hit = sorted({w for w in low if w in AVOID})
        if hit:
            faults.append("words to avoid: " + ", ".join(hit))
        for mark, name in (("?", "question mark"), ("!", "exclamation mark"), (";", "semicolon"),
                           ("(", "bracket"), ("[", "bracket"),
                           ("—", "em dash"), ("–", "en dash"), (" - ", "dash")):
            if mark in a:
                faults.append(name)
        missing = sorted(numbers(a) - numbers(body) - numbers(str(meta.get("title", ""))))
        if missing:
            faults.append("numbers not in the article: " + ", ".join(missing))
        if show:
            print(f"\n{rel}  [{n} words]\n  {a}")
        for f in faults:
            print(f"ERROR  {rel}: {f}")
        if len(re.findall(r"\d[\d,]*(?:\.\d+)?", a)) > MANY:
            look += 1
            print(f"LOOK   {rel}: {len(re.findall(r'\d[\d,]*(?:\.\d+)?', a))} numbers; does each one carry the answer?")
        bad += len(faults)
    print(f"\n{total} articles: {own} with the authors' own abstract, {ours} with the journal's, {none} with none. "
          f"{bad} error(s), {look} to look at.")
    print(f"Descriptions: {total - d_fail} of {total} pass, {d_fail} fail. {d_bad} error(s), {d_look} to look at.")
    return 1 if bad or d_bad else 0


if __name__ == "__main__":
    sys.exit(main())
