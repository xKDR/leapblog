# The article PDFs

Every article has a PDF beside its web page, at the same address with
`index.pdf` on the end. The "Download PDF" button on the article opens it.
The PDF is typeset by LaTeX from the same `index.qmd` as the web page:
nobody makes it by hand, and nobody edits it.

## How a PDF looks

Like an academic paper, and like nothing else. It is the standard LaTeX
`article` layout in Computer Modern, the type of a paper written in LaTeX.
None of the web site's look is carried over: no house fonts, no yellow, no
running head.

- **Page.** A4, 11 pt, a text block 140 mm wide. Paragraphs are indented and
  justified, with no space between them. The page number is at the foot, in
  the middle.
- **First page.** Centred, as `\maketitle` sets it: the title, the authors
  side by side, the date. Then the abstract under the word "Abstract". How
  to cite the article is a note at the foot of the first page, with no
  number, beginning "Cite as:". No keywords are printed (the user's choice,
  2026-12-30): the article's topics are in the file's metadata only.
- **Abstract.** Every article with an abstract prints it: the authors' own
  (`abstract:`), or failing that the journal's (`editors-abstract:`), the
  same choice the web page makes.
- **Contents.** An article with three sections or more has a table of
  contents after the abstract, listing sections and subsections with their
  page numbers. A shorter article has none.
- **The journal's logo** is above the title, 6 mm high. It is the only
  branding, and the user chose to keep it (2026-12-30). To print none, empty
  the `\leaplogo` command in `preamble.tex`.
- **Sections are numbered**: 1, 1.1, 1.1.1. The exceptions are in "How a PDF
  is made" below.
- **Figures** are centred with "Figure 1: ..." beneath. **Tables** are in
  the paper's own type, a size smaller, with a rule above, below and under
  the header and no vertical rules; the caption is above.
- **Links** are live. Those inside the paper are black; those to the web
  and to references are a dark blue that prints as dark grey.
- **Footnotes** are at the foot of the page under a short rule. Quotations
  are indented on both sides.

## How a PDF is made

`posts/_metadata.yml` gives every article two formats, `html` and `pdf`.
The `pdf` part points at these files in `theme/pdf/`:

| File | What it does |
|---|---|
| `preamble.tex` | The whole layout: page, fonts, figures, tables, notes, references. |
| `before-body.tex` | The first page: logo, title, authors, date, "Cite as" note, abstract, contents. |
| `leap-logo.pdf` | The logo, as a drawing LaTeX can place (made once from `assets/logo/leap-logo.svg`). |
| `title.tex` | What the file says about itself: title, authors, subject, keywords, language, address. |
| `leap-pdf.lua` | Reads the article and does what a stylesheet cannot (the list below). |
| `chicago-author-date.csl` | The style of a formatted reference list: Chicago author-date, 17th edition. |

`leap-pdf.lua` calls `shrink-image.py` for the pictures. Neither changes an
article's words.

- **First page.** The title is the largest text and comes first; the authors
  are directly under it; then the date; then the abstract. Google Scholar
  reads a PDF in this order, so the order is fixed.
- **Cite as.** The Chicago author-date citation of `CITATIONS.md`, written
  by the same citation engine and style file as "Cite this article" on the
  web page. It names the journal and gives the article's address.
- **Headings.** An article on the web starts its headings at any level and
  may skip one. Each heading is given the level its place implies (the top
  ones become sections), and LaTeX numbers them. No heading is numbered
  where the author numbered them by hand ("1. ...", "II. ..."), or where
  fewer than two would take a number. "References", "Acknowledgements", an
  appendix and anything after the reference list never take one.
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
- **Tables.** Each table gets the type size (10 pt down to 7.2 pt) and the
  column widths at which it fits the text block. Room goes first to the
  entries, so a column of short entries stays on one line and a long
  heading wraps instead. A heading across several columns, and a cell that
  runs down several rows, are counted. A short table stays on one page; a
  long one breaks and repeats its header. A table too wide for the page at
  the smallest size (about thirteen columns of figures) is set on a page
  turned sideways. A heading over several columns is centred over them. A
  caption numbered by hand and set wholly in bold is printed once, as typed.
- **Small notes.** A note marked `::: {.leap-small-note}` is set in footnote
  size. Under a table, the two are kept on one page.
- **Numbers.** Only a table with a `{#tbl-...}` label is numbered, as on the
  web page. Any other table keeps its caption as the author typed it ("Table
  3a: ...") and is not counted.
- **A heading above a table or figure card** moves to the next page with it,
  and is not left at the foot of the page before.
- **The end.** The author note is set in italics before the references,
  wherever it is in the source, and is never left alone at the top of a
  page. The reference list is headed "References"; a source heading of
  "References:" or "References." counts as that heading.
- **Long addresses.** A web address typed as plain words (in a reference
  list, say) may break after a slash, a dot, a hyphen or an underscore, so
  it does not run into the margin.
- **Code.** The code of an executed chunk is folded on the web page and left
  out of the PDF (`echo: false` in `posts/_metadata.yml`). Code written to
  be read (a fenced block that is not executed) is printed.

Type: Computer Modern throughout (see "Fonts").

## What a PDF says about itself

A search engine, Google Scholar, a reference manager and an AI assistant
each read a PDF in their own way. The file answers all of them.

**Inside the file** (written by `theme/pdf/title.tex` from the article's
header; nothing is typed twice):

| Field | Value | Read by |
| --- | --- | --- |
| Title | the article's title | Google Search shows it as the title of the result; it is the name of the browser tab |
| Author | every author, in order | reference managers (Zotero, Mendeley) |
| Subject / description | the abstract printed on the first page; the one-line description where there is none | search engines, AI assistants |
| Keywords | the article's topics (in the metadata only; not printed on the page) | search engines, reference managers |
| Date | the date of publication | reference managers |
| Publication and publisher | The Leap Journal, a journal | reference managers |
| Address | the article's web address, as identifier and as URL | anything that wants the source |
| Language | English, India (en-IN) | screen readers, search engines |
| Creator | The Leap Journal and its address | anyone opening the file's properties |

Each is written twice, in the two places a PDF keeps such facts: the Info
dictionary (what `pdfinfo` prints) and the XMP packet (the newer form:
Dublin Core and PRISM, the vocabularies libraries and publishers use).
The file also has bookmarks for its sections, opens with its title in the
window bar, and every link in it is live.

**On the page**, because Google Scholar reads the page and says nothing of
the fields above: the title first and largest, the authors on their own
line under it, the full date on a line by itself, the abstract, a citation
of the article at the foot of the first page, and a list headed
"References". The text is real text (searchable, copyable), every font is
embedded and none is a Type 3 font, and the file is under 5 MB. Those are
the rules of Scholar's inclusion guidelines.

**On the web page**, where Scholar looks first: `citation_pdf_url` in the
head of the article's page points to the PDF in the same folder, beside
`citation_title`, `citation_author` and the date. Scholar then takes the
title, authors and date from those tags and uses the PDF for the full text
and the references. The page's structured data (schema.org
`ScholarlyArticle`) names the PDF too. `scripts/label-articles.py` writes
both.

Three things Scholar asks for that the PDFs do not do, and why:

- A title of 24 pt and authors of 16 to 23 pt. Ours are 17 pt and 12 pt,
  the sizes of a standard LaTeX paper. Scholar uses sizes only to guess a
  title when a PDF has no tagged web page pointing to it; ours all have
  one.
- Numbered references ("1.", "[1]"). Ours are Chicago author-date, which is
  the journal's citation style (`CITATIONS.md`).
- Nothing else: the remaining rules are met and `check-pdfs.py` tests them.

## A new article: one command

```sh
scripts/check-article.sh posts/2026/11/my-slug
```

Given the article's folder, this checks its file names, citation and
abstract, builds the PDF and checks it, builds the web page and checks the
labels on it, and ends with READY or NOT READY. Nothing about the PDF or
its labels is typed by hand: all of it is made from the header of
`index.qmd` (title, authors, date, abstract, description, topics), and the
checks fail if a field the labels need is missing. Then read the PDF once.

The sections below are the parts of that command, for working on many
articles or on the layout itself.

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

- the article's header has a title, an author, a date and an abstract (the
  labels are made from these);
- it exists, and is 5 MB or less;
- every font is embedded, and none is a Type 3 font;
- what it says about itself is right, in both places (see "What a PDF says
  about itself"): title, every author in order, abstract, keywords, date of
  publication, journal, publisher, language and address;
- the text a machine takes out of it has no character that stands for
  nothing;
- the first page begins with the title, then the authors;
- "Cite as", the note at the foot of the first page, is the exact Chicago
  citation: the one `check-citations.py` composes, and the one on the built
  web page;
- an article with an abstract has it on the first page, and no "Keywords"
  line is printed;
- each page number in the table of contents is the page its heading is on;
- the reference list is headed "References";
- **no words are lost**: every paragraph, heading, caption, table cell, list
  item and footnote of the article is found in the text of the PDF;
- every currency and mathematical sign in the text is there (a font without
  the rupee sign would drop it without a word);
- every numbered table and figure has the number it has on the web page;
- two figures side by side in a table are not run together into one;
- nothing is printed in the margins, no text runs down into the page
  number, and no page before the last is left almost empty.

A stretch shorter than about three words that cannot be found is printed as
a line beginning `look:` and does not fail the check; so is an article with
no topics, whose PDF then carries no keywords (two today). Otherwise there are none today;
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
- **`abstract:` in the header**, if the authors wrote one. Where there is
  none, the journal's `editors-abstract:` is printed (see
  `prompts/abstracts/README.md`).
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
- **No letters the fonts lack.** Computer Modern covers Latin scripts.
  Ticks, Greek letters and mathematical signs it lacks are taken from Latin
  Modern Math, the rupee sign from Spectral, a cross from JetBrains Mono.
  Devanagari and other Indian scripts are in none of them: a character no
  font has stops the build and is named in the error, rather than vanishing
  from the page. A word in another script needs a font added to
  `preamble.tex` first.

## What a machine needs

- Quarto 1.8, and LaTeX with LuaLaTeX. `quarto install tinytex` is enough:
  Quarto fetches the LaTeX packages the first time they are missing (on a
  new machine the first PDF is slow for that reason). To fetch them
  beforehand: `tlmgr install luatexbase selnolig fvextra luacode hyperxmp
  etoolbox pdflscape caption microtype lm lm-math babel-english
  hyphen-english`.
- Know that when a LaTeX run fails, Quarto first updates every package of
  its TinyTeX and tries again. On a slow connection that takes a long time.
  `quarto render -M latex-auto-install:false` turns it off.
- Python with Pillow, for resampling pictures. Without it the build still
  works, says so, and uses the pictures as they are, which can put a PDF
  over 5 MB.
- For `check-pdfs.py`: poppler (`pdfinfo`, `pdftotext`, `pdffonts`,
  `pdftoppm`).

## Fonts

Computer Modern, in its OpenType form: Latin Modern Roman for the text,
Latin Modern Sans and Mono beside it, Latin Modern Math for formulas. These
come with every TeX installation (the `lm` and `lm-math` packages), so
nothing is kept in the repository for them and every machine sets the same
page.

Two files in the repository stand in for signs Computer Modern does not
have: `assets/fonts/Spectral-Regular.ttf` (the rupee sign; it is the web
page's text font) and `assets/fonts/pdf/JetBrainsMono-Regular.otf` (a
cross). `assets/fonts/pdf/README.txt` gives the licence. The rupee sign is
therefore a shade different in cut from the letters around it.

Loretta, the web page's title font, is not used in the PDFs at all.

## Known limits

- **Interactive (Plotly) charts are still pictures in the PDF**, drawn by
  `use_plotly()` in `theme/charts/leaptheme.py` when Quarto runs the
  article for its PDF. This needs the `kaleido` package and a Chrome on the
  machine. The words in such a chart are set in the machine's sans-serif,
  because Chrome only knows installed fonts. An article
  that draws a Plotly chart without `leaptheme.use_plotly()` gets one line
  in its place, with the article's address. A matplotlib chart is printed
  as it is.
- A table is never moved away from where it is written, so a short table
  that does not fit at the foot of a page leaves white space above it.
- Charts keep the colours and type they have on the web page: only the
  page around them is the plain paper.
- A table of long sentences in six columns is set in small type (7.2 pt).
- **The PDFs are not "tagged".** A tagged PDF also marks, inside the file,
  what is a heading, a paragraph, a list, a table, and gives pictures a
  description; screen readers use this. LaTeX can now do it
  (`\DocumentMetadata{tagging=on}`), and a trial on one article worked, but
  it moved lines in lists, dropped two of the metadata fields above, and
  is still called experimental by the LaTeX team. The user chose to leave it
  off (2026-12-30).
- **No licence or copyright line** is written into the files, because the
  journal has not stated one. When it has, `pdfcopyright` and
  `pdflicenseurl` in `theme/pdf/title.tex` carry it.
- **A search engine may list the PDF as well as the web page.** To tell it
  the web page is the one to show, the server must send a `Link:
  <address>; rel="canonical"` header with each PDF. That is set where the
  site is hosted, not in this repository.
- The section numbers are the PDF's own: the web page does not number its
  headings, so "section 3" in a PDF has no counterpart on the web.
