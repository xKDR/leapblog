# Naming manual

Every URL this site mints is a permanent commitment. Names are **derived,
not invented** — two people naming the same thing must produce the same
name. Published names never change (a rename after publication requires an
`aliases:` entry, allowed but exceptional).

## Principles

1. Lowercase ASCII letters, digits and hyphens only — never spaces,
   underscores, uppercase or unicode in any file name or URL.
2. **One folder per piece of content holds everything it owns** (text,
   images, data, PDF). The URL mirrors the folder path.
3. Files and folders starting with `_` are build infrastructure, never
   content (`_quarto.yml`, `_metadata.yml`, `_template.qmd`).

## The scheme

| Thing | Pattern | Example |
|---|---|---|
| Article | `posts/YYYY/MM/slug/index.qmd` | `posts/2026/12/welcome-to-the-new-leap-journal/index.qmd` |
| Article URL | `/posts/YYYY/MM/slug/` | derived from the folder |
| Article image | `NN-short-description.ext`, in order of appearance | `01-cpi-trend.png` |
| Thumbnail | `thumbnail.png` in the article folder (16:9) | referenced by `image:` |
| Article PDF | `slug.pdf` in the article folder | arrives with the PDF pipeline |
| Article data | `data/` inside the article folder | `data/cpi-monthly.csv` |
| Citations | `refs.bib` in the article folder | arrives with the ingestion pipeline |
| Announcement | `announcements/YYYY/MM/slug/index.qmd` | `announcements/2026/07/cross-border-flows-conference/` |
| Author page | `authors/firstname-lastname.qmd` | `authors/ajay-shah.qmd` |
| Site page | flat at root or in its section folder | `about.qmd`, `authoring/submit-a-manuscript.qmd` |
| Theme/code | kebab-case | `theme/leap.scss`, `scripts/new-post.py`, `ejs/article-cards.ejs` |

**Slug rules:** 3–8 words from the title; drop stopwords (the/a/of/and); no
dates (the folder carries the date); no abbreviations that won't be obvious
in ten years. `scripts/new-post.py` derives slugs automatically.

**Migrated posts are grandfathered:** their slugs will come verbatim from
Blogger (URL preservation outranks naming beauty); this manual governs
everything created after.

## Directory roles

```
posts/          articles (the journal's content, one folder per article)
announcements/  events, calls for papers (same folder convention)
authors/        author pages
authoring/      static how-to-publish pages
articles/       the all-articles listing page (page, not content)
theme/          SCSS + template partials (the design lives here, only here)
ejs/            listing templates (cards, bands)
includes/       HTML fragments injected into every page (fonts, footer)
assets/         logo/ images/ fonts/ — site-wide static assets
scripts/        repo tooling
```
