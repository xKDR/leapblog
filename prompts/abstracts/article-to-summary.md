# The two-line summary (`description`)

Every article has a `description` in its header. It is the two lines a
reader sees under the title in every list on the site, and the text a search
engine or a shared link shows under the headline. The journal writes it. It
is never part of the article's text.

Its job is to give the **gist**. Imagine a friend sees the title and asks,
"What's this one about?" You have read the article. You answer in two
sentences, and they want to read it. That answer is the summary.

## Find the gist first

Read the whole article. Before writing, answer three questions in your head:

1. **What is going on?** The puzzle, the quarrel, the thing in the world
   that made someone sit down and write this.
2. **What do the authors do about it?** Watch a factory rise from space. Read
   every order a court passed. Build a sensor. Take apart a law.
3. **So what?** The one thing a reader carries away.

Two sentences that hold these together are the summary. You will rarely fit
all three in full. Keep the one that makes this article different from
every other article, and let the rest go.

## Style

This is the journal's own house style, from its instructions for authors:
Strunk and White, Hemingway, Chandler. Simple words, simple sentences, short
sentences, direct language. A quiet, conversational voice.

- **Nouns and verbs.** Strip out adjectives and adverbs. If a word can go and
  the meaning stays, it goes.
- **Professional.** This is a research journal. Tell the story plainly, but not
  as a magazine would: no scene-setting for colour, no coyness about what was
  done.
- **Name the data or the method when it is what makes the article new**:
  satellite imagery, a sensor someone built, every order a court passed. Say it
  outright ("satellite imagery and nighttime lights", not "from space").
- **Things you can see**, before abstractions: farmland, a judge, a bounced
  cheque, a wind farm. Not "outcomes", "frameworks", "mechanisms",
  "implications".
- **People and institutions do things.** Active voice.
- **The authors' voice**: "we" where the article says "we" or has several
  authors, "I" where one author writes as "I". Use it when it helps ("we read
  the orders of two High Courts"), not in every summary.
- **No numbers, as a rule.** A figure without its setting tells a reader
  nothing. One number is allowed when it *is* the story and a stranger would
  feel its size at once. Never two. Say "most", "half", "one in nine" or
  "a handful" in words if the article supports it. Leave out dates unless
  the article is about that moment.
- **Quiet claims.** Say what was found and no more. No hype, no drama, no
  "shocking", "crucial", "key", "first", "rigorous".
- No em dashes or semicolon chains. British spelling. Spell out an
  abbreviation the title has not explained, unless every Indian newspaper
  reader knows it (RBI, SEBI, GST).

## Limits

- **140 to 200 characters**, counting spaces. Count; do not guess.
- One to three full sentences, the last ending in a full stop. A question may
  open a summary if the next sentence answers it or says how we go about it.
  Do not make a habit of it.
- Do not repeat the title. It sits directly above.
- Never "this article", "this paper", "the authors", "the study finds".
- **True.** Every claim is in the article. Do not sharpen a finding past what
  the article says. If the article says "suggests", do not write "proves".
- In the header it is one double-quoted line: `description: "..."`.

## Dry, and what to write instead

*The local economic effects of the Maruti Suzuki plant at Hansalpur*
- Dry: Satellite images show Gujarat farmland turn into a plant able to make a
  million cars a year. Nighttime lights show a spillover that was intense but
  concentrated within about four kilometres.
- Also rejected, as unprofessional: One of the world's largest car plants rose
  from a field in Gujarat, and suppliers, truck yards and Japanese inns
  followed. We watch from space, by day and by night.
- Gist, as the owner asked for it (the wider question, then the data, then the
  case): **We study how large capital investments reshape economic geography,
  using satellite imagery and project-level data to measure the spillovers of
  the Maruti Suzuki plant at Hansalpur, Gujarat.**

*Supply, stress and shortfalls: How India met its high electricity demand in
September 2026*
- Dry: India's power shortages in September 2026 were the highest since August
  2023, despite higher generation. They came when solar was low, as thermal
  and hydro ran near 90 per cent of capacity.
- Gist: **India made more electricity than the year before and still ran
  short. The trouble came in the hours when solar power fades and the other
  plants have little left to give.**

*How courts choose arbitrators*
- Dry: In 372 Bombay and Madras High Court orders, the court usually named the
  arbitrator, mostly a retired judge, and only 4.8 per cent gave any reason.
- Gist: **When a court picks the person who will settle a dispute, it seldom
  says why. We read the orders of two High Courts and find the same kind of
  person chosen: a retired judge.**

*How much renewable energy capacity does India have?*
- Dry: The Central Electricity Authority puts wind capacity in September 2026
  at 59.2 GW; project records show 31.3 GW.
- Gist: **The government says how much solar and wind power India has built,
  but not where each plant is. We set its totals beside satellite pictures and
  project records, and for wind they do not match.**

*Is Kerala really credit-deficient?*
- Dry: Money sent from abroad swells Kerala's bank deposits and lowers its
  lending ratio. Against residents' deposits alone, banks in the state have
  lent over 100 per cent since 2024.
- Gist: **Kerala's banks are said to lend too little. But much of the money
  they hold was earned abroad and sent home. Set it aside, and the shortage of
  credit goes away.**

What the dry ones share: they report results to someone who already knows
the question. The others tell a stranger what the question is.

A book review: what the book claims, then what the reviewer makes of it. A
comment on a draft law: what the law would do to people, then the objection.

## Before you finish

Read it aloud. Would a bright fifteen-year-old know what the article is
about? Would they want to open it? Is there a word you could cut?

`scripts/check-abstracts.py` reports a summary that is too short or too long,
does not end in a full stop, carries more than one number or a number the
article does not have, or uses a word the journal asks authors to avoid.
