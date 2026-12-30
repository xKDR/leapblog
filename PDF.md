# The article PDFs

Every article has a PDF beside its web page, at the same address with
`index.pdf` on the end. The "Download PDF" button on the article opens it.
The PDF is typeset by LaTeX from the same `index.qmd` as the web page:
nobody makes it by hand, and nobody edits it.

## How a PDF is made

`posts/_metadata.yml` gives every article two formats, `html` and `pdf`.
The `pdf` part points at five files in `theme/pdf/`:

| File | What it does |
|---|---|
| `preamble.tex` | The whole design: page, fonts, headings, figures, tables, notes, references. |
| `before-body.tex` | The first page: title, authors, date, journal, abstract, "Cite as", topics, in that order. |
| `title.tex` | What the file says about itself: title, authors, subject, keywords, language, address. |
| `leap-pdf.lua` | Reads the article and does what a stylesheet cannot (the list below). |
| `chicago-author-date.csl` | The style of a formatted reference list: Chicago author-date, 17th edition. |

`leap-pdf.lua` calls `shrink-image.py` for the pictures. Neither changes an
article's words.

- **First page.** The title is the largest text and comes first; the authors
  are directly under it; then the date and "The Leap Journal"; then the
  abstract. Google Scholar reads a PDF in this order, so the order is fixed.
- **Cite as.** The Chicago author-date citation of `CITATIONS.md`, written
  by the same citation engine and style file as "Cite this article" on the
  web page.
- **Things only a browser can show.** A GIF is replaced by the PNG of the
  same name beside it. A figure card keeps its title and notes. An HTML
  table becomes a table. Scripts and styles are dropped. An interactive
  (Plotly) chart is drawn as a still picture: `theme/charts/leaptheme.py`
  does this while the article's code runs for the PDF (see "Known limits").
- **Pictures.** Each is resampled for print into `_cache/pdf-images/`:
  photographs and satellite pictures as JPEG at about 150 dots to the inch,
  charts as PNG at about 220. The pictures in the article's folder are not
  touched. This is what keeps a PDF under 5 MB, the largest file Google
  Scholar will index.
- **Tables.** Each table gets the type size and column widths at which it
  fits the column, counting a heading that runs across several columns. A
  short table stays on one page; a long one breaks and repeats its header. A table too wide for the page at the smallest size
  (about thirteen columns of figures) is set on a page turned sideways.
- **The end.** The author note is set in italics before the references,
  wherever it is in the source, and is never left alone at the top of a
  page. The reference list is headed "References".
- **Long addresses.** A web address typed as plain words (in a reference
  list, say) may break after a slash, a dot, a hyphen or an underscore, so
  it does not run into the margin.
- **Code.** The code of an executed chunk is folded on the web page and left
  out of the PDF (`echo: false` in `posts/_metadata.yml`). Code written to
  be read (a fenced block that is not executed) is printed.

Type: Spectral for reading, Public Sans for tables, captions and labels,
JetBrains Mono for code, Latin Modern Math for the symbols of a formula.
The title and headings are in Loretta when its desktop files are present,
and in Spectral Medium otherwise (see "Fonts").

## Building

A plain `quarto render` builds every page and every PDF. That is what a
deploy runs, and nothing else is needed.

While working, build the PDFs alone. Put the project's Python first on the
`PATH`, so Quarto and the scripts use it:

```sh
export PATH="$PWD/.venv/bin:$PATH"
python scripts/build-pdfs.py posts/2026/11/my-slug    # one article (or several)
python scripts/build-pdfs.py                          # every article whose PDF is out of date
python scripts/build-pdfs.py --batch 2                # a migration batch
python scripts/build-pdfs.py --force                  # all of them again
LEAP_KEEP_TEX=1 python scripts/build-pdfs.py posts/2026/11/my-slug   # keep the LaTeX, in _cache/pdf-logs/
```

The PDF goes to `_site/posts/YYYY/MM/slug/index.pdf`, where the full build
puts it. An article is skipped when its PDF is newer than everything it is
made from. One article takes 10 to 30 seconds; all of them, about ten
minutes. Building one article leaves the rest of `_site/` as it was.

## Checking

```sh
python scripts/check-pdfs.py                          # every article
python scripts/check-pdfs.py posts/2026/11/my-slug    # one
python scripts/build-pdfs.py --check                  # build, then check
```

`check-pdfs.py` opens each PDF and fails (exit status 1) unless:

- it exists, and is 5 MB or less;
- every font is embedded;
- its Title, Author, Subject and Keywords are the article's title, authors,
  description and topics, and its metadata carries the article's address;
- the first page begins with the title, then the authors;
- "Cite as" is the exact Chicago citation: the one `check-citations.py`
  composes, and the one on the built web page;
- the reference list is headed "References";
- **no words are lost**: every paragraph, heading, caption, table cell, list
  item and footnote of the article is found in the text of the PDF;
- every currency and mathematical sign in the text is there (a font without
  the rupee sign would drop it without a word);
- two figures side by side in a table are not run together into one;
- nothing is printed in the margins, and no page before the last is left
  almost empty.

A stretch shorter than about three words that cannot be found is printed as
a line beginning `look:` and does not fail the check. There are none today;
if one appears, find the place in the PDF.

It cannot judge how a page looks: an awkward page break, a picture too small
to read, a table whose columns are oddly divided, a chart that should have
been a picture. **Read a new article's PDF once before it is published**, as
the web page is read.

## What an author supplies

- **A PNG still beside every GIF**, with the same name: `03-buildout.gif`
  and `03-buildout.png`. Without it the PDF shows the first frame of the
  GIF, which is rarely the frame worth printing.
- **A caption on every figure and table**, written as the template shows:
  `![Caption](01-name.png){#fig-1}` and `: Caption {#tbl-1}`. The site
  and the PDF number them, so the caption itself does not begin "Figure 1:".
  The PDF numbers what the web page numbers and nothing else: a picture
  with a caption but no `{#fig-N}` keeps its caption exactly as written
  (an old article's typed "Figure 1: ..." is printed once, not twice).
  A picture with no caption at all stays where it is written, so the page
  before a large one can end early.
- **`description:` in the header.** It becomes the PDF's Subject.
  `categories:` become its Keywords, unless the header has `keywords:`.
- **References, one of two ways.** Typed under `## References`: they are
  printed exactly as typed. Or kept in `refs.bib`, cited in the text as
  `@key` or `[@key]`, with `bibliography: refs.bib` in the header and an
  empty `## References` heading where the list goes: they are formatted in
  Chicago author-date, in the PDF and on the web page.
- **Nothing the PDF cannot print, without a fallback.** For a video, an
  embedded page or an interactive widget, put the web version in
  `::: {.content-visible when-format="html"}` and a still picture or a
  sentence in `::: {.content-visible unless-format="html"}`.
- **No letters the fonts lack.** Spectral and Public Sans cover Latin
  scripts and the rupee sign. Arrows, ticks, Greek letters and common signs
  they lack are taken from the code font. Devanagari and other Indian
  scripts are in none of them: a character no font has stops the build and
  is named in the error, rather than vanishing from the page. A word in
  another script needs a font added to `preamble.tex` first.

## What a machine needs

- Quarto 1.8, and LaTeX with LuaLaTeX. `quarto install tinytex` is enough:
  Quarto fetches the LaTeX packages the first time they are missing (on a
  new machine the first PDF is slow for that reason). To fetch them
  beforehand: `tlmgr install luatexbase selnolig fvextra luacode hyperxmp
  titlesec enumitem footmisc tcolorbox pdflscape fancyhdr caption microtype
  babel-english hyphen-english`.
- Know that when a LaTeX run fails, Quarto first updates every package of
  its TinyTeX and tries again. On a slow connection that takes a long time.
  `quarto render -M latex-auto-install:false` turns it off.
- Python with Pillow, for resampling pictures. Without it the build still
  works, says so, and uses the pictures as they are, which can put a PDF
  over 5 MB.
- For `check-pdfs.py`: poppler (`pdfinfo`, `pdftotext`, `pdffonts`,
  `pdftoppm`).

## Fonts

The PDF loads its fonts from files in the repository, never from the
machine, so every machine sets the same page. `assets/fonts/pdf/README.txt`
lists each file, where it came from and its licence.

**Loretta.** The licence held is the web licence: WOFF2 files, which LaTeX
cannot read, and which the licence does not allow to be converted to
another format or used as desktop fonts. So the PDFs set the title and
headings in Spectral Medium, the face the web page shows until Loretta has
loaded. With a desktop licence, put `Loretta-Medium.otf`,
`Loretta-MediumItalic.otf`, `Loretta-Bold.otf` and `Loretta-BoldItalic.otf`
in `assets/fonts/loretta/` (git ignores them) and build again: nothing else
changes.

## Known limits

- **Interactive (Plotly) charts are still pictures in the PDF**, drawn by
  `use_plotly()` in `theme/charts/leaptheme.py` when Quarto runs the
  article for its PDF. This needs the `kaleido` package and a Chrome on the
  machine. The words in such a chart are set in the machine's sans-serif,
  not Public Sans, because Chrome only knows installed fonts. An article
  that draws a Plotly chart without `leaptheme.use_plotly()` gets one line
  in its place, with the article's address. A matplotlib chart is printed
  as it is.
- A table is never moved away from where it is written, so a short table
  that does not fit at the foot of a page leaves white space above it.
- A very long abstract can push "Topics", or in the extreme "Cite as", from
  the first page to the second.
- A caption or a table set in Public Sans has no true italic: the upright
  is slanted.
