#!/usr/bin/env python3
"""Post-render: the labels Quarto does not write, on every article page.

Quarto's own switches (_quarto.yml, posts/_metadata.yml) write the canonical
address, the link-preview tags and most Google Scholar tags. This adds what is
left, as the guide "Getting Leap articles found" lists it:

1. Structured data: a JSON-LD "ScholarlyArticle" fact sheet in the head,
   made from the article's own header and the author registry (so each
   author links to their page here).
2. Google Scholar: `citation_pdf_url` with the PDF's full address, written
   only when the PDF has actually been built beside the page; and Scholar's
   dates rewritten with slashes (2026/11/23), the form its rulebook asks for.
3. `citation_keywords` from the article's keywords, or its topics.
4. The abstract. Quarto writes `citation_abstract` only from the authors'
   own `abstract:`. Where the authors wrote none, the journal's
   `editors-abstract:` (prompts/abstracts/README.md) goes into that tag and
   into the fact sheet, so every article carries an abstract.

5. One comma. The citation style puts a comma before "and" in every list of
   authors. Chicago wants it between two names only when the first is turned
   round (`Burman, Anirudh, and ...`), so it comes out where the first of two
   authors is printed as written (`Surya Prakash B. S. and Kangan Upadhye`).
   theme/pdf/leap-pdf.lua does the same for the PDF.

Idempotent: a page already labelled is rewritten to the same thing. Runs over
the built site (_site); a partial render is safe.

    scripts/label-articles.py --check     report what each article has; exit 1 if any label is missing
"""
import html
import json
import os
import pathlib
import re
import sys
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bloggerlib as B
import yaml

ROOT = B.ROOT
OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
OUT = OUT if OUT.is_absolute() else ROOT / OUT
SITE = "https://blog.theleapjournal.org"
JOURNAL = "The Leap Journal"
MARK = "<!-- leap:labels -->"
BODIES = {"the-leap-journal-editors"}          # registry entries that are not people


def plain(markdown):
    """Front-matter text as plain words: no Markdown marks, no line breaks."""
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", str(markdown or ""))
    t = re.sub(r"[*_`]|\\(?=\$)", "", t)
    return " ".join(t.split())


def name_of(a):
    n = a.get("name") if isinstance(a, dict) else a
    if isinstance(n, dict):
        return n.get("literal") or f"{n.get('given', '')} {n.get('family', '')}".strip()
    return str(n)


def fact_sheet(meta, rel, reg, has_pdf):
    url = f"{SITE}/{rel}/"
    d = meta["date"] if isinstance(meta["date"], date) else date.fromisoformat(str(meta["date"]))
    authors = []
    for a in meta.get("author") or []:
        nm = name_of(a)
        key = B.slug(nm)
        e = reg.get(key, {})
        person = {"@type": "Organization" if key in BODIES else "Person", "name": nm}
        if "given" in e:
            person["givenName"], person["familyName"] = e["given"], e["family"]
        if e:
            person["url"] = f"{SITE}/authors/{e.get('page', key)}.html"
        if isinstance(a, dict) and a.get("orcid"):
            person["sameAs"] = f"https://orcid.org/{a['orcid']}"
        authors.append(person)
    topics = meta.get("keywords") or meta.get("categories") or []
    sheet = {
        "@context": "https://schema.org",
        "@type": "ScholarlyArticle",
        "headline": plain(meta["title"]),
        "datePublished": d.isoformat(),
        "author": authors,
        "publisher": {"@type": "Organization", "name": JOURNAL, "url": SITE + "/"},
        "isPartOf": {"@type": "Periodical", "name": JOURNAL, "url": SITE + "/"},
        "inLanguage": "en",
        "mainEntityOfPage": url,
        "url": url,
    }
    if meta.get("date-modified"):
        sheet["dateModified"] = str(meta["date-modified"])
    if meta.get("abstract") or meta.get("editors-abstract"):
        sheet["abstract"] = plain(meta.get("abstract") or meta["editors-abstract"])
    if meta.get("description"):
        sheet["description"] = plain(meta["description"])
    if meta.get("image"):
        sheet["image"] = url + str(meta["image"])
    if topics:
        sheet["keywords"] = [str(t) for t in topics]
    if has_pdf:
        sheet["encoding"] = {"@type": "MediaObject", "encodingFormat": "application/pdf",
                             "contentUrl": url + "index.pdf"}
    return sheet, topics


def two_names(text, meta):
    """Take the comma out from between two authors when the first is not inverted."""
    names = [a.get("name") if isinstance(a, dict) else a for a in meta.get("author") or []]
    if len(names) != 2 or not (isinstance(names[0], dict) and "literal" in names[0]):
        return text
    first = html.escape(names[0]["literal"], quote=False)
    return re.sub(r"(quarto-appendix-citeas\"[^>]*>\s*" + r"\s+".join(map(re.escape, first.split())) + r"),(\s+and\s)",
                  r"\1\2", text, count=1)


def label(page, meta, rel, reg):
    text = two_names(page.read_text(encoding="utf-8"), meta)
    has_pdf = (page.parent / "index.pdf").exists()
    sheet, topics = fact_sheet(meta, rel, reg, has_pdf)
    # take off what an earlier run added, then add it afresh
    text = re.sub(re.escape(MARK) + r".*?" + re.escape(MARK) + r"\n?", "", text, flags=re.S)
    # Scholar's dates: slashes, not hyphens
    text = re.sub(r'(<meta name="citation_(?:publication_date|online_date|date|cover_date)" content=")(\d{4})-(\d{2})-(\d{2})(")',
                  r"\1\2/\3/\4\5", text)
    # Quarto escapes the title twice over ("RBI&amp;#039;s") and leaves the
    # asterisks of an italic word in it, in Scholar's label and in the citation
    title = str(meta["title"])
    text = re.sub(r'(<meta name="citation_title" content=")[^"]*(")',
                  lambda m: m.group(1) + html.escape(plain(title), quote=True) + m.group(2), text)
    for word in set(re.findall(r"(?<!\*)\*([^*\n]+)\*(?!\*)", title)):
        text = text.replace(f"*{html.escape(word, quote=False)}*", word)
    block = [MARK]
    if has_pdf and 'name="citation_pdf_url"' not in text:
        block.append(f'<meta name="citation_pdf_url" content="{SITE}/{rel}/index.pdf">')
    if topics and 'name="citation_keywords"' not in text:
        block.append('<meta name="citation_keywords" content="%s">' % html.escape("; ".join(str(t) for t in topics), quote=True))
    if "abstract" in sheet and 'name="citation_abstract"' not in text:
        block.append('<meta name="citation_abstract" content="%s">' % html.escape(sheet["abstract"], quote=True))
    block.append('<script type="application/ld+json">\n%s\n</script>'
                 % json.dumps(sheet, ensure_ascii=False, indent=1).replace("</", "<\\/"))
    block.append(MARK)
    new = text.replace("</head>", "\n".join(block) + "\n</head>", 1)
    if new != page.read_text(encoding="utf-8"):
        page.write_text(new, encoding="utf-8")
    return new


WANT = [("canonical address", r'<link rel="canonical" href="%s/%s/"'),
        ("link preview (og:title)", r'<meta property="og:title"'),
        ("link preview picture (og:image)", r'<meta property="og:image" content="https://'),
        ("Scholar title", r'<meta name="citation_title"'),
        ("Scholar author", r'<meta name="citation_author"'),
        ("Scholar date, with slashes", r'<meta name="citation_publication_date" content="\d{4}/\d{2}/\d{2}"'),
        ("Scholar journal", r'<meta name="citation_journal_title" content="The Leap Journal"'),
        ("Scholar abstract", r'<meta name="citation_abstract" content="[^"]{20,}"'),
        ("structured data", r'<script type="application/ld\+json">'),
        ("description", r'<meta name="description" content=".{20,}"')]


def main():
    check = "--check" in sys.argv
    reg = yaml.safe_load(B.REGISTRY.read_text())["authors"]
    missing_total = n = pdfs = 0
    for qmd in sorted((ROOT / "posts").glob("*/*/*/index.qmd")):
        rel = str(qmd.parent.relative_to(ROOT))
        page = OUT / rel / "index.html"
        if not page.exists():
            continue
        meta = yaml.safe_load(qmd.read_text(encoding="utf-8").split("---\n", 2)[1])
        text = label(page, meta, rel, reg)
        n += 1
        pdfs += 'name="citation_pdf_url"' in text
        if check:
            missing = []
            for what, pat in WANT:
                pat = pat % (re.escape(SITE), re.escape(rel)) if "%s" in pat else pat
                if not re.search(pat, text):
                    missing.append(what)
            if 'name="citation_pdf_url"' not in text:
                missing.append("Scholar PDF address (no index.pdf built beside the page)")
            n_auth = len(re.findall(r'<meta name="citation_author"', text))
            if n_auth != len(meta.get("author") or []):
                missing.append(f"Scholar authors: {n_auth} tags for {len(meta.get('author') or [])} authors")
            for m in missing:
                print(f"MISSING  {rel}: {m}")
            missing_total += len(missing)
    print(f"labelled {n} articles; {pdfs} with a PDF address" + (f"; {missing_total} labels missing" if check else ""))
    sys.exit(1 if check and missing_total else 0)


if __name__ == "__main__":
    main()
