# Leap Journal — Design System

A single reference for anyone (human, dev, or LLM) building or editing this site. It
covers brand, layout, components, and content voice, and states plainly where the
value is a code-level token versus a judgment call.

Leap Journal is a research publication in law, economics, and policy, run out of
Sane Difference for the Isaac Centre for Public Policy at Ashoka University. It
publishes working papers, comments on bills, and short data-driven arguments,
organised into three verticals: **Law**, **Economics**, **Policy**. The site is
built in **Quarto**.

Two companion files exist alongside this one and are not duplicated here:
- `leap-dataviz-style-guide.html` — full chart/data-visualisation spec.
- `leap-brand-foundation/` (`_brand.yml`, `_leap-tokens.scss`, `leap-fonts.scss`,
  `README.md`) — the code-level brand tokens this document describes in prose.

---

## 1. How this maps to Quarto

Quarto does not read this markdown file directly. It reads two things:

- **`_brand.yml`** — native Quarto brand support. Colour palette and typography
  live here once; the whole site inherits from it.
- **SCSS theme files** — everything `_brand.yml` doesn't cover: spacing,
  component layout, motifs, breakpoints. Wired into `_quarto.yml`:

```yaml
format:
  html:
    theme:
      - brand              # reads _brand.yml
      - leap-fonts.scss    # Loretta @font-face (self-hosted)
      - leap-theme.scss    # component styles (not yet built — see §6)
```

This document is the intent layer. Every value below with a token name (e.g.
`$policy`, `color.palette.law`) already exists in the brand foundation files and
should be referenced, not restated with a new hex. Where this doc gives layout or
component guidance with no token yet, that's because component SCSS
(`leap-theme.scss`) hasn't been built — see §6 for what's outstanding.

---

## 2. Brand tokens

### Colour

> **Editorial decision, 2026-12-30 (highlighted text):** yellow keeps its
> jobs as line, button, burst and hover. Words that are picked out and stay
> picked out (a search match, a selected passage) are sand `#F1E9D6`, the
> beige of the thumbnail papers, over a yellow line. `theme/leap.scss` 15n.

> **Editorial decision, 2026-12-30 (chart colours; overrides the colour
> section of the dataviz guide):** charts use the thumbnail family, not the
> six bright brand colours. Ink leads; then clay `#843C35`, mist `#518FC2`,
> sage `#228161` and sand `#9F873A`, each with a mid and a pale shade (the
> pale shades are the thumbnail papers). A chart reaches for another shade
> before another colour. Yellow only marks the finding: one band, bar or dot
> a chart. The values, the order and the checks are in
> `theme/charts/leaptheme.py`. Lines, gridlines and type still follow the guide.

> **Editorial decision, 2026-12-29 (overrides the paragraphs below):** the
> journal is interdisciplinary and does not sort, label or colour-code
> articles by Law, Economics and Policy. Peach, jade, sky and their tints
> carry no discipline meaning. In the interface use ink, paper and Leap
> yellow only; keep the other colours for charts and illustrations. Browse
> by topic (`categories`), never by vertical.

Three verticals, each with a base and a dark shade for emphasis:

| Role | Token | Hex |
|---|---|---|
| Law | `law` / `law-dark` | `#FF5F57` / `#87270E` |
| Economics | `economics` / `economics-dark` | `#13A555` / `#003F24` |
| Policy | `policy` / `policy-dark` | `#00B7E2` / `#002668` |
| Brand accent (Leap yellow) | `leap` | `#FFCE00` |
| Background | `white` | `#FFFEFA` |
| Text | `black` | `#161615` |
| Secondary text | `grey` | `#8E8E88` |
| Tints (bands, highlights) | `cream` / `blush` / `mint` / `ice` | `#FFF9E0` / `#FED2D1` / `#BFF9D8` / `#C4F7FF` |

Rules:
- **`leap` yellow is furniture only** — accents, highlights, logo. Never body
  text or links; it fails contrast on the light background.
  <!-- OPEN QUESTION: the observed pages show Subscribe/Submit buttons in
       solid yellow with black text. That's a large filled surface, not a
       small accent — confirm with the client whether button fills are an
       intentional exception to "furniture only," since it's currently the
       single largest use of yellow on the site. -->
- **Vertical colour is the "information system"** — where a page or element
  belongs to Law/Economics/Policy, use its colour. This carries meaning when
  the logo isn't present (e.g. category banners, tag pills). The observed
  pages show this only lightly (grey tag pills on the article page reading
  "Monetary Policy," "Electricity," "Procurement" — not yet colour-coded to
  vertical). Confirm whether pill colour-coding by vertical is intended, since
  the data viz guide treats vertical colour as structural.
- `primary` semantic role is `policy` (sky) — used for links and active states.
- `secondary` semantic role is `grey`.

### Typography

| Role | Family | Notes |
|---|---|---|
| Display / headings | Loretta → Spectral → Georgia, serif | Loretta is paid, self-hosted, **web license unconfirmed** — see §7. Weight 500 (Medium), line-height 1.1. |
| Body | Public Sans, system-ui, sans-serif | Weight 400, line-height 1.55. |
| Monospace | Public Sans, ui-monospace | Used sparingly (code blocks in working-paper excerpts). |

Spectral and Public Sans are Google Fonts, fetched automatically by Quarto — no
action needed. Loretta needs the license and self-hosted `.woff2` files before it
can go live (see §7); until then Spectral silently stands in and nothing breaks.

Observed type usage across pages:
- Page titles (e.g. "About Leap Journal," "Articles," "Authors") — large serif,
  left-aligned, sits directly under a soft cream/tan header band.
- Article titles in cards and on the article page itself — serif, tighter
  line-height, wraps to 2–3 lines.
- Body copy — sans-serif throughout, generous line-height, justified in the
  original brand manual reference but the observed pages read as left-aligned,
  not justified.
- Byline and date — small, grey, sans-serif, sits directly under the title.
- H3 subheadings inside articles ("What the data shows," "Why extensions are
  common") — serif, medium weight, no numbering, no eyebrow label above them.

---

## 3. Layout system

### Page shell (every page)

```
┌─────────────────────────────────────────────┐
│ [Logo] Leap Journal   About Articles ...  [Subscribe]  ← nav, persistent
├─────────────────────────────────────────────┤
│                                               │
│              page content                    │
│                                               │
├─────────────────────────────────────────────┤
│ [Logo] Leap Journal                          │
│ tagline / mission line                       │
│ About | Articles | Authors | Announcements   │
│ Instructions | Submit | Subscribe | Rules    │
│ Designed with [heart] by Sane Difference     │  ← black footer, every page
└─────────────────────────────────────────────┘
```

- **Nav**: logo + wordmark left, links centre/right (About, Articles,
  Announcements, Authors, Authoring dropdown), Subscribe as a filled yellow
  button, right-aligned, visually distinct from the text links. Persistent
  across all pages.
- **Footer**: black background (`black` `#161615`), white text, wordmark, one-line
  mission statement, then a two-column link list (About/Articles/Authors/
  Announcements | Instructions for Authors/Submit a Manuscript/Subscribe/
  Rules of Syndication), "Designed with ♡ by Sane Difference" at the bottom.
  Identical content and structure on every page observed.
- **Header band**: most interior pages (About, Announcements, Articles,
  Authors, Instructions, Rules, Submit, Subscribe) open with a soft cream/tan
  band containing the page title (large serif, left-aligned) and often a
  small line-art icon on the right (a megaphone for Announcements, a document
  for Authors/Instructions, a lightbulb for Submit, an envelope for
  Subscribe). The Home and Article pages do not use this band — they open
  straight into a hero instead.

### Breakpoint behaviour

Two breakpoints observed: desktop (~1000px+ content width) and mobile
(~350–400px). Behaviour that changes between them:

| Element | Desktop | Mobile |
|---|---|---|
| Nav | Full link row + Subscribe button, all visible | Collapses to hamburger icon + search icon; logo remains |
| Article/list cards | Image left, text right (2-column) | Image stacked above text (1-column) |
| Article body | Two-column layout in places (body text + sidebar chart) | Single column, chart moves inline below its paragraph |
| Footer link columns | 4 columns across | 2 columns, stacked |
| Author/Articles grid | 3-column card grid | 1-column stacked list |

No tablet-specific behaviour was observed in the supplied pages — only two
breakpoints exist in the reference material. Treat anything between them as an
open design decision, not a documented one.

### Page inventory

| Page | Purpose | Distinct structural elements |
|---|---|---|
| Home | Landing / latest content | Hero (large image + headline + standfirst), "Latest Articles" grid (4 cards), Announcements callout band (cream background, bordered), repeated article grid below it, "Read all articles" / "See all authors" CTAs |
| Articles | Full article listing | Sort-by + Tags filter row, paginated card grid |
| Article (single) | One published piece | Title, byline, "THE GIST" abstract box, Download PDF button, tag pills, full body with inline H3s and inline chart, "Read More" related-articles strip at the end |
| Announcements | Conference/CFP listing | Same card grid pattern as Articles, but items are announcement-type (dates, venue, mode) rather than papers |
| Authors | Author directory | 3-column grid of author cards (photo, name, designation) |
| Author (single) | One author's page | Bio block at top (photo right, bio text left, social icons), then that author's articles in the same grid pattern as Articles |
| About | Static/editorial | Cream header band, split hero (image left, title+standfirst right), long-form body |
| Instructions for Authors | Static/editorial | Long-form body with numbered tests, an FAQ accordion at the end (collapsed by default) |
| Rules for Syndication | Static/editorial | **Content is currently identical to Instructions for Authors** — same four tests, same FAQ. Flag to the client: this looks like a placeholder/copy-paste, not a finished distinct page. |
| Submit a Manuscript | Form | Two-field name row, email field, file upload button, submit button (filled yellow) |
| Subscribe | Form | Same form pattern as Submit, different copy, no file upload |

---

## 4. Components

### Article/announcement card
Image (fixed aspect, currently placeholder grey), title (serif, 2–3 lines),
byline (all authors listed, comma-separated, "and" before the last), date
(grey, small, below byline). Repeats identically in every list context (Home,
Articles, Announcements, Author page). No hover state, no card border in the
observed desktop mockups — cards are separated by whitespace/thin dividers
only.

### The Gist / abstract box
Appears only on the single-article page. Bordered box, label "THE GIST" in
small caps, followed by the same copy used as the page's meta description.
Sits directly below the byline, above "Download PDF."

### Tag pills
Small rounded-rectangle pills, grey background, appear below the Download PDF
button on the article page (e.g. "Monetary Policy," "Electricity,"
"Procurement"). Not yet colour-coded to vertical in the observed mockups —
see the open question in §2.

### Inline chart
Charts appear inline within article body copy, framed by a title line and a
one-sentence subtitle/context line above the chart, and a sourcing/definitions
line below it. This matches the conventions already fixed in the data viz
style guide — defer to that document for exact chart construction, this file
only confirms placement: charts break the two-column article layout to
full-width on desktop, and sit inline in the single column on mobile.

### FAQ accordion
Used on Instructions for Authors and Rules for Syndication. Each question is a
collapsed row with a chevron; only one is shown expanded in the reference
mockup (the first). No content was visible for the collapsed answers in the
supplied pages — this needs real copy before build, it currently only has
questions, no answers, at least in what was shared.

### Forms (Submit, Subscribe)
First name / last name side-by-side, email full-width, submit button filled
yellow with black text. Submit a Manuscript adds a file upload field between
email and submit. Label style is inconsistent between the two observed
versions of Submit — one shows "Email," a later one shows "Email ID." Pick one
and use it consistently; "Email ID" reads as a translation artefact and "Email"
is the more standard convention for a form of this tone.

---

## 5. Content voice

This governs body copy, not UI microcopy (buttons/labels are covered in §4 and
should stay short and plain — "Submit," "Subscribe," not "Submit your work!").

- **Argument-first, not narrative.** Every article makes a claim and defends
  it with evidence. State the question early, then the answer, then the
  support for the answer.
- **Plain, declarative sentences.** Short sentences, active voice, minimal
  adjectives and adverbs. No hedging filler ("it could be argued that,"
  "interestingly"). State the claim; let the data carry the weight.
- **No flattery of the reader, no self-congratulation of the author.** Don't
  write "groundbreaking," "important new finding," or similar framing. The
  finding should be interesting on its own terms.
- **British spelling** throughout ("colour," "behaviour," "organisation").
- **Numbers stated plainly**, with the raw count and the percentage together
  on first mention ("198 (98%)"), not percentage alone.
- **H3 is the only subheading level.** No nested sections. Headings describe
  what the reader is about to learn ("What the data shows"), not abstract
  section labels ("Findings," "Discussion").
- Full detail on submission standards and the four-question test for a good
  article already exists in Instructions for Authors — this section is a
  summary for anyone writing UI copy or editorial framing elsewhere on the
  site, not a replacement for that page.

---

## 6. What's not yet decided (do not invent these)

- **Component SCSS** (`leap-theme.scss`) does not exist yet. Card layout, the
  header band, footer grid, and the FAQ accordion are described here in
  prose from observed mockups only — none of it is tokenised in code yet.
  Someone still has to build this file.
- **Tag pill colour-coding** — plain grey currently, unclear if verticals
  should colour them.
- **Yellow as a button fill** — possible exception to "accent only," unconfirmed.
- **Tablet breakpoint** — no reference material for anything between mobile
  and desktop.
- **FAQ answer copy** — questions exist, answers don't, in what's been shared.
- **Rules for Syndication page content** — currently a duplicate of
  Instructions for Authors; needs real, distinct copy.
- **Email field label** — "Email" vs "Email ID" inconsistent across observed
  forms.

---

## 7. Known blocker

**Loretta's web license is unconfirmed.** The existing print/desktop license
does not cover web embedding — that's a separate tier, possibly billed by
pageviews. Until confirmed and the four cuts (Medium, Medium Italic, Bold,
Bold Italic) are self-hosted as `.woff2`, the site correctly falls back to
Spectral with no visible breakage (`font-display: swap` is already set). This
does not block launch, but headings will reflow slightly once Loretta is
dropped in, since the two faces set at different widths. Full detail in
`leap-fonts.scss` and `README.md`.
