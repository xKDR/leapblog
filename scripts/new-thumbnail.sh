#!/bin/sh
# Make the thumbnail for one article or announcement, with Claude Code.
#
#   scripts/new-thumbnail.sh posts/2026/12/some-article
#   scripts/new-thumbnail.sh posts/2026/12/some-article --print-prompt
#
# It starts Claude Code in this repository with the stable prompt
# (prompts/thumbnails/article-to-thumbnail.md) and the article. Claude draws
# four options, A to D, and waits. Answer with a letter and any changes; it
# then saves thumbnail.png, thumbnail-square.png and thumbnail-tall.png in the
# article's folder, adds the drawing to scripts/make-thumbnails.py and an
# entry to prompts/thumbnails/log.md, and runs scripts/check-names.py.
#
# Nothing is committed: look at the result, then commit it yourself.
# --print-prompt shows what would be sent to Claude and starts nothing.
#
# No Claude Code? Do it by hand: prompts/thumbnails/README.md says how.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROMPT="$ROOT/prompts/thumbnails/article-to-thumbnail.md"

usage() { sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
[ $# -ge 1 ] || usage

dir=${1%/}
dir=${dir%/index.qmd}
case "$dir" in "$ROOT"/*) dir=${dir#"$ROOT"/} ;; esac
show=${2:-}

case "$dir" in
  posts/[0-9][0-9][0-9][0-9]/[0-9][0-9]/?*|announcements/[0-9][0-9][0-9][0-9]/[0-9][0-9]/?*) ;;
  *) echo "error: give an article folder, like posts/2026/12/some-article" >&2; exit 2 ;;
esac
[ -f "$ROOT/$dir/index.qmd" ] || { echo "error: $dir/index.qmd does not exist" >&2; exit 1; }
[ -f "$PROMPT" ] || { echo "error: the prompt is missing: $PROMPT" >&2; exit 1; }

slug=$(basename "$dir")
work="_cache/thumbnails/$slug"

# the prompt proper is everything below the first rule in the file
body=$(sed '1,/^---$/d' "$PROMPT")

text="$body

---

Where things are, for this repository (these add to the prompt above and do not change it):

- The article is \`$dir/index.qmd\`. Read it, and look at its figures if that helps.
- Run Python with \`.venv/bin/python\`. Pillow and numpy are installed.
- Until an option is chosen, write only in \`$work/\` (create it): your drawing script and \`options.png\`. Put nothing in the article's folder yet.
- After step 4, stop and wait for my answer.
- In step 5, save the three files in \`$dir/\` under exactly these names: \`thumbnail.png\` (1600 x 900), \`thumbnail-square.png\` (1600 x 1600), \`thumbnail-tall.png\` (1200 x 1600).
- Then add the drawing to \`scripts/make-thumbnails.py\`: one function with a docstring saying what the picture shows, built with that file's Pixel or Clean helpers, and one line in ARTICLES, so that \`.venv/bin/python scripts/make-thumbnails.py --only $slug\` writes the same three files. Run it and confirm it does.
- Add an entry at the top of \`prompts/thumbnails/log.md\`, in the form of the ones already there.
- Run \`.venv/bin/python scripts/check-names.py $dir\` and fix anything it reports.
- Do not commit. Finish by telling me the alt text and which files changed."

if [ "$show" = "--print-prompt" ]; then
  printf '%s\n' "$text"
  exit 0
fi

command -v claude >/dev/null 2>&1 || {
  echo "error: Claude Code (the 'claude' command) is not installed." >&2
  echo "       Make the thumbnail by hand instead: see prompts/thumbnails/README.md" >&2
  exit 1
}

cd "$ROOT"
exec claude "$text"
