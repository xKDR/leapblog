# Checking how a name is cited

The brief for a person, or an agent, who checks new names before they go
into `authors/_authors.yml`. One job only: decide how each name splits into
given and family parts for a Chicago-style citation. `CITATIONS.md` has the
rules; read its "Names" section first.

---

You are checking how authors' names should be listed in a reference list.
For each name below, find out how the person is listed in their own
published work, and report the split. Do not guess from the name alone when
you can look it up.

Where to look, in this order:

1. The person's own papers: how the name appears in the reference lists of
   other people's papers that cite them, and on SSRN, RePEc/IDEAS, Google
   Scholar or ORCID.
2. Their institution's staff page.
3. Their byline in the article itself, including its closing author note.

For each name give:

- `given:` and `family:`, or `literal:` if the name has no family name (only
  an initial after the given name) or belongs to a body, not a person.
- One line on what you found and where. If sources disagree, say which you
  followed and why.
- `confirm:` if it is still a judgement, with what you assumed. Do not hide
  doubt: a wrong split is printed on every article the person has written.
- Whether the same person already has an entry under another form of the
  name (a maiden name, initials, a spelling). If so, name it: the two
  entries should share one author page.

Rules that settle most cases:

- Initials belong with the given name: `K. P.` + `Krishnan`.
- Middle names belong with the given name: `Manish Kumar` + `Singh`.
- A hyphenated family name stays whole.
- South Indian names that end in an initial (`Abhilash S`) are not
  inverted: `literal: Abhilash S.`
- Never change the spelling the article uses.

Names to check:

<list the names here, each with the folder of the article it is on>
