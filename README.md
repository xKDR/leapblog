# The Leap Journal — website

The Quarto source of [The Leap Journal](https://blog.theleapjournal.org)
(law, economics, policy — by [XKDR Forum](https://xkdr.org)). The full
migration strategy, architecture and feature roadmap live in the private
planning repo (`xKDR/memex`); the design is the
[Leap-Website Figma file](https://www.figma.com/design/xXPYjdMjY1ePAfcJelANQw/Leap-Website).

## How this repo works

There is no CMS and no database: **the files are the database.** Every
article is one folder (`posts/YYYY/MM/slug/`) holding one `index.qmd`
(front matter = the metadata record) plus its images and data.
[Quarto](https://quarto.org) renders the whole tree into a static site.
Naming is law — see `NAMING.md`.

## Publishing an article

```sh
git pull
python3 scripts/new-post.py "Title of the article" --author "Your Name"
#  → posts/2026/12/title-of-article/index.qmd
#  write the article; figures are 01-short-description.png, 02-… beside it
#  fill in the header: authors, abstract, description, topics (the PDF, the
#  citation and every label for Google Scholar and search are made from it)
#  a new author goes into authors/_authors.yml first (CITATIONS.md)
scripts/new-thumbnail.sh posts/2026/12/title-of-article
#  → Claude makes three options on one sheet; the author picks one; it saves the two thumbnails
#  set draft: false
scripts/check-article.sh posts/2026/12/title-of-article
#  → checks names, citation and abstract; builds the PDF and checks it;
#    builds the page and checks its labels. It ends READY or NOT READY.
#  open _site/posts/2026/12/title-of-article/index.pdf and read it once
quarto preview       # look at the home page, Articles and the article
git add -A && git commit -m "New post: title" && git push
```

`check-article.sh` is the whole standard in one command: given the
article's file, it makes the PDF and proves that the PDF and the web page
carry the right labels. `PDF.md` says what those labels are.

No Claude Code on your machine? `prompts/thumbnails/README.md` has the
by-hand route: the same prompt, pasted into Claude, and the same two files.

## Other guides

- `MIGRATION.md`: moving the old blog here, ten articles at a time; `migration/tracker.csv` is the sheet.
- `CITATIONS.md`: how articles are cited (Chicago, author-date) and how names are split.
- `NAMING.md`: what every file is called.
- `PDF.md`: how each article's PDF is made, built and checked, and what an author supplies for it.
- `AUDIO.md`: how articles are recorded, read aloud in two voices.
- `TODO.md`: what is known to be unfinished.

## Layout

```
_quarto.yml        site config (nav, theme, formats)
index.qmd          homepage (the newest article opens on it, latest articles, announcement band)
posts/             articles — one folder per article (see NAMING.md)
announcements/     events and calls for papers
articles/ authors/ authoring/ about.qmd subscribe.qmd    section pages
theme/leap.scss    the entire design, as tokens + rules (from Figma)
theme/partials/    custom title block (the split article header)
ejs/               listing templates (article cards, announcement band)
includes/          fonts + the black site footer
assets/            logo, placeholder images
scripts/           new-post.py scaffolder
```

## Design notes

- Tokens come from the Figma design system page; the extraction record is
  `design/design-tokens.md` in the planning repo. Do not invent values —
  add tokens in `theme/leap.scss`.
- **Fonts:** Spectral + Public Sans load from Google Fonts. Headings are
  designed in **Loretta** (Nova Type Foundry, commercial): once licensed,
  put the woff2 files in `assets/fonts/` and add `@font-face` rules in
  `theme/leap.scss`; until then Spectral Medium stands in.
- Square corners everywhere. Warm white `#FFFEFA`, warm black `#161615`,
  brand yellow `#FFCE00`.

## Still to come (tracked in the planning repo)

Blogger archive migration (aliases preserve every old URL) · citable
working-paper PDFs + Google Scholar tags · Giscus comments · GA4 ·
author pages · advanced search · listmonk newsletter · GitHub Pages +
Cloudflare deployment.
