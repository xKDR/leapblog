# Abstracts

Every article opens with an abstract of 100 words or less: the problem the
article takes up and its answer, with no detail the answer does not need.

| File | What it is |
|---|---|
| `article-to-abstract.md` | The prompt. This is the stable version: change the wording here and nowhere else. |
| `article-to-summary.md` | The rule for the two-line summary (`description`), below. |

## Two kinds of abstract

| Front matter field | Who wrote it | Shown as |
|---|---|---|
| `abstract:` | The authors. For an article brought over from the old blog it is part of the published text and is checked word for word (`scripts/blogger-verify.py`). | "Abstract", at the top of the article |
| `editors-abstract:` | The journal, from the article, with the prompt in this folder. It is written in the authors' own voice ("we" or "I", as the article has it), so the authors must see it. | "Abstract", at the top of the article, when the authors wrote none |

An authors' abstract of more than 100 words is cut to 100 or less by the
journal, in the authors' words and voice, and stays in `abstract:`. For an
article from the old blog, the abstract as published moves to
`abstract-as-published:` in the same front matter, so the word-for-word
check still has the original.

Whichever abstract the page shows also goes into the labels that Google
Scholar and search engines read (`scripts/label-articles.py`), and onto the
first page of the article's PDF.

An article with its authors' own abstract never shows the journal's. The two
fields are kept apart so that the old text stays exactly as published, and
so that anyone can tell which abstracts the authors have not yet seen.

## Writing one

1. Finish the article first.
2. Give `article-to-abstract.md` and the article's `index.qmd` to Claude (or
   paste both into any Claude chat) and ask for the abstract.
3. Put the paragraph in the front matter:

   ```yaml
   editors-abstract: >
     The paragraph, 100 words or less.
   ```

4. Run `.venv/bin/python scripts/check-abstracts.py`. It counts the words,
   looks for the words the journal asks authors to avoid, and checks that
   every number in the abstract is also in the article. A line that starts
   `LOOK` marks an abstract with more than three numbers: go back and ask
   whether each one carries the answer.
5. Send it to the authors with the proof. If they rewrite it, their version
   goes in `abstract:` and the `editors-abstract:` line is deleted.

## The two-line summary

Every article also has a `description`: the two lines under its title in the
lists on the site, and the text search engines and shared links show. It is
not the abstract and never part of the article's text. How to write it is in
`article-to-summary.md`. Write it with the abstract, at step 7 of
`MIGRATION.md`. It gives the gist, in the journal's house style, and not a
list of results. `scripts/check-abstracts.py` checks it: 140 to 200
characters, a full stop at the end, no dashes, not the article's first
sentence, one number at most, and no number the article does not have.
