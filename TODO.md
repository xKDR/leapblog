# To do

Things that are known to be unfinished. Add to it; strike a line by
deleting it when the thing is done.

## Pages to rewrite

- [ ] **About** (`about.qmd`): rewrite. It still says "The Leap Blog" in places.
- [ ] **Authoring**: rewrite all three pages (`authoring/instructions-for-authors.qmd`,
      `authoring/submit-a-manuscript.qmd`, `authoring/rules-for-syndication.qmd`; there is
      also `authoring/design-patterns-for-articles.qmd`).
      Decide whether they stay three pages or become one.
- [ ] **Subscribe** (`subscribe.qmd`): the copy needs writing.
- [ ] **Footer line**: "A place for original work in law, economics and policy."
      Check that this is the line we want. It is also the site description
      in `_quarto.yml` and the line under "Articles".
- [ ] **How to cite**: a public page that explains the citation style to
      readers and authors. The rules are written in `CITATIONS.md`.

## Migration from the old blog

The process is in `MIGRATION.md`; the state of every post is in
`migration/tracker.csv`.

- [ ] Articles: batches of ten, newest first. 1,831 articles in all.
- [ ] **Authors of 1,206 early articles** have no byline; the tracker assumes
      the Blogger account that posted them (`account (unconfirmed)`). Decide
      whether that is right before those batches.
- [ ] 15 articles have no author at all in the export (`author_source: none`).
- [ ] **Topics**: the old labels are carried over as they are. They need one
      clean-up list before the bulk of the archive arrives (public finance
      has nine spellings). Two batch-1 articles have no topics at all.
- [ ] **Names to confirm** in `authors/_authors.yml` (lines marked `confirm:`).
- [ ] **Author roles and bios**: many are blank; 39 came from the old blog's
      author pages and may be out of date.
- [ ] **Author photographs**: put them in `authors/photos/`, named like the
      author's page (`ajay-shah.jpg`), then run `scripts/make-authors.py`.
- [ ] Announcements (177) and "Interesting readings" (137): not articles.
      Decide what happens to each.
- [ ] Comments on old articles: left on the old blog for now, by decision.
- [ ] Reference lists inside articles: kept as written. Decide whether they
      are ever restyled to Chicago (see `CITATIONS.md`).
- [ ] Alt text for migrated pictures (a description for readers who cannot
      see them): not written by the converter.
- [ ] Old addresses of topic pages (`/search/label/X`) should lead to the
      Articles page filtered by that topic.

## Site

- [ ] At archive scale the Articles page needs its own index file and
      full-text search (it reads the rows in the page today).
- [ ] `_brand.yml` and `theme/_leap-tokens.scss` still name colours law,
      economics and policy.
- [ ] Phones have no light/dark switch.
- [ ] The demonstration article is still published; remove it or mark it a
      draft before launch.
- [x] PDFs of articles: every article has one, set as a plain academic
      paper in Computer Modern (the user's instruction, 2026-12-30), built by
      `scripts/build-pdfs.py` and checked by `scripts/check-pdfs.py`
      (see `PDF.md`).
- [ ] PDF decisions made without the user, to confirm: sections are numbered;
      "Cite as" is a note at the foot of the first page; the rupee sign comes
      from Spectral; a table of contents is printed from three sections up.
      (Settled by the user, 2026-12-30: the small logo above the title stays;
      no "Keywords" line is printed, the topics stay in the metadata.)
- [ ] PDFs and search: (1) the journal has no stated licence or copyright
      line, so none is written into the PDFs; (2) when the host is chosen,
      send a `Link: <article address>; rel="canonical"` header with each
      PDF so that search engines show the web page, not the PDF; (3) tagged
      PDFs (for screen readers) were tried and the user chose to leave them
      off (2026-12-30): nothing to do unless that changes. See "What a
      PDF says about itself" and "Known limits" in `PDF.md`.
- [ ] A picture with no caption stays where it is written in the PDF, so the
      page before a large one can end early. Giving the picture a caption and
      a `{#fig-N}` label lets it move and the text run on.
- [ ] "Why and when governments should lease land" heads its list "Sources",
      not "References"; Google Scholar looks for a references heading.
- [ ] In the Leap frame around a captioned picture, the enlarge button sits at the top right of the picture, not in the strip with download and share.
