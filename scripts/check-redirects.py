#!/usr/bin/env python3
"""Check how many of the old blog's addresses lead to a page of this site.

    .venv/bin/python scripts/check-redirects.py                        # the count, from the files
    .venv/bin/python scripts/check-redirects.py --live https://host    # and ask a running site

Why. The old blog has 2,193 posts, and other sites, papers and Google Scholar
link to them by their old addresses. When this site takes the old blog's
place, an old address that no page here answers for becomes "not found", and
every link to it breaks. This script is the count of how far that is from
happening.

From the files (no network). The list of old addresses is the `old_url`
column of migration/tracker.csv. For each one it looks for the page here
that names it under `aliases:`, and says one of:

  has a new page   a page claims it, and the page is not a draft
  draft            a page claims it, but the page is still `draft: true`
                   (a draft is built empty, so the reader would get nothing)
  no page yet      nothing claims it: not moved yet
  to fix           the tracker's `new_path` says it was moved, but that page
                   is missing, or does not list the address, or another page
                   claims the address

It prints the score ("30 of 2,193 old addresses have a new page"), the same
by kind of post, and writes every address without a page to
migration/old-addresses-without-a-page.csv (opens in any spreadsheet; it is
rewritten on each run and not kept in git). Exit status 1 if anything is "to
fix", or if the aliases themselves are wrong (see make-redirects.py).

--live https://host. Asks a running site for each old address that has a new
page and confirms two things: the answer is "301, moved permanently" to the
new address, and the new address then answers 200 with a page. It is the
test to run once Cloudflare has the list from make-redirects.py. Addresses
with no page yet are not asked for. It is polite about it: two requests at a
time, half a second's rest after each, and the pages themselves are not
downloaded. `--limit 20` tries the first twenty only.

Run against a site that has no Cloudflare redirects (quarto preview, a plain
GitHub Pages address), every line will say "answers with a page of its own":
that is Quarto's JavaScript forwarding page, the thing the redirects replace.
"""
import argparse
import csv
import http.client
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import redirectlib as R

TRACKER = R.ROOT / "migration" / "tracker.csv"
WITHOUT = R.ROOT / "migration" / "old-addresses-without-a-page.csv"
KINDS = [("article", "articles"), ("announcement", "announcements"),
         ("readings", "reading lists"), ("author-page", "old author pages")]
AGENT = "leap-redirect-check/1.0"
MAX_AT_ONCE = 4


def shown(path):
    return path.relative_to(R.ROOT) if path.is_relative_to(R.ROOT) else path


# ---- from the files ----------------------------------------------------------
def read_tracker(path):
    """The tracker's rows, and anything about its old addresses that would
    make the count unreliable."""
    if not path.exists():
        sys.exit(f"There is no {shown(path)}. It is the list of the old blog's posts; "
                 "scripts/blogger-inventory.py writes it.")
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    need = ["old_url", "kind", "date", "title", "new_path"]
    lacking = [c for c in need if not rows or c not in rows[0]]
    if lacking:
        sys.exit(f"{shown(path)} has no column named {', '.join(lacking)}. "
                 "This script reads old_url, kind, date, title and new_path.")
    problems, seen = [], {}
    for r in rows:
        old = (r["old_url"] or "").strip()
        r["old_url"] = old
        if not old.startswith("/"):
            problems.append(f"Tracker row {r.get('n', '?')}: the old address {old!r} is not a path "
                            "starting with \"/\".")
        elif old in seen:
            problems.append(f"Tracker rows {seen[old]} and {r.get('n', '?')} have the same old "
                            f"address, {old}. One address can lead to one page only.")
        seen.setdefault(old, r.get("n", "?"))
    return rows, problems


def compare(rows, pages):
    """Give each tracker row a `state` (ok, draft, none or fix) and a `why`."""
    owner = {a: p for p in pages for a in p["aliases"]}
    by_qmd = {p["qmd"]: p for p in pages}
    for r in rows:
        said = (r["new_path"] or "").strip().strip("/")
        said_qmd = said if said.endswith(".qmd") else f"{said}/index.qmd" if said else ""
        page = owner.get(r["old_url"])
        r["page"] = page
        if page is None and not said:
            r["state"], r["why"] = "none", "no page yet"
        elif page is None and said_qmd not in by_qmd:
            r["state"], r["why"] = "fix", f"the tracker says it moved to {said}, but there is no {said_qmd}"
        elif page is None:
            r["state"], r["why"] = "fix", f"{said_qmd} does not list this address under `aliases:`"
        elif said and page["qmd"] != said_qmd:
            r["state"], r["why"] = "fix", (f"the tracker says it moved to {said}, but the address "
                                           f"is claimed by {page['qmd']}")
        elif page["draft"]:
            r["state"], r["why"] = "draft", f"its page is still a draft ({page['qmd']})"
        else:
            r["state"], r["why"] = "ok", ""
    return rows


def report(rows, pages, out):
    total, done = len(rows), sum(r["state"] == "ok" for r in rows)
    print(f"{done:,} of {total:,} old addresses have a new page.\n")
    names = dict(KINDS)
    kinds = [k for k, _ in KINDS] + sorted({r["kind"] for r in rows} - set(names))
    for k in kinds:
        mine = [r for r in rows if r["kind"] == k]
        if mine:
            have = sum(r["state"] == "ok" for r in mine)
            print(f"  {names.get(k, k or '(no kind)'):<18}{have:>6,} of {len(mine):>6,}")

    drafts = [r for r in rows if r["state"] == "draft"]
    if drafts:
        print(f"\n{len(drafts):,} more {'has' if len(drafts) == 1 else 'have'} a page that is "
              "still a draft, so not counted yet:")
        for r in drafts:
            print(f"  {r['old_url']}  ({r['page']['qmd']})")

    known = {r["old_url"] for r in rows}
    extra = sorted((a, p) for p in pages for a in p["aliases"] if a not in known)
    if extra:
        print(f"\nAlso redirected, though not in the tracker: {len(extra):,}. The tracker lists posts;"
              "\nthese are the old blog's other pages (About and the like).")
        for a, p in extra:
            print(f"  {a}  ->  {p['new']}" + ("   (draft: left out for now)" if p["draft"] else ""))

    left = [r for r in rows if r["state"] != "ok"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["old_url", "kind", "date", "title", "why"])
        for r in left:
            w.writerow([r["old_url"], r["kind"], r["date"], r["title"], r["why"]])
    print(f"\nThe {len(left):,} without a page are listed in {shown(out)}")

    fix = [r for r in rows if r["state"] == "fix"]
    if fix:
        print(f"\nTo fix: {len(fix):,} where the tracker and the pages disagree.")
        for r in fix:
            print(f"  {r['old_url']}: {r['why']}")
    return not fix


# ---- from a running site -----------------------------------------------------
def ask(base, path, pause):
    """One request. (status, where it redirects to); status 0 is "no answer".
    Only the answer's first lines are read, never the page."""
    make = http.client.HTTPSConnection if base.scheme == "https" else http.client.HTTPConnection
    for attempt in (1, 2):
        conn = make(base.netloc, timeout=20)
        try:
            conn.request("GET", path, headers={"User-Agent": AGENT, "Accept": "text/html"})
            answer = conn.getresponse()
            status, where = answer.status, answer.getheader("Location")
        except (OSError, http.client.HTTPException) as e:
            status, where = 0, str(e) or type(e).__name__
        finally:
            conn.close()
        time.sleep(pause)
        if status not in (0, 429, 502, 503, 504) or attempt == 2:
            return status, where
        time.sleep(5)          # busy or unreachable: wait, and try once more


def check_one(base, old, new, pause):
    """None if `old` answers 301 to `new` and `new` answers 200; else what is wrong.
    The second value is true when the redirect names a different site."""
    prefix = base.path.rstrip("/")
    status, where = ask(base, prefix + old, pause)
    if status == 0:
        return f"no answer ({where})", False
    if status == 200:
        return "answers with a page of its own, not a redirect", False
    if status == 404:
        return "not found (404): nothing redirects it", False
    if status in (302, 303, 307, 308):
        return f"redirects, but with {status}, not the permanent 301", False
    if status != 301:
        return f"answers {status}, not 301", False
    if not where:
        return "answers 301 but does not say where to", False
    target = urlsplit(urljoin(f"{base.scheme}://{base.netloc}{prefix}{old}", where))
    if target.path not in (new, prefix + new):
        return f"redirects to {where}, not to {new}", False
    elsewhere = target.netloc != base.netloc
    status, again = ask(base, prefix + new if elsewhere else target.path, pause)
    if status == 200:
        return None, elsewhere
    if status == 0:
        return f"redirects to {new}, but that page gave no answer ({again})", elsewhere
    if 300 <= status < 400:
        return f"redirects to {new}, which redirects again ({status} to {again}): two hops, not one", elsewhere
    return f"redirects to {new}, but that page answers {status}", elsewhere


def live_address(url):
    base = urlsplit(url)
    if base.scheme not in ("http", "https") or not base.netloc:
        sys.exit(f"--live needs a whole address, like https://example.org (got {url!r}).")
    return base


def live(base, pages, at_once, pause, limit):
    todo = sorted((a, p["new"]) for p in pages if not p["draft"] for a in p["aliases"])
    if limit:
        todo = todo[:limit]
    if not todo:
        print("\nNo old address has a new page yet, so there is nothing to ask the site for.")
        return True
    minutes = round(len(todo) * 2 * (pause + 0.3) / at_once / 60)
    how_long = "under a minute" if minutes < 1 else f"about {minutes} minute{'s' if minutes > 1 else ''}"
    print(f"\nAsking {base.netloc} for {len(todo):,} old addresses, {at_once} at a time "
          f"({how_long}). It only reads; it changes nothing there ...")
    faults, elsewhere = [], 0
    with ThreadPoolExecutor(max_workers=at_once) as pool:
        answers = pool.map(lambda item: check_one(base, item[0], item[1], pause), todo)
        for i, ((old, new), (fault, other)) in enumerate(zip(todo, answers), 1):
            elsewhere += other
            if fault:
                faults.append((old, fault))
            if i % 100 == 0:
                print(f"  {i:,} asked")
    good = len(todo) - len(faults)
    print(f"{good:,} of {len(todo):,} old addresses answer 301 and arrive at a page that loads.")
    for old, fault in faults:
        print(f"  {old}: {fault}")
    if faults and all(f.startswith("answers with a page of its own") for _, f in faults):
        print("Every one answered with a page, not a redirect: this site is not behind the\n"
              "Cloudflare redirects (or the list has not been uploaded and switched on yet).")
    if elsewhere:
        print(f"Note: {elsewhere:,} redirects name another site than {base.netloc}; the new pages "
              f"were looked for on {base.netloc}.")
    return not faults


def main():
    ap = argparse.ArgumentParser(description="Count the old blog's addresses that lead to a page here.")
    ap.add_argument("--tracker", default=str(TRACKER), help="the list of old posts (default: migration/tracker.csv)")
    ap.add_argument("--out", default=str(WITHOUT), help="where to list the addresses without a page")
    ap.add_argument("--live", metavar="https://host", help="also ask this running site for each redirect")
    ap.add_argument("--at-once", type=int, default=2, help=f"requests at the same time with --live (default 2, at most {MAX_AT_ONCE})")
    ap.add_argument("--pause", type=float, default=0.5, help="seconds to rest after each request (default 0.5)")
    ap.add_argument("--limit", type=int, default=0, help="with --live, ask for the first N only")
    args = ap.parse_args()
    base = live_address(args.live) if args.live else None

    rows, problems = read_tracker(Path(args.tracker).resolve())
    pages, more = R.read_pages()
    problems += more
    if problems:
        R.print_problems(problems, "The old addresses cannot be counted")
        sys.exit(1)

    fine = report(compare(rows, pages), pages, Path(args.out).resolve())
    if base:
        at_once = min(max(args.at_once, 1), MAX_AT_ONCE)
        fine = live(base, pages, at_once, max(args.pause, 0.1), args.limit) and fine
    sys.exit(0 if fine else 1)


if __name__ == "__main__":
    main()
