# How articles are cited

Every article ends with a "Cite this article" box and a BibTeX entry. The
citation is in **Chicago style, author-date** (*The Chicago Manual of Style*,
17th edition), in the form Chicago gives for an article in a magazine or
journal that is published online without volume and issue numbers.

## The form

> Singh, Ashok Pal, Karthik Suresh, and Susan Thomas. 2026. “Better Public
> Procurement for IT in India.” *The Leap Journal*, October 21, 2026.
> https://blog.theleapjournal.org/posts/2026/10/better-public-procurement-for-it-in/.

| Part | Rule | Example |
|---|---|---|
| Authors | The first author is inverted: family name, comma, given names. The others are in normal order. A comma after every name, and "and" before the last. | `Singh, Ashok Pal, Karthik Suresh, and Susan Thomas.` |
| Year | The year of publication, then a full stop. | `2026.` |
| Title | In double quotation marks, in headline style: capitals on the first, last and all main words. Quotation marks inside the title become single. The full stop goes inside the closing mark; a title that ends in a question mark takes no full stop. | `“Who Owns Frontier Technologies?”` |
| Journal | In italics, then a comma. | *The Leap Journal*, |
| Date | Month in full, day, comma, year. The year is repeated here: that is Chicago's form. | `October 21, 2026.` |
| Address | The article's full address, then a full stop. | `https://blog.theleapjournal.org/posts/…/.` |

More cases:

- **One author:** `Burman, Anirudh. 2026. “…”`
- **Two authors:** `Bordoloi, Animesh, and Prashant Narang. 2026. “…”` (the comma before "and" stays)
- **Two authors, the first not inverted:** `Surya Prakash B. S. and Kangan Upadhye. 2020. “…”` (no comma before "and": Chicago's comma is there only because the first name is turned round)
- **Four to ten authors:** all are named, in the article's order.
- **A body, not a person:** printed as written, never inverted: `The Leap Journal Editors. 2026. “…”`
- **In the text of another article:** `(Singh, Suresh, and Thomas 2026)`; four or more authors: `(Aggarwal et al. 2026)`.

## Names

How a name splits into given and family parts is the one thing a machine
cannot be trusted with ("Ashok Pal Singh" was coming out as "Pal Singh,
Ashok"). So the split is written down once per person, in
`authors/_authors.yml`, and every article's header is written from it.

- The family name is the part the person is listed under in their own
  published work. Usually the last word: `Shah, Ajay`.
- Initials go with the given name: `Krishnan, K. P.`; `Rao, M. Govinda`.
  Each initial has its full stop and a space after it.
- Middle names go with the given name: `Singh, Manish Kumar`.
- A hyphenated family name stays whole: `Zaveri-Shah, Bhargavi`.
- A name with no family name, only an initial after the given name, is not
  inverted and is printed as written: `Abhilash S.` (registry: `literal`).
- A person is cited as the article bylines them. Someone who has written
  under two forms of their name has an entry for each form, and both point
  to one author page (`page:`).
- When the split is a judgement, the entry carries a `confirm:` line saying
  what was assumed. `scripts/check-citations.py` lists these until somebody
  who knows the person removes the line.

## Articles that came from the old blog

They are cited as articles of *The Leap Journal*, with their address on this
site and the date they were first published on the old blog (in Indian time).
The old address still works: each article keeps it as an alias.

## How it is produced and checked

1. `posts/_metadata.yml` sets `citation: type: article-magazine` and the
   journal's name for every article. Quarto composes the citation and the
   BibTeX entry from the article's own title, authors and date.
2. An article's `author:` gives each name in parts, copied from the registry:

   ```yaml
   author:
     - name:
         given: Ashok Pal
         family: Singh
   ```

3. After the site is built, `.venv/bin/python scripts/check-citations.py`
   composes the citation a second time, on its own, from the header and the
   registry, and compares it character for character with the one on the
   page. It fails on any difference, and on any author who is not in the
   registry. `--fix` rewrites author names from the registry.
4. A new name is added to the registry before the article is converted or
   published. `prompts/citations/check-names.md` is the brief for checking
   how a person's name is listed in their own work.

## Not decided yet

- The reference lists inside articles. Migrated articles keep theirs exactly
  as the authors wrote them. Whether new articles must follow Chicago
  author-date for their references, and whether old lists are ever
  restyled, is on the list in `TODO.md`.
