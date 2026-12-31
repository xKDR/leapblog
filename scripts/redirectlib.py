"""Shared by make-redirects.py and check-redirects.py: which old Blogger
address leads to which page of this site.

A page says which old addresses it answers for in its header:

    aliases:
      - /2026/10/better-public-procurement-for-it-in.html

This module reads that from every page Quarto builds, works out the page's
new address the way Quarto does, and lists what is wrong (an old address
claimed by two pages, an alias that is not a path). Both scripts use the same
reading, so the list sent to Cloudflare and the check of that list cannot
disagree about what the pages say.

Run with .venv/bin/python (it needs PyYAML, like the other scripts here).
"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit

try:
    import yaml
except ImportError:
    sys.exit("This script needs PyYAML, which this Python does not have.\n"
             "Run it with the project's Python instead:  .venv/bin/python " + " ".join(sys.argv))

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "_quarto.yml"
_FRONT = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
# What may appear in the path of an address without being escaped.
SAFE = "/%-._~!$&'()*+,;=:@"


def _yaml(path, text=None):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8") if text is None else text) or {}
    except yaml.YAMLError as e:
        where = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        sys.exit(f"{where}: the header cannot be read as YAML.\n  {str(e).splitlines()[0]}")


def site_url():
    """`site-url` from _quarto.yml, without a closing slash."""
    url = (_yaml(CONFIG).get("website") or {}).get("site-url")
    if not url or not urlsplit(str(url)).netloc:
        sys.exit("_quarto.yml has no `site-url:` under `website:` (it should read like "
                 "https://blog.theleapjournal.org). The redirects cannot be written without it.")
    return str(url).rstrip("/")


def new_address(rel):
    """The address Quarto gives a page: posts/2026/10/slug/index.qmd is
    /posts/2026/10/slug/ and about.qmd is /about.html."""
    rel = Path(rel)
    if rel.stem == "index":
        folder = rel.parent.as_posix()
        return "/" if folder == "." else quote(f"/{folder}/", safe=SAFE)
    return quote("/" + rel.with_suffix(".html").as_posix(), safe=SAFE)


def _qmd_files():
    """Every .qmd Quarto builds. Quarto skips files and folders whose names
    start with "_" or "." (_site, _design, .venv, posts/_template.qmd)."""
    for folder, subfolders, files in os.walk(ROOT):
        subfolders[:] = sorted(d for d in subfolders if d[0] not in "._")
        for f in sorted(files):
            if f.endswith(".qmd") and f[0] not in "._":
                yield Path(folder) / f


def _is_draft(qmd, meta, listed):
    """A draft is built as an empty page. `draft: true` can be in the page's
    own header, in a _metadata.yml in its folder or one above, or the page
    can be named under `website: drafts:` in _quarto.yml."""
    if "draft" in meta:
        return bool(meta["draft"])
    rel = qmd.relative_to(ROOT).as_posix()
    if rel in listed or rel.rsplit("/", 1)[0] + "/" in listed:
        return True
    for folder in qmd.relative_to(ROOT).parents:
        shared = ROOT / folder / "_metadata.yml"
        if shared.exists():
            m = _yaml(shared)
            if "draft" in m:
                return bool(m["draft"])
    return False


def _alias_fault(alias):
    """Why this alias cannot be an old address, or None if it can."""
    if not isinstance(alias, str) or not alias.strip():
        return "is not text"
    if re.match(r"(?i)^[a-z][a-z0-9+.-]*://", alias) or alias.startswith("//"):
        return ("is a whole web address. Write only the part after the site's name, "
                "starting with \"/\" (for example /2026/10/some-post.html)")
    if not alias.startswith("/"):
        return "does not start with \"/\". It must be a path like /2026/10/some-post.html"
    if "?" in alias or "#" in alias:
        return ("has a \"?\" or \"#\" in it. Cloudflare matches the path only, so leave "
                "that part out (an address with ?m=1 on the end is redirected anyway)")
    if re.search(r"\s", alias):
        return "has a space in it"
    return None


def read_pages():
    """(pages, problems).

    pages     one dict per page Quarto builds: `qmd` (path from the project
              folder), `new` (its address on this site), `aliases` (the old
              addresses it claims) and `draft`.
    problems  plain sentences, one per thing that must be fixed before any
              list of redirects can be trusted. Empty when all is well.
    """
    config = _yaml(CONFIG)
    listed = {str(d).lstrip("/") for d in ((config.get("website") or {}).get("drafts") or [])}
    pages, problems, claims = [], [], {}
    for qmd in _qmd_files():
        rel = qmd.relative_to(ROOT).as_posix()
        text = qmd.read_text(encoding="utf-8")
        m = _FRONT.match(text)
        meta = _yaml(qmd, m.group(1)) if m else {}
        if not isinstance(meta, dict):
            meta = {}
        aliases = meta.get("aliases") or []
        if not isinstance(aliases, list):
            aliases = [aliases]
        good = []
        for a in aliases:
            fault = _alias_fault(a)
            if fault:
                problems.append(f"{rel}: the alias {a!r} {fault}.")
            elif a not in good:
                good.append(a)
                claims.setdefault(a, []).append(rel)
        if good and meta.get("output-file"):
            problems.append(f"{rel}: this page sets `output-file`, so its address is not the usual "
                            "one and these scripts cannot tell where its old addresses should lead.")
        pages.append({"qmd": rel, "new": new_address(rel), "aliases": good,
                      "draft": _is_draft(qmd, meta, listed)})

    for alias, owners in sorted(claims.items()):
        if len(owners) > 1:
            problems.append(f"{len(owners)} pages claim the old address {alias}:\n"
                            + "".join(f"      {o}\n" for o in owners)
                            + "    An old address can lead to one page only. Take it out of the "
                              "`aliases:` of every page but the right one.")
    real = {}
    for p in pages:
        real[p["new"]] = p["qmd"]
        if p["new"].endswith("/"):
            real[p["new"] + "index.html"] = p["qmd"]
    for alias, owners in sorted(claims.items()):
        if alias in real:
            problems.append(f"{owners[0]}: the alias {alias} is the address of a page of this "
                            f"site ({real[alias]}). Redirecting it would hide that page.")
    return pages, problems


def print_problems(problems, headline):
    print(f"{headline}: {len(problems)} thing{'s' if len(problems) != 1 else ''} to fix first.\n")
    for p in problems:
        print("  " + p + "\n")
