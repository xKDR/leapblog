# Leap Journal — Brand Foundation for the Quarto Site

A brand-from-code handoff from Sane Difference to the dev team. These files set
Leap Journal's colour, typography, and spacing so the site inherits the brand
without anyone re-typing hexes or guessing at values. Build the site your way;
these guarantee it looks like Leap.

This is intentionally **not** a component library. It is the foundation layer.
The visual components (banners, grids, footer) are yours to build on top.

---

## Files

| File | What it is | Where it goes |
|------|------------|---------------|
| `_brand.yml` | Quarto-native brand file. Colour + typography, read automatically. | Project root |
| `_leap-tokens.scss` | SCSS single source of truth: all colour, type, spacing values. | Your styles folder |
| `leap-fonts.scss` | `@font-face` for Loretta (self-hosted). | Your styles folder |
| `README.md` | This note. | Anywhere |

---

## Wiring it up

In `_quarto.yml`:

```yaml
format:
  html:
    theme:
      - brand              # reads _brand.yml
      - leap-fonts.scss    # Loretta @font-face (self-hosted)
      - leap-theme.scss    # ← your component styles
```

In your own `leap-theme.scss`, pull the tokens in and build against them:

```scss
@use "leap-tokens" as *;

.category-banner--policy { background: $policy; color: $white; }
.article-title           { font-family: $font-display; font-weight: $fw-medium; }
```

Change any brand value in `_leap-tokens.scss` once and everything that
references it updates. Keep `_brand.yml` in sync for the values Quarto themes
natively (it doesn't read the SCSS tokens).

---

## Colour system, in one paragraph

Three research verticals each own a colour and a darker shade for emphasis:
**Law** peach `#FF5F57` / mud `#87270E`, **Economics** jade `#13A555` / forest
`#003F24`, **Policy** sky `#00B7E2` / sapphire `#002668`. Where a page or
element belongs to a vertical, use its colour — this is the "information
system" that signals the vertical when the logo isn't present. **Leap yellow
`#FFCE00` is brand furniture only** (accents, highlights, the logo). Do not use
it for body text or links — it fails contrast on the light background. Neutrals
carry everything else: ink `#161615` for text, grey `#8E8E88` for secondary,
canvas `#FFFEFA` for background.

---

## ⚠️ Loretta — a license blocker, please read

The display face **Loretta is a paid font** and needs action before it can go
live. Full detail is in the header of `leap-fonts.scss`. In short:

1. **Confirm a WEBFONT license exists.** The print/desktop license used for the
   brand manual does **not** cover web embedding. Web is a separate tier and
   may be billed by pageviews. Do not serve Loretta until this is confirmed.
2. **Self-host the files.** Paid fonts can't come from a public CDN. Get woff2
   files for the four cuts (Medium, Medium Italic, Bold, Bold Italic) from the
   foundry, put them where `leap-fonts.scss` points, and match the filenames.

**Until then the site runs fine** — the display stack falls back to Spectral
(a Google Font, already wired), which the brand manual treats as Loretta's
stand-in. Headings just render in Spectral until Loretta is dropped in.

One metrics note: Loretta and Spectral set at different widths, so headings
will reflow slightly when the real font loads. `font-display: swap` is set so
text is visible immediately in the fallback. Size headings against Loretta as
the true face.

Spectral and Public Sans need no action — Quarto fetches them from Google
Fonts automatically.

---

## What is *not* here (and why)

- **Component styles** (banners, notebook-grid motifs, footer lockup, the
  category left-bar device). These are yours — a foundation shouldn't dictate
  layout you'll build your own way. Ask Sane Difference if you'd like reference
  markup for any of them.
- **A data-visualisation theme.** Charts are handled separately; this package
  is the site brand only.
- **Logo files.** Supplied alongside this package (black, white, yellow/black,
  yellow/white SVGs). Min sizes and safe-space rules are tokenised at the
  bottom of `_leap-tokens.scss`.

---

*Prepared by Sane Difference. Questions on intent or edge cases: come back to us
rather than guessing — that's what this handoff is for.*
