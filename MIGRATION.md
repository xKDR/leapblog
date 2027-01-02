# Moving the old blog here

The old blog has 2,193 posts. They come across in **batches of ten
articles, newest first**, and nothing counts as moved until it has passed
every check below and somebody has read it on the page.

- The state of every post: `migration/tracker.csv` (opens in any spreadsheet).
- The source: the Google Takeout under `reference material for claude/old
  leap materials/`, plus one file per later post in `migration/additions/`.
- How names are cited: `CITATIONS.md`. What is still undecided: `TODO.md`.

## The rule

The text is the published post. It is converted by machine and never
retyped, summarised or corrected. If a post has a mistake, the mistake comes
too; corrections are an editorial decision, made afterwards and on purpose.
The journal's abstract (step 7) is the one thing written fresh. It sits in
the article's header, in its own field, and is no part of the text.

## One batch

Run everything from the repository folder, with `.venv/bin/python`.

1. **Deal the batch.** `scripts/blogger-inventory.py --batch 10` gives the
   next batch number to the ten newest articles that have none.
2. **Names.** Every author must be in `authors/_authors.yml` before
   conversion (the converter stops and names anyone missing). For a new
   name, use the brief in `prompts/citations/check-names.md`.
3. **Convert.** `scripts/blogger-convert.py --batch N`.
4. **Check against the old post.** `scripts/blogger-verify.py --batch N`
   compares every word, link, picture, table, list item and table header with
   the Blogger post, and looks for empty headings, dead in-page links, stray
   asterisks and unbreakable superscripts, and must end "10 of 10 the same". A difference is fixed in the article, or
   explained in the tracker's `notes`.
   Never run two conversions or checks at the same moment: each writes the
   whole tracker when it ends, and the later one would undo the earlier.
   Look at every picture for private people's names, numbers, signatures and
   codes (land records, identity papers, letters) and cover them (see
   `cover` below).
5. **Read each article once** in `quarto preview`: headings in the right
   order, tables with the right header row, each figure with its caption,
   the closing author note in italics, references folded under "References".
6. **Thumbnails.** `scripts/new-thumbnail.sh posts/YYYY/MM/slug` for each
   (see `prompts/thumbnails/README.md`).
7. **Abstracts.** An article whose authors wrote no abstract gets one from
   the journal: 100 words or less, written with the prompt in
   `prompts/abstracts/`, and put in `editors-abstract:` (never in
   `abstract:`, which is the authors' text and is checked in step 4). See
   `prompts/abstracts/README.md`.
   Every article also gets the journal's two-line summary in
   `description:`, 140 to 200 characters, written with
   `prompts/abstracts/article-to-summary.md`. It is the line shown under the
   title in every list and in search results, and it replaces the first
   sentence the converter put there.
8. **Authors.** `scripts/make-authors.py` writes pages for any new authors.
9. **Build and check.** `quarto render`, then
   `scripts/check-citations.py` (every citation exact),
   `scripts/check-names.py` (every file named by the rules) and
   `scripts/check-abstracts.py` (every article has an abstract, and each of
   the journal's is in length, in voice and true to the article's numbers).
10. **PDFs.** `scripts/build-pdfs.py --batch N --check` builds each article's
   PDF and checks it (no words lost, nothing in the margins, the citation
   exact, the labels Google Scholar reads). Then look through each PDF once:
   the check cannot see an awkward table or a half-empty page. See `PDF.md`.
11. **Tick the sheet.** The scripts fill `converted`, `text_checked`,
   `images_done`, `citation_checked` and `pdf_checked`. A person fills
   `thumbnails` and `reviewed`.

## What the converter does, and only this

- "by A, B and C." becomes the article's `author:`, each name in the parts
  the registry gives.
  A first paragraph that is only names, two or more of them linked to their
  old author pages, is the same line written without "by". So is one that is
  only names and ends in a full stop, with one of them linked.
- The date is the Blogger date in Indian time. The old address is kept as an
  alias, so old links keep working.
- The old labels become topics (`categories`), in Title Case, without the
  `author: …` labels.
- A post that opens with an "Abstract" heading has that text as its
  abstract. Otherwise the converter writes none (the journal's own is added
  in step 7, in a field of its own), and `description` is the article's own
  first sentence, a placeholder until the journal's two-line summary
  replaces it in step 7.
- The lowest heading level in the post becomes a section heading.
- Pictures are fetched at full size into the article's folder, numbered in
  order. A line "Figure N: …" beside a picture becomes its caption, and the
  file is named after it; "Table N: …" beside a table becomes the table's
  caption. The words do not change.
- A table with no header cells has its first row taken as the header (noted
  in the tracker, to be looked at).
- The closing lines about the authors become the author note, at the end of
  the post or set off by empty lines just above the references. A last paragraph with nothing
  before it to set it off is taken only if it says who the authors are or
  whom they thank.
- Styling the old blog put on a table (`style="font-size: 90%"`, `<style>`
  blocks, even when mistyped) is dropped: it is not the article's, and the
  site would print it as words.
- The lines the old blog drew in a table with `<hr>` are dropped, with any row
  that held nothing but a line: left in, the whole table is lost.
- Other table HTML is read as a browser reads it: a column list shorter than
  the table, an empty row left open, a second heading block half way down,
  and a centred line written inside the table (moved above it). Where the
  first row is taken as the header and one of its cells reaches down, the
  header is that many rows.
- What the author commented out was never published and is left out.
- HTML that is broken the way the old blog often broke it is read as a
  browser reads it: a stray `<p>` around a list item or inside a table is
  dropped, as are `<span>`s between list items; paragraphs written between two
  items go with the item above; a link and its italics closed in the wrong
  order are closed in the right one.
- A line break or tab inside a link's address is taken out, as a browser does.
  A space stays and is written `%20`; the checker reads both sides that way.
- A post broken in a way no rule mends has a file in `migration/repairs/`:
  the broken piece of HTML and what it should have been, tags only, with
  the reason. The converter applies it first; the checker still compares
  the article with the untouched post.
  The same file may hold `addresses` (a link that could never work as typed,
  such as one with no `http://`, and the address that was meant) and `cover`
  (boxes painted over private people's names and numbers in a picture, before
  it is saved). A repair may move a table's own words, as when two captions
  become one; the checker allows that only if not one letter is added or lost.
- A closing heading "Bibliography" is renamed "References", the name this
  site uses. It is the only wording the converter changes, and the checker
  expects exactly that.
- Converting an article again (`--redo`) keeps the header fields finished by
  hand: the journal's abstract, the two-line `description`, a thumbnail's
  credit and any key the converter never writes; the title, always; and the
  topics of a post the old blog gave none.
- Rows of header cells at the top of a table are its header. Two such rows
  where the second only finishes the last column's name are one. Any other header two rows
  deep is written as a grid table, which can hold it.
- A first row that is one cell across the table, reading "Table N: ...", is
  the table's caption; a row all in bold under it is the header.
- A table's own `<caption>`, or a "Table N:", "Figure N:", "Fig N:" or
  "Fig. N:" line beside its table or picture (in a list item too), is the
  numbered caption. Where the post's numbers do not run 1, 2, 3, the line is a plain caption, word for word.
- A picture with no caption is still put in a figure, so that it is framed.
- Line breaks just inside the end of bold or italics are moved outside, and an
  asterisk set bold on its own is left plain: otherwise asterisks are printed.
- A `<sup>`, `<sub>` or `<small>` holding a sentence or more is not a
  superscript: it is a small note (class `leap-small-note`). So is the note the
  old blog set between a table's caption and the table (`table-note`), which
  goes under the table.
- A table row with nothing in any cell (a spacer) is dropped.
- An empty heading is dropped; a paragraph inside a heading does not undo it.
- A place a link in the same post points to (a footnote) keeps its name.
- A lone line reading "References", "Reference" or "References:" is the
  heading of the closing list.
- The old blog's empty lines (and lines of non-breaking spaces) are not kept:
  a run of them is one paragraph break.
- A table used only to lay out pictures, each with its own "Figure N: ..."
  line, is not a table: each picture becomes a numbered figure.
- Marks a browser reads although they are typed wrong are read the same way:
  `&nbsp` with no semicolon, a bare `&`, a link tag typed twice, italics
  opened again inside italics, a list with nothing in it, column widths for
  fewer columns than the table has.
- "(1) and (2) cannot be ..." and "- C. S. Lewis" at the start of a paragraph
  are words, not the start of a list.
- On the page, every picture an author sent sits in the Leap frame with the
  logo, and its download carries the article's citation. Nothing is done to
  the picture itself.

## The tracker's columns

| Column | Meaning |
|---|---|
| `kind` | article, announcement, readings (the "Interesting readings" lists) or author-page. Only articles are dealt into batches. |
| `authors`, `author_source` | Who wrote it, and how we know: `byline`, `label` (an `author:` label), `account (unconfirmed)` (no byline: the Blogger account that posted it) or `none`. |
| `needs_care` | Things the converter does not handle by itself: footnotes, maths, embeds, code, styled text. |
| `batch`, `new_path` | The batch and the article's folder here. Batch 0 was done by hand before this process existed. |
| `converted` … `pdf_checked` | yes, no or n-a, set by the scripts. |
| `thumbnails`, `reviewed` | Set by a person. `reviewed` means somebody read the article on the page. |

## Old addresses

Other sites, papers and Google Scholar link to the old blog's addresses
(`/2026/10/some-post.html`). Each page here lists its old address under
`aliases:`. Quarto alone only forwards a reader's browser from it; Scholar
and most crawlers need a real redirect ("301, moved permanently"), which
Cloudflare gives from an uploaded list. Two scripts look after this.

- **After every batch**, with the checks of step 8:
  `scripts/check-redirects.py`. It prints how many of the 2,193 old
  addresses have a new page, lists the rest in
  `migration/old-addresses-without-a-page.csv`, and stops with an error if
  the tracker says an article was moved but no page claims its old address,
  or two pages claim the same one.
- **Before each upload to Cloudflare**, after `quarto render` (the render
  empties `_site`): `scripts/make-redirects.py`. It writes
  `_site/_redirects.csv`, one line per old address, in the form Cloudflare's
  Bulk Redirects take. Uploading the file is done by a person, in the
  Cloudflare dashboard. The list has to be made and uploaded again whenever
  a batch adds pages.
- **Once Cloudflare has the list, and after every later upload**:
  `scripts/check-redirects.py --live https://blog.theleapjournal.org`. It
  asks the site for each old address and confirms a 301 to the new page,
  and that the new page loads. Try `--limit 20` first. Not before the new
  site has taken the old blog's place: until then that address is Blogger.

The free Cloudflare plan holds 10,000 redirects; the old blog needs 2,196
(2,193 posts and its three pages).

## Not moved

Comments stay on the old blog for now. Announcements, the reading lists and
the old author pages are not articles; the author pages' one-line bios were
copied into the registry.
