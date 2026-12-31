# Naming manual

Every URL this site mints is a permanent commitment. Names are **derived,
not invented**: two people naming the same thing must produce the same
name. Published names never change (a rename after publication requires an
`aliases:` entry, allowed but exceptional).

`scripts/check-names.py` checks everything on this page. Run it before a
commit; it reads and never renames.

## Principles

1. Lowercase ASCII letters, digits and hyphens only. Never spaces,
   underscores, uppercase or unicode in a file name, a folder name or a URL.
2. **One folder per piece of content holds everything it owns** (text,
   figures, thumbnails, data, references). The URL mirrors the folder path.
3. **The folder carries the identity, the file name carries the role.** Inside
   an article's folder a file is `index.qmd`, `thumbnail.png`, `refs.bib`,
   never `my-slug-thumbnail.png`. The same role has the same name everywhere.
4. No dates, version numbers, initials or words like `final` and `new` in a
   name. Git keeps the history.
5. Files and folders starting with `_` are build infrastructure, never
   content (`_quarto.yml`, `_metadata.yml`, `_template.qmd`, `_cache/`).

## An article's folder

`posts/YYYY/MM/slug/`, where YYYY/MM is the month of publication.

| File | Name | Rule |
|---|---|---|
| The article | `index.qmd` | always |
| Thumbnail, square | `thumbnail-square.png` | PNG, 1600 x 1600. The picture the site shows, everywhere |
| Thumbnail, wide | `thumbnail.png` | PNG, 1600 x 900. For link-preview cards only. Named in the front matter as `image: thumbnail.png` |
| Figure | `NN-short-description.ext` | two digits, in order of first appearance: `01-cpi-trend.png`, `02-state-shares.png` |
| The same figure in a second form | same name, other extension | `03-buildout.gif` on the web, `03-buildout.png` for the PDF |
| Panels of one figure | the figure's number, each its own description | `06-ulsan-before-after.png`, `06-wolfsburg-before-after.png` |
| Data behind the article | `data/short-description.csv` | `data/` is the only folder an article may contain |
| References | `refs.bib` | |
| PDF | `index.pdf` | built by Quarto, never committed |

- Figures sit beside `index.qmd`, not in a subfolder.
- The number is the figure's number in the article (Figure 3 is `03-…`), so a
  file can be found from the page and the page from a file.
- A figure's description says what it shows in two to five words. It is not
  the caption and not the variable name in the code.
- Both thumbnails are required. There is no tall one any more. How to make them, and what they must
  look like, is in `prompts/thumbnails/README.md`.
- Thumbnails sent outside the repository travel in a folder or zip named with
  the slug. Their own names do not change.
- Working files (thumbnail options, drawing scripts, drafts) live in
  `_cache/`, which git ignores, never in the article folder. A thumbnail's
  are in `_cache/thumbnails/slug/`: `option-a.png`, `option-b.png`,
  `option-c.png`, `options.json`, `options.png` (the sheet a person chooses
  from), and, for a real picture, `sources/` and `sources.json`.
- A thumbnail that starts from someone else's picture has its credit in the
  front matter, on one line: `thumbnail-credit: "..."`.

**Slug rules:** 3 to 8 words from the title; drop stopwords (the, a, of, and);
no dates (the folder carries the date); no abbreviations that will not be
obvious in ten years. `scripts/new-post.py` derives slugs automatically.

An announcement is the same: `announcements/YYYY/MM/slug/` with `index.qmd`
and, if it has a picture, both thumbnails.

## Everything else

| Thing | Pattern | Example |
|---|---|---|
| Article URL | `/posts/YYYY/MM/slug/` | derived from the folder |
| Author page | `authors/firstname-lastname.qmd`: the name as bylined, lower case, hyphens; initials keep their letters (`k-p-krishnan`). Written by `scripts/make-authors.py`. | `authors/ajay-shah.qmd` |
| Author photograph | `authors/photos/firstname-lastname.jpg` (or `.jpeg`, `.png`): the same name as the page. Any size from 600 px on the short side, face near the middle. This is the file a person supplies. | `authors/photos/ajay-shah.jpg` |
| Author picture on the site | `authors/img/firstname-lastname.png`, 600 x 600. Made by `scripts/make-authors.py` from the photograph, or from the initials when there is none. Never supplied by hand. | `authors/img/ajay-shah.png` |
| Author registry | `authors/_authors.yml`: everyone's name and how it is cited | see `CITATIONS.md` |
| Migration tracker | `migration/tracker.csv`; later posts as `migration/additions/YYYY-MM-DD-slug.json` | see `MIGRATION.md` |
| Site page | flat at root or in its section folder | `about.qmd`, `authoring/submit-a-manuscript.qmd` |
| Icon | `assets/icons/what-it-shows.svg` | `assets/icons/magnifying-glass.svg` |
| Logo | `assets/logo/leap-variant.svg` | `assets/logo/leap-logo-white.svg` |
| Site image | `assets/images/what-it-is.png` | `assets/images/thumbnail-placeholder.png` |
| Stylesheet | `theme/leap-part.scss` | `theme/leap.scss`, `theme/leap-dark.scss` |
| Page script | `js/what-it-does.js` | `js/highlight-share.js` |
| Listing template | `ejs/what-it-lists.ejs` | `ejs/article-rows.ejs` |
| Repo script | `scripts/verb-noun.py` or `.sh`; a library other scripts import is `scripts/namelib.py` | `scripts/new-post.py`, `scripts/fetch-picture.py`, `scripts/thumblib.py` |
| Page filter | `theme/what-it-does.lua` | `theme/thumbnail-credit.lua` |
| Prompt | `prompts/topic/what-it-does.md` | `prompts/thumbnails/article-to-thumbnail.md` |
| CSS class | `leap-` then kebab-case | `leap-masthead-title` |
| Front-matter key | kebab-case | `image-square`, `thumbnail-credit`, `event-date`, `banner-kicker` |
| Topic (`categories`) | Title Case, the same spelling every time | `Public Finance` |
| Article title (`title`) | Sentence case: a capital on the first word, on the first word after a colon, and on proper nouns and acronyms; lower case everywhere else. The name of a book, a law or a conference keeps its own capitals | `Beyond pendency: Counting cases correctly` |
| Date | ISO, `YYYY-MM-DD` | `2026-11-23` |

## Kept as they came

These do not follow the rules, on purpose. The checker skips them.

- `assets/logo/official/`: the designer's original logo files, under their own names.
- `assets/fonts/`: font files keep the foundry's names.
- `js/vendor/`: third-party scripts.
- `README.md` and `NAMING.md`: documents named by convention.
- **Migrated posts:** their slugs come verbatim from Blogger. Keeping every old
  URL alive outranks a tidy name. This manual governs everything created after.

## Directory roles

```
posts/          articles (the journal's content, one folder per article)
announcements/  events, calls for papers (same folder convention)
authors/        author pages; _authors.yml, the registry; photos/ as supplied; img/ as shown
migration/      the tracker of every post of the old blog, and posts added since the export
authoring/      static how-to-publish pages
articles/       the all-articles listing page (page, not content)
theme/          SCSS + template partials (the design lives here, only here)
ejs/            listing templates (cards, rows, bands)
js/             page scripts; vendor/ for third-party ones
includes/       HTML fragments injected into every page (fonts, footer)
assets/         logo/ icons/ images/ fonts/: site-wide static assets
scripts/        repo tooling: new-post, new-thumbnail, fetch-picture, make-options-sheet, make-thumbnails, check-names, optimize-site
prompts/        prompts we reuse, one folder per job (thumbnails/)
_design/        design references and mockups; not part of the site
_cache/         working files and encoded images; ignored by git
```
