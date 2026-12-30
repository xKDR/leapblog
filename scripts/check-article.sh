#!/bin/sh
# Everything one article needs before it is published, in one command.
#
#   scripts/check-article.sh posts/2026/12/some-article
#
# Given the article's folder (its index.qmd, pictures and thumbnails), this:
#
#   1. checks the names and sizes of its files          (check-names.py)
#   2. checks that every author is in the registry, so
#      the citation is exact Chicago                    (check-citations.py)
#   3. checks the abstract                              (check-abstracts.py)
#   4. builds the article's web page                    (quarto render)
#   5. builds the PDF and checks it: no words lost,
#      nothing in the margins, and every label inside
#      the file (title, authors, abstract, keywords,
#      date, journal, address, language). Building it
#      also writes the PDF's address into the web page,
#      for Google Scholar                               (build-pdfs.py --check)
#   6. checks the labels Google Scholar and search
#      engines read on the built page                   (label-articles.py --check)
#
# Nothing is typed twice: every label, in the PDF and on the page, is made
# from the article's header. Every step runs even if an earlier one fails,
# and the last lines say which failed. Exit status 1 if any did.
#
# The one thing no script can do: open the PDF and read it once (PDF.md).
set -u

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

if [ $# -ne 1 ]; then
  sed -n '2,26p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
fi
ART=${1%/}
ART=${ART%/index.qmd}
if [ ! -f "$ART/index.qmd" ]; then
  echo "$ART: no index.qmd there" >&2
  exit 2
fi

# the project's own Python first, so Quarto and the scripts use it
if [ -x "$ROOT/.venv/bin/python" ]; then
  PATH="$ROOT/.venv/bin:$PATH"
  export PATH
  PY="$ROOT/.venv/bin/python"
else
  PY=python3
fi
command -v quarto >/dev/null 2>&1 || { echo "quarto is not on the PATH" >&2; exit 2; }
"$PY" -c "import yaml" 2>/dev/null || {
  echo "This Python has no PyYAML. Use the project's own (.venv), or put a Python that has it first on the PATH." >&2
  exit 2
}

FAILED=""
step() {
  title=$1
  shift
  printf '\n== %s ==\n' "$title"
  if ! "$@"; then
    FAILED="$FAILED
  $title"
  fi
}

step "1. names and sizes of the files" "$PY" scripts/check-names.py "$ART"
step "2. authors and citation" "$PY" scripts/check-citations.py
step "3. abstract" "$PY" scripts/check-abstracts.py
# --no-clean: the rest of the built site, and its PDFs, stay where they are
step "4. the web page" quarto render "$ART/index.qmd" --to html --no-clean
step "5. the PDF, built and checked" "$PY" scripts/build-pdfs.py "$ART" --check
step "6. labels on the web page" "$PY" scripts/label-articles.py --check

printf '\n'
if [ -n "$FAILED" ]; then
  printf 'NOT READY. These steps failed:%s\n' "$FAILED"
  exit 1
fi
echo "READY, as far as a script can tell."
echo "Now open _site/$ART/index.pdf and read it once: a script cannot see an"
echo "awkward page break, a picture too small to read or an oddly divided table."
