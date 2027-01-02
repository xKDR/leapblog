#!/usr/bin/env python3
"""Write migration/tracker.csv: one row for every live post of the old blog.

    .venv/bin/python scripts/blogger-inventory.py            # refresh the sheet
    .venv/bin/python scripts/blogger-inventory.py --batch 10 # also deal out the next ten

The facts about each post (date, title, authors, labels, counts) are read
again from the export every time. The status columns (batch ... notes) are
kept as they are in the sheet, so ticking them by hand is safe.

`--batch N` gives the next batch number to the N newest articles that have
none. Announcements, reading lists and the old author pages are not dealt
out: they are not articles.
"""
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bloggerlib as B


def facts(post):
    names, body = B.byline(post["html"])
    labelled = [l.split(":", 1)[1].strip() for l in post["labels"] if l.lower().startswith("author:")]
    low = body.lower()
    care = [w for w, hit in (
        ("footnotes", "<sup" in low), ("maths", "$$" in body or "\\(" in body),
        ("embed", "<iframe" in low), ("styled", "<style" in low),
        ("code", "<pre" in low), ("definition-list", "<dl" in low)) if hit]
    if names:
        src = "byline"
    elif labelled:
        names, src = labelled, "label"
    else:
        # the early blog was one person's: no byline, posted from his account
        names, src = ([post["account"]], "account (unconfirmed)") if post["account"] not in ("", "x", "Anurodh", "aditi_esther") else ([], "none")
    return {
        "blogger_id": post["id"],
        "date": post["when"].strftime("%Y-%m-%d"),
        "old_url": post["url"],
        "title": post["title"],
        "kind": B.kind(post),
        "authors": "; ".join(names),
        "author_source": src,
        "labels": "; ".join(l for l in post["labels"] if not l.lower().startswith("author")),
        "words": len(B.words_of_html(body)),
        "images": len(re.findall(r"<img\b", low)),
        "tables": len(re.findall(r"<table\b", low)) - len(re.findall(r"tr-caption-container", low)),
        "needs_care": ", ".join(care),
    }


def main():
    deal = int(sys.argv[sys.argv.index("--batch") + 1]) if "--batch" in sys.argv else 0
    old = B.read_tracker()
    rows = []
    for n, post in enumerate(B.load_posts(), 1):
        row = facts(post)
        row["n"] = n
        for k in B.STATUS:
            row[k] = old.get(post["id"], {}).get(k, "")
        # a post that names nobody: what an editor decided stays
        if row["author_source"] == "none" and old.get(post["id"], {}).get("author_source") == "by hand":
            row["authors"], row["author_source"] = old[post["id"]]["authors"], "by hand"
        # an article an editor moved to the announcements stays there
        if row["new_path"].startswith("announcements/"):
            row["kind"] = "announcement"
        rows.append(row)
    if deal:
        nxt = max([int(r["batch"]) for r in rows if r["batch"].isdigit()] or [0]) + 1
        todo = [r for r in rows if r["kind"] == "article" and not r["batch"]][:deal]
        for r in todo:
            r["batch"] = str(nxt)
        print(f"batch {nxt}: {len(todo)} articles")
        for r in todo:
            print("  ", r["date"], r["old_url"], "|", r["title"][:60])
    B.write_tracker(rows)
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    done = sum(1 for r in rows if r["reviewed"] == "yes")
    print(f"{len(rows)} posts: {kinds}; reviewed {done}")


if __name__ == "__main__":
    main()
