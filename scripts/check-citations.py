#!/usr/bin/env python3
"""Check that every article is cited in exact Chicago style (author-date).

    .venv/bin/python scripts/check-citations.py           # check
    .venv/bin/python scripts/check-citations.py --fix     # rewrite author names from the registry

The form (CITATIONS.md has the reasoning and examples):

    Singh, Ashok Pal, Karthik Suresh, and Susan Thomas. 2026. “Better Public
    Procurement for IT in India.” The Leap Journal, October 21, 2026.
    https://blog.theleapjournal.org/posts/2026/10/better-public-procurement-for-it-in/.

Two checks, the second only when the site has been built (_site/):

  source   every `author:` entry names its given and family parts (or is a
           `literal`), exactly as authors/_authors.yml has that person. This
           is what stops "Pal Singh, Ashok".
  page     the citation printed on the built article is, character for
           character, the one this script composes on its own from the
           article's header and the registry. Only the capital letters of the
           title are left to the citation engine (Chicago headline style).

Results go to the `citation_checked` column of migration/tracker.csv for the
articles that came from the old blog. Exit status 1 on any error.
"""
import html
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bloggerlib as B
import yaml

SITE = "https://blog.theleapjournal.org"
JOURNAL = "The Leap Journal"
errors, notes = [], []


def name_of(a):
    n = a.get("name") if isinstance(a, dict) else a
    if isinstance(n, dict):
        return n.get("literal") or f"{n.get('given', '')} {n.get('family', '')}".strip()
    return str(n)


def entry_for(n, reg):
    return reg.get(B.slug(n))


def want_name(e):
    return {"literal": e["literal"]} if "literal" in e else {"given": e["given"], "family": e["family"]}


def cited_authors(people):
    """Chicago reference-list order: the first name inverted, the rest not."""
    out = []
    for i, e in enumerate(people):
        if "literal" in e:
            out.append(e["literal"])
        elif i == 0:
            out.append(f"{e['family']}, {e['given']}")
        else:
            out.append(f"{e['given']} {e['family']}")
    if len(out) == 1:
        return out[0]
    if len(out) == 2 and "literal" in people[0]:
        return f"{out[0]} and {out[1]}"
    return ", ".join(out[:-1]) + ", and " + out[-1]


def expected(meta, people, url):
    d = meta["date"] if isinstance(meta["date"], date) else date.fromisoformat(str(meta["date"]))
    who = cited_authors(people)
    title = str(meta["title"]).strip()
    end = "" if title[-1] in "?!" else "."
    return (f"{who}{'' if who.endswith('.') else '.'} {d.year}. “{title}{end}” "
            f"{JOURNAL}, {d.strftime('%B')} {d.day}, {d.year}. {url}.")


def loose(s):
    """For comparing a title only: capitals and the kind of quote set aside."""
    return re.sub(r"[\"'“”‘’]", "", B.normal(s)).lower()


def plain(v):
    """A YAML value, quoted only when it has to be."""
    return '"%s"' % v.replace('"', '\\"') if re.search(r"[:#\"']|^\W", v) else v


def fix_authors(qmd_path, front, reg):
    """Rewrite the author block from the registry; everything else untouched."""
    m = re.search(r"(?m)^author:\n((?:[ \t]+.*\n)+)", front)
    meta = yaml.safe_load(front)
    lines = ["author:"]
    for a in meta["author"]:
        e = entry_for(name_of(a), reg)
        if e is None:
            return False
        lines.append("  - name:")
        for k, v in want_name(e).items():
            lines.append(f"      {k}: {plain(v)}")
    new = front[:m.start()] + "\n".join(lines) + "\n" + front[m.end():]
    text = qmd_path.read_text(encoding="utf-8")
    qmd_path.write_text(text.replace(front, new, 1), encoding="utf-8")
    return True


def main():
    fix = "--fix" in sys.argv
    reg = yaml.safe_load(B.REGISTRY.read_text())["authors"]
    rows = B.read_tracker()
    by_path = {r["new_path"]: r for r in rows.values() if r["new_path"]}
    built = (B.ROOT / "_site").exists()
    n = ok = 0
    for qmd in sorted((B.ROOT / "posts").glob("*/*/*/index.qmd")):
        rel = str(qmd.parent.relative_to(B.ROOT))
        text = qmd.read_text(encoding="utf-8")
        front = text.split("---\n", 2)[1]
        meta = yaml.safe_load(front)
        n += 1
        bad = []
        people = []
        for a in meta.get("author") or []:
            nm = name_of(a)
            e = entry_for(nm, reg)
            if e is None:
                bad.append(f"author '{nm}' is not in authors/_authors.yml")
                continue
            people.append(e)
            have = a.get("name") if isinstance(a, dict) else a
            if have != want_name(e):
                bad.append(f"author '{nm}' is not written as the registry has it "
                           f"({want_name(e)}); run with --fix")
            if e.get("confirm"):
                notes.append(f"{rel}: {nm}: to confirm: {e['confirm']}")
        if not meta.get("author"):
            bad.append("no author")
        if bad and fix and fix_authors(qmd, front, reg):
            print("fixed   ", rel)
            bad = [b for b in bad if "--fix" not in b]
        url = f"{SITE}/{rel}/"
        if not bad and built:
            page = B.ROOT / "_site" / rel / "index.html"
            if not page.exists():
                bad.append("not built: render the site, then check again")
            else:
                m = re.search(r'<div[^>]*class="[^"]*quarto-appendix-citeas[^"]*"[^>]*>(.*?)</div>',
                              page.read_text(encoding="utf-8"), re.S)
                got = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))).strip() if m else ""
                want = expected(meta, people, url)
                t0, t1 = want.index("“"), want.rindex("”")
                g0, g1 = (got.index("“"), got.rindex("”")) if "“" in got and "”" in got else (0, 0)
                if not got:
                    bad.append("no citation on the page")
                elif got[:g0] != want[:t0] or got[g1:] != want[t1:]:
                    bad.append(f"citation differs\n      page: {got}\n      want: {want}")
                elif loose(got[g0:g1]) != loose(re.sub(r"\*([^*]+)\*", r"\1", want[t0:t1])):
                    bad.append(f"title differs in the citation\n      page: {got[g0:g1]}\n      want: {want[t0:t1]}")
        if rel in by_path:
            by_path[rel]["citation_checked"] = "no" if bad else ("yes" if built else by_path[rel]["citation_checked"])
        for b in bad:
            errors.append(f"{rel}: {b}")
        ok += not bad
    B.write_tracker(sorted(rows.values(), key=lambda r: int(r["n"])))
    for e in errors:
        print("ERROR  ", e)
    for x in sorted(set(notes)):
        print("confirm ", x)
    print(f"{ok} of {n} articles cited correctly" + ("" if built else " (source only: the site is not built)"))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
