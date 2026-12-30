#!/bin/sh
# Make the thumbnail for one article or announcement, with Claude Code.
#
#   scripts/new-thumbnail.sh posts/2026/12/some-article
#   scripts/new-thumbnail.sh posts/2026/12/some-article --print-prompt
#
# It starts Claude Code in this repository with the stable prompt
# (prompts/thumbnails/article-to-thumbnail.md) and the article. Claude makes
# three options and puts them on one sheet, options.png, in
# _cache/thumbnails/SLUG/:
#
#   A  the place          a full scene, drawn
#   B  the real picture   an open-licence map, satellite view or old chart,
#                         recoloured, with the drawing on top (only when the
#                         article has a real place; otherwise a second scene)
#   C  the number         the finding as things you can count
#
# Then it waits. Send the sheet to whoever decides, and answer with a letter
# and any changes. It then saves thumbnail-square.png and thumbnail.png in the
# article's folder, adds the drawing to scripts/make-thumbnails.py and an
# entry to prompts/thumbnails/log.md, writes `thumbnail-credit` into the
# article's header if a real picture was used, and runs scripts/check-names.py.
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
- Before drawing, look at every picture in \`prompts/thumbnails/examples/\`. They are the level to reach: \`a-\` files are option A, \`b-\` files option B, \`c-\` files option C.
- Run Python with \`.venv/bin/python\`. Pillow and numpy are installed.
- Until an option is chosen, write only in \`$work/\` (create it): your drawing script, \`option-a.png\`, \`option-b.png\`, \`option-c.png\` (each 1600 x 1600), \`options.json\` and \`options.png\`. Put nothing in the article's folder yet.
- Draw with the helpers of \`scripts/make-thumbnails.py\`: Pixel, Fine (smaller pixels), Clean, Scene (pixels and clean shapes on one canvas) and Found (a real picture). Load it from your script with importlib, as a module; do not edit it yet.
- For option B, fetch the picture with \`.venv/bin/python scripts/fetch-picture.py $slug ...\` (run it with \`--help\`): \`place\` finds coordinates, \`satellite\`, \`terrain\`, \`outline\`, \`search\` and \`commons\` fetch, and \`credit\` gives the credit line. It refuses licences we cannot use. Look at what it fetched before drawing on it. Recolour and draw with \`scripts/thumblib.py\`, whose first lines give the recipe. If the fetch fails, say so and make B a second scene.
- For step 4, write \`$work/options.json\` and run \`.venv/bin/python scripts/make-options-sheet.py $slug\`, which lays out \`options.png\`; the top of that script shows the fields. Look at the sheet, then stop and wait for my answer.
- In step 5, save the two files in \`$dir/\` under exactly these names: \`thumbnail-square.png\` (1600 x 1600) and \`thumbnail.png\` (1600 x 900).
- Then add the drawing to \`scripts/make-thumbnails.py\`: one function with a docstring saying what the picture shows, and one line in ARTICLES with its paper and its way of drawing, so that \`.venv/bin/python scripts/make-thumbnails.py --only $slug\` writes the same two files. Run it and confirm it does.
- If a real picture was used, add its credit to the article's header as \`thumbnail-credit: \"...\"\` on one line, straight after the \`image:\` lines.
- Add an entry at the top of \`prompts/thumbnails/log.md\`, in the form of the ones already there. For a real picture, add a line \`- Picture from:\` with the source, its licence and the address in \`$work/sources.json\`.
- Run \`.venv/bin/python scripts/check-names.py $dir\` and fix anything it reports.
- Do not commit. Finish by telling me the alt text, the credit line if there is one, and which files changed."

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
