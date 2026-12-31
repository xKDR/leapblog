#!/usr/bin/env python3
"""Write the list of redirects from the old blog's addresses to this site's
pages, in the form Cloudflare takes.

    .venv/bin/python scripts/make-redirects.py                 # writes _site/_redirects.csv
    .venv/bin/python scripts/make-redirects.py some/file.csv   # or anywhere else

Why. Every page that came from the old blog lists its old address under
`aliases:`. Quarto turns an alias into a small page that forwards the reader
with JavaScript. A person's browser follows that; Google Scholar and most AI
crawlers do not, so to them the old address is a dead end and the citations
that point at it are lost. A real redirect (the server answering "301, moved
permanently, it is now over there") is followed by everything. This site is
served through Cloudflare, whose Bulk Redirects do exactly that from an
uploaded list. This script writes the list.

What it writes. One line per old address, and no heading line (Cloudflare
refuses a file with one):

    blog.theleapjournal.org/2026/10/some-post.html,https://blog.theleapjournal.org/posts/2026/10/some-post/,301

  old address   the site's name and the alias, without http:// or https://.
                Written that way, Cloudflare redirects both, and many old
                links to this blog are http://.
  new address   the page's address as Quarto builds it:
                posts/2026/10/slug/index.qmd is /posts/2026/10/slug/ and
                about.qmd is /about.html.
  301           moved permanently.

The site's name comes from `site-url` in _quarto.yml. The format is from
Cloudflare's "CSV file format for Bulk Redirects" (read December 2026):
SOURCE_URL,TARGET_URL[,STATUS_CODE,...]. The other settings are left at
Cloudflare's defaults, which are right here: the path must match exactly,
and anything after a "?" (Blogger's ?m=1 for phones) is dropped.

It stops, and writes nothing, if two pages claim the same old address or an
alias is not a path starting with "/". Pages still marked `draft: true` are
left out, since a draft is built as an empty page.

`quarto render` empties _site, so run this after the render, not before.
It only writes the file. Uploading it to Cloudflare is done by a person.
"""
import argparse
import csv
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import redirectlib as R

FREE_PLAN = 10_000   # redirects a free Cloudflare account may hold, over all its lists


def shown(path):
    return path.relative_to(R.ROOT) if path.is_relative_to(R.ROOT) else path


def main():
    ap = argparse.ArgumentParser(description="Write the old-address redirects as a CSV for Cloudflare Bulk Redirects.")
    ap.add_argument("output", nargs="?", default=str(R.ROOT / "_site" / "_redirects.csv"),
                    help="where to write the list (default: _site/_redirects.csv)")
    ap.add_argument("--old-host", metavar="NAME",
                    help="the old blog's name, if it ever differs from the one in site-url")
    args = ap.parse_args()
    out = Path(args.output).resolve()

    site = R.site_url()
    old_host = args.old_host or urlsplit(site).netloc
    pages, problems = R.read_pages()
    if problems:
        R.print_problems(problems, "The redirects were not written")
        if out.exists():
            print(f"Nothing was written. {shown(out)} is from an earlier run: do not upload it.")
        sys.exit(1)

    rows, drafts = [], []
    for p in pages:
        for alias in p["aliases"]:
            if p["draft"]:
                drafts.append((alias, p["qmd"]))
            else:
                rows.append((old_host + quote(alias, safe=R.SAFE), site + p["new"], 301))
    rows.sort()

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)

    articles = sum(1 for _, target, _ in rows if "/posts/" in target)
    print(f"Wrote {len(rows):,} redirects to {shown(out)}")
    print(f"  {articles:,} lead to articles, {len(rows) - articles:,} to other pages")
    print(f"  from  {old_host}/...   (http and https alike)")
    print(f"  to    {site}/...")
    for alias, qmd in drafts:
        print(f"Left out: {alias}, because its page is still a draft ({qmd}).")
    if len(rows) > FREE_PLAN:
        print(f"Note: that is more than the {FREE_PLAN:,} redirects a free Cloudflare account holds.")


if __name__ == "__main__":
    main()
