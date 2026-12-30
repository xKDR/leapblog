#!/usr/bin/env python3
"""Build the PDF of one article, of several, or of all of them.

    .venv/bin/python scripts/build-pdfs.py                        # every article whose PDF is out of date
    .venv/bin/python scripts/build-pdfs.py posts/2026/11/my-slug  # one, or several
    .venv/bin/python scripts/build-pdfs.py --batch 2              # a migration batch
    .venv/bin/python scripts/build-pdfs.py --force                # rebuild even if nothing changed
    .venv/bin/python scripts/build-pdfs.py --check                # then run scripts/check-pdfs.py on them

A plain `quarto render` builds every page and every PDF, and that is what a
deploy runs. This script is the quick way while working: it calls
`quarto render <article> --to pdf` for the PDF alone, which puts
_site/posts/YYYY/MM/slug/index.pdf exactly where the full build puts it
(the "Download PDF" button on the article links to that file).

An article is skipped when its PDF is newer than everything it is made from:
the article's folder, posts/_metadata.yml, theme/pdf/, the fonts, _quarto.yml.
One line is printed for each article. A failed build leaves its LaTeX log in
_cache/pdf-logs/, and the script exits 1.
"""
import functools
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

print = functools.partial(print, flush=True)     # a line an article, as it happens

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
LOGS = ROOT / "_cache" / "pdf-logs"
# what a render leaves beside an article; never a source
LEFT = {"index.pdf", "index.tex", "index.aux", "index.log", "index.toc", "index.out", "index_files",
        "index.html", "index-listing.json"}


def sources(folder):
    for p in folder.rglob("*"):
        if p.is_file() and not (set(p.relative_to(folder).parts) & LEFT):
            yield p
    yield ROOT / "posts" / "_metadata.yml"
    yield ROOT / "_quarto.yml"
    for base in (ROOT / "theme" / "pdf", ROOT / "assets" / "fonts"):
        for p in base.rglob("*"):
            if p.is_file() and p.suffix != ".txt":
                yield p


def stale(folder, pdf):
    if not pdf.is_file():
        return True
    built = pdf.stat().st_mtime
    return any(p.stat().st_mtime > built for p in sources(folder))


def facts(pdf):
    info = shutil.which("pdfinfo") or shutil.which("pdfinfo", path="/opt/homebrew/bin:/usr/local/bin")
    pages = "?"
    if info:
        out = subprocess.run([info, str(pdf)], capture_output=True, text=True).stdout
        m = re.search(r"(?m)^Pages:\s+(\d+)", out)
        pages = m.group(1) if m else "?"
    return f"{pages:>3} pages  {pdf.stat().st_size / 1e6:5.2f} MB"


# Rendering one article makes Quarto render again, as HTML, the pages that
# list it (the home page and its feed), from the article's already finished
# web page rather than as the full build does; and it leaves three working
# files in the repository's root. Neither belongs to a PDF build: the pages
# are put back as they were, and the working files are removed.
STRAYS = ("index-listing.json", "index.feed-full-staged", "site_libs")


def listing_pages():
    site = ROOT / "_site"
    return [p for pattern in ("*.html", "*.xml", "*.json", "*/*.html", "*/*.xml", "*/*.json")
            for p in site.glob(pattern)]


def build(folder):
    rel = folder.relative_to(ROOT).as_posix()
    pdf = ROOT / "_site" / rel / "index.pdf"
    before = pdf.stat().st_mtime if pdf.is_file() else 0
    kept = {p: (p.read_bytes(), p.stat()) for p in listing_pages()}
    strays = [ROOT / s for s in STRAYS if not (ROOT / s).exists()]
    start = time.time()
    # --no-execute-daemon: a fresh Python for an article that runs code, never
    # one kept alive from an earlier build with yesterday's modules in it
    command = ["quarto", "render", f"{rel}/index.qmd", "--to", "pdf", "--no-execute-daemon"]
    keep_tex = os.environ.get("LEAP_KEEP_TEX")      # LEAP_KEEP_TEX=1: the LaTeX is kept, in _cache/pdf-logs/
    if keep_tex:
        command += ["-M", "keep-tex:true"]
    r = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if keep_tex and (folder / "index.tex").is_file():
        LOGS.mkdir(parents=True, exist_ok=True)
        shutil.move(folder / "index.tex", LOGS / (rel.replace("/", "-") + ".tex"))
    out = r.stdout + r.stderr
    took = time.time() - start
    for p, (data, st) in kept.items():
        if not p.is_file() or p.stat().st_mtime != st.st_mtime:
            p.write_bytes(data)
            os.utime(p, (st.st_atime, st.st_mtime))
    for s in strays:
        if s.is_dir():
            shutil.rmtree(s)
        elif s.exists():
            s.unlink()
    ok = r.returncode == 0 and pdf.is_file() and pdf.stat().st_mtime > before
    notes = sorted(set(re.findall(r"(?m)^leap-pdf: (.*)$", out)))
    missing = sorted(set(re.findall(r"Missing character: There is no (\S+)", out)))
    if not ok:
        LOGS.mkdir(parents=True, exist_ok=True)
        log = LOGS / (rel.replace("/", "-") + ".log")
        tex_log = folder / "index.log"
        log.write_text(out + ("\n\n===== index.log =====\n" + tex_log.read_text(errors="replace")
                              if tex_log.is_file() else ""), encoding="utf-8")
        print(f"FAILED   {rel}  ({took:.0f} s)  log: {log.relative_to(ROOT)}")
        why = [x.strip() for x in log.read_text(encoding="utf-8").splitlines()
               if re.search(r"^! |^Missing character|Error running filter|\.lua:\d+:", x)]
        for line in list(dict.fromkeys(why))[:4]:
            print("         " + line[:160])
        return False
    print(f"built    {rel}  {facts(pdf)}  ({took:.0f} s)")
    for n in notes:
        print("         note: " + n)
    if missing:
        print("         characters the fonts do not have: " + " ".join(missing))
    return True


def main():
    args = sys.argv[1:]
    force, check = "--force" in args, "--check" in args
    batch = None
    if "--batch" in args:
        batch = args[args.index("--batch") + 1]
        args.remove(batch)
    args = [a for a in args if not a.startswith("--")]
    if not shutil.which("quarto"):
        raise SystemExit("quarto is not on the PATH")

    if batch:
        import bloggerlib as B
        folders = [ROOT / r["new_path"] for r in B.read_tracker().values()
                   if r["batch"] == batch and r["new_path"]]
        if not folders:
            raise SystemExit(f"no articles in batch {batch}")
    elif args:
        folders = []
        for a in args:
            f = (ROOT / a.rstrip("/")).resolve()
            f = f.parent if f.name == "index.qmd" else f
            if not (f / "index.qmd").is_file():
                raise SystemExit(f"{a}: no index.qmd there")
            folders.append(f)
    else:
        folders = [q.parent for q in (ROOT / "posts").glob("*/*/*/index.qmd")]
    named = bool(args or batch)

    built = current = failed = 0
    done = []
    for folder in sorted(folders):
        rel = folder.relative_to(ROOT).as_posix()
        pdf = ROOT / "_site" / rel / "index.pdf"
        if not force and not stale(folder, pdf):
            print(f"current  {rel}  {facts(pdf)}")
            current += 1
            done.append(rel)
            continue
        if build(folder):
            built += 1
            done.append(rel)
        else:
            failed += 1
    print(f"\n{built} built, {current} already current, {failed} failed")
    if check and done:
        print()
        cmd = [sys.executable, str(ROOT / "scripts" / "check-pdfs.py")] + (done if named else [])
        failed += subprocess.run(cmd, cwd=ROOT).returncode != 0
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
