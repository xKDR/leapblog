# To do

What is left to do on the Leap Journal website. Add to it; when a thing is
done, delete its line.

- **The big list**: the features and decisions, set down on 2026-12-31. Each
  says where things stand now and what comes next.
- **Smaller things**: loose ends, by area, below the big list.

## The big list

A suggested order: what readers need on the day the site opens (7, 11, 12),
then what lets other people publish without help (3, 4, 14), then the rest.

### 1. Authors and the home page

Show authors better, and make the home page more useful.

- Now: 86 author pages. The Authors page lists the 15 people with five or
  more articles; everyone else's page is still there and linked from their
  articles. No one has a photograph yet, and some have no role or bio.
- Built (2027-01-01): the final design from the design canvas, on every page:
  home, article, Articles list, Authors, author, announcements, authoring, and
  the phone pages. Section 18 of `theme/leap.scss`.
- Built (2026-12-31), home page: it opens on the newest article (picture,
  title, summary, authors, topics), then its first paragraphs with an "About
  the author" box; "Continue reading" unfolds the whole article in place. Then
  six latest articles with topic tags, and the announcement with its picture.
  `scripts/open-home.py` and `js/unfold-article.js`. The carousel is gone.
- Built (2026-12-31), after an article: recommended articles, more by the
  author and more on a topic. `scripts/relate-articles.py`, with
  `scripts/articlelib.py` choosing the articles.
- [ ] Look over the choices made without you on the home page: the article is
      fetched on the click; the unfolded text ends after the author note and
      footnotes; folding returns to the start of the text. ("Fold the article"
      stands only at the end: the owner, 2027-01-01.)
- [ ] Decide what else a reader should be able to do from the home page: browse
      by topic, find an author, see what is most read, search, subscribe.
- [ ] Collect photographs and bios. The author page already has a place for
      both.

### 2. Being found: search engines and AI answers (SEO and AEO)

Understand exactly how it is done, and what is still missing. SEO is being
found in Google. AEO is being quoted by ChatGPT, Claude or Google's AI
answers.

- Now: every article has a summary, labels for Google and Google Scholar, a
  PDF address, one official web address, and old blog links that lead to the
  new page. `scripts/label-articles.py` writes them and checks them.
- [ ] Write a two-page plain guide: what each label is, who reads it, how to
      see it on a page.
- [ ] Add `llms.txt`, a short map of the site for AI tools.
- [ ] Decide whether AI companies may train on the articles.
- [ ] After launch: sign up with Google Search Console and Bing, and ask
      Google Scholar to list the journal.

### 3. Learn to add an article by hand

- Now: the steps are in `README.md` ("Publishing an article").
  `scripts/new-post.py` starts an article and `scripts/check-article.sh`
  checks it.
- [ ] Add one article from start to finish without Claude, and write down
      every place where the steps are unclear.
- [ ] Fix the steps, then have a second person try.

### 4. Tutorials and videos for everyone

- Now: written guides only, and they are for people who know the project.
- [ ] List who needs what: authors, editors, whoever runs the site.
- [ ] Short screen recordings: add an article, make a thumbnail, fix a
      mistake, publish.
- [ ] Decide where they live (see 7). Needs 3 to be done first.

### 5. Pictures and posts for social media

From each article, make what goes on X, LinkedIn, Instagram and WhatsApp.

- Now: every article has a square and a wide picture, a link shows a card
  with the wide one, and article pages have share buttons. Nothing makes a
  ready post.
- [ ] Design one template: picture, title, authors, logo. Sizes for each
      network.
- [ ] A script that makes the images and a draft caption for each article.
- [ ] Decide who posts, and from which accounts.

### 6. Speed: everything lighter

- Now: pages are small (the home page is 13 KB before pictures). The weight
  is in the chart library (4.8 MB), the formula library (2.3 MB) and the
  stylesheet (about 90 KB, twice: day and night). Charts and formulas load
  only on pages that have them, with the loading mark meanwhile.
- [ ] Measure ten pages on a slow phone and write the numbers down.
- [ ] Typeset formulas when the site is built, so readers download no formula
      library.
- [ ] Use a smaller chart library, or build one with only our chart types.
- [ ] Cut unused rules from the stylesheet; send only one theme at first.
- [ ] Set a limit for each page, and a check that fails when it is crossed.
- [ ] Shorten the build (about 4 minutes) and the PDFs (about 40), before the
      other 1,721 articles arrive.

### 7. About and Authoring pages; the blog and the material about it

- Now: About, Instructions for Authors and Submit a Manuscript hold joke
  gibberish that says it needs a rewrite (2027-01-02), so nobody takes it for
  the real copy. The text from before is in git (`git show 2ec7772:about.qmd`,
  and the same for the two in `authoring/`) and on the old blog. Guides for editors sit in the project folder, not on the site.
- [ ] Decide what is for readers (the journal), what is for authors (how to
      write and submit), and what is for the team (how it all runs), and where
      each lives.
- [ ] Rewrite `about.qmd`. It still says "The Leap Blog" in places.
- [ ] Rewrite the authoring pages (instructions, submission, syndication,
      design patterns). Decide whether they become one.

### 8. Prompts on the website

Let authors check their own draft before they send it.

- Now: prompts for the abstract, the summary, the thumbnail and author names
  are in `prompts/`. None is public.
- [ ] Choose which to publish: style, logic, references, abstract, summary,
      numbers that disagree.
- [ ] Test each on five published articles before it goes up.
- [ ] One page, with a copy button for each prompt.

### 9. Let people connect their AI assistant (MCP)

MCP is a standard plug. With it, a reader's own AI assistant could search the
journal, read an article and cite it properly.

- Now: nothing.
- [ ] First, the cheap part: publish each article as plain text, and one file
      that lists them all.
- [ ] Then a small server with three tools: search, read, cite.
- [ ] Decide where it runs and who pays for it. A website of ready-made pages
      cannot host it alone.

### 10. Listen to the article

A play button that reads the article aloud.

- Now (2027-01-02): two voices, George and Lily, made once on our own computer
  at no cost and stored as MP3s. `AUDIO.md` is the guide. One article is
  recorded. The player is being built with the new design.
- Tables are announced, not read; formulas are short or pointed to; footnotes,
  captions and references are left out.
- [ ] Open a Cloudflare account for the MP3s (`AUDIO.md`, Where the MP3s live).
- [ ] Check how every author's name is said (`audio/pronunciation.yml`).
- [ ] Record the rest, newest first. All of them take about 36 hours of
      computer time and 3.5 GB.
- [ ] Try it on a real iPhone and Android phone with the screen locked.
- [ ] Ask authors whether they agree to it.

### 11. Subscribe, and each article as an email

- Now: the form on `subscribe.qmd` is a placeholder and saves nothing. The
  page says the list will live on our own server, with listmonk (free mailing
  software). The old mailing list still runs.
- [ ] Decide where addresses are stored: our own listmonk server, or a paid
      service. The page promises "never with a marketing company", so a paid
      service means changing that promise.
- [ ] Design the email: whole article, or summary and link?
- [ ] Send it when an article is published, after a person approves it.
- [ ] Confirm-by-email on sign-up, and unsubscribe in one click.
- [ ] Move the old list over.

### 12. Analytics

- Now: **the new site has none.** The old blog still carries a Google
  Analytics tag, but of the older kind (UA-123347560-1), which Google stopped
  in 2023, so it records nothing.
- [ ] Decide what we want to know: what is read, from where, how far down,
      PDF downloads, searches, sign-ups.
- [ ] Choose the tool: Google Analytics 4 (free; needs a cookie notice for
      some readers) or a lighter one without cookies.
- [ ] Find out who holds the old Google account and whether past figures were
      saved.
- [ ] Add it before launch, so counting starts on the first day.
- [ ] A one-page guide to reading the figures.

### 13. What to read next

- Now: nothing at the end of an article.
- [ ] Settle the logic. A first version: same topics, then similar text, then
      same author, with a push for newer pieces. Worked out when the site is
      built, so it is fast and tracks no one.
- [ ] Clean the topic list first (see Migration, below): the suggestions are
      only as good as the topics.
- [ ] Look at the suggestions for twenty articles by eye before it goes live.
- [ ] Later, add what is most read, once 12 is running.

### 14. From an author's draft to a published article

How a draft comes in, becomes a correct `index.qmd`, and is checked before
the PDF is made and before it is published.

- Now: `scripts/check-article.sh` checks one article from end to end (file
  names, authors, citation, abstract, summary, page, PDF, search labels) and
  ends READY or NOT READY. Drafts arrive by email and are converted by hand.
- [ ] **Submission**: the owner chose a form with a file upload on Submit a
      Manuscript (2027-01-01). It is a placeholder until this is settled: where
      the files go, who is told, size limits, and spam.
- [ ] **Draft to QMD**: a converter for Word, Google Docs, LaTeX and Markdown,
      with a prompt for what a script cannot do. The words must not change;
      check them as the migration does.
- [ ] **Header**: one prompt that drafts topics, abstract, summary and author
      entries together, for the editor to correct.
- [ ] **More checks**: formulas typeset on the page and in the PDF; tables fit
      a phone and a page; figures have captions and alt text; links work;
      references are complete; numbers in the text agree with the tables.
- [ ] **Rules for authors**: a one-page checklist, and the same checks as a
      command they can run.
- [ ] **Run the checks by themselves** on every change sent to GitHub, so that
      nothing goes live with a fault.
- [ ] **Approval**: the author sees a private preview and says yes before it
      is published.

## Smaller things

### Pages to rewrite

- [ ] **Subscribe** (`subscribe.qmd`): the copy needs writing.
- [ ] **Footer line**: "A place for original work in law, economics and policy."
      Check that this is the line we want. It is also the site description
      in `_quarto.yml` and the line under "Articles".
- [ ] **How to cite**: a public page that explains the citation style to
      readers and authors. The rules are written in `CITATIONS.md`.

### Migration from the old blog

The process is in `MIGRATION.md`; the state of every post is in
`migration/tracker.csv`.

- [ ] Articles: batches of ten, newest first. 110 of 1,831 are done; 1,721 are left.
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

### Site

- [ ] **Broken links**: crawl the whole built site and list every link that
      no longer works, both to other sites and between our own pages. For
      each one: find the correct address, or replace it, or remove the link.
      The old articles will have many (they link to pages from 2005 onwards).
      This changes published text, so by the rule in `MIGRATION.md` it is
      done afterwards and on purpose, with a list of what was changed. There
      is no script for the crawl yet.
- [ ] At archive scale the Articles page needs its own index file and
      full-text search (it reads the rows in the page today).
- [ ] `_brand.yml` and `theme/_leap-tokens.scss` still name colours law,
      economics and policy.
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
- [ ] A control for text size: the first ideas were turned down (2026-12-31).
      Find a place that is not the top bar, nor beside the share buttons.
- [ ] Headings and menu items are in title case ("Latest Articles",
      "Instructions for Authors") while article titles are in sentence case.
      Decide.
- [ ] The Articles list shows no summaries on phones. Decide whether it should.
- [ ] The public test site (`leap-journal-test.netlify.app`) is temporary:
      decide when it comes down.
