# The two-line summary (`description`)

Every article has a `description` in its header. It is the two lines a
reader sees under the title in every list of articles on the site, and the
text a search engine or a shared link shows under the headline. Its job is
to tell someone who has not opened the article what it is about and what it
found, so they can decide whether to read it.

It used to be the article's first sentence. First sentences set a scene
("Public institutions do not face a market test."); they do not say what
the article does. So the journal writes this line, as it writes the
abstract where the authors wrote none. It is never part of the article's
text.

## What to write

Read the whole article first (and its abstract). Then write one or two
sentences that give:

1. **The subject, concretely**: the place, the institution, the law, the
   data. "Delhi's two private distribution companies", not "the power
   sector".
2. **The finding or the argument**: what the article shows or proposes,
   with its main number where it has one.

## Rules

- **140 to 200 characters**, counting spaces. This is what fits in two
  lines of a list and in a search result. Count it; do not guess.
- **One or two full sentences**, ending in a full stop. No question, no
  teaser ("Here's why..."), no colon leading into nothing.
- **Say the thing directly.** Not "This article examines...", not "The
  authors argue that...", not "we find". Write "Half of India's 72
  distribution companies publish no outage data."
- **True to the article.** Every number, name and claim is in the article
  and is right. Nothing the article does not say. If the article's own
  numbers disagree with each other, use none of them.
- **Do not repeat the title.** The title sits directly above; add to it.
- **Plain words.** Spell out an abbreviation the title has not already
  explained, unless it is a household name in India (RBI, SEBI, GST).
- No em dashes. No semicolon chains. Indian English spelling, as the
  article uses it. Sentence case.
- In the header it is one double-quoted line:
  `description: "..."` (a `"` inside it is written `\"`). Do not fold it.

## Examples

Title: *A review of outage reporting by Indian DISCOMs*
> Half of India's 72 electricity distribution companies publish no outage
> data, and the rest measure outages in different ways. The case for one
> reporting format and independent checks.

Title: *How courts choose arbitrators*
Shape to follow: who chooses, what the data are, what pattern they show.

Title: *Is Kerala really credit-deficient?*
Shape to follow: the common claim in a few words, then what the numbers
say instead.

A book review: the book and its author in a few words, then the reviewer's
verdict or main point. A reply or comment on a draft law: what the law
would do, then the main objection or suggestion.

## Check

`scripts/check-abstracts.py` reports a `description` that is too short or
too long, that does not end in a full stop, or that carries a number the
article does not have.
