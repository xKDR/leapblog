# Thumbnail styles and prompts

Three proven illustration styles for article thumbnails, rotated by content type rather than randomly or in fixed sequence. This replaces the earlier cubist/fractured-plane direction, which did not hold up in practice.

The per-article prompts are in this folder, one file per article, and `log.md` records which style each published piece used.

## 1. Aspect ratio: generate 1:1, crop to 16:9

Every thumbnail is generated at 1:1 (square) and cropped to 16:9 for the card/grid view where it's first seen. When a reader opens the article, the full 1:1 image is shown uncropped.

Practical rule for whoever builds this: compose the artwork so the subject and any focal point (the highlight colour, the key diagram element, the central object) sit within the centre 16:9 band of the 1:1 canvas — roughly the middle 56% of the square's height. Anything above or below that band is a crop safety margin, visible only on the open/article view, not on cards or listings.

```
1:1 canvas (generated)
┌─────────────────────┐
│   crop margin        │  ← visible only when article is opened
├─────────────────────┤
│                       │
│   16:9 safe area      │  ← always visible (card, grid, listing)
│   (keep subject here) │
│                       │
├─────────────────────┤
│   crop margin        │  ← visible only when article is opened
└─────────────────────┘
```

Export once at the largest size needed for the open/article view (at minimum 1200×1200px), and derive the 16:9 card crop from that file rather than generating two separate images — one source file, one documented crop, both faithful to the same artwork.

## 2. The three styles

| Style | Best for | Medium |
|---|---|---|
| Generative data art | Empirical, data-heavy papers | Pure AI generation |
| Codex notebook | Theory, methods, design/process pieces | Pure AI generation |
| Field collage | Infrastructure, energy, physical/on-the-ground subjects | AI generation, photoreal |

### Style A — Generative data art

Abstract marks drawn from seeded data: treemaps, networks, dot fields, timelines, radial bars. Suits empirical papers — each image is unique but reads as on-system, never decorative.

Prompt recipe:

> Abstract generative data artwork about {subject}, 1:1, with the central composition kept within the middle 56% of the canvas height for a 16:9 crop. Draw it as hundreds of small repeated marks driven by data: a treemap, network graph, dot-density field, Gantt-style timelines or radial bars. No labels, axes or numbers. Dark or solid background, thin precise marks, one highlight colour picking out the key element. Leap palette: peach #FF5F57, mud #87270E, jade #13A555, forest #003F24, sky #00B7E2, sapphire #002668, yellow #FFCE00, cream #FFF9E0, ink #161615.

When to use: the article's finding rests on a dataset, regression, index, or systematic count — papers where "here is the shape of the data" is itself the hook.

### Style B — Codex notebook

A Leonardo-style notebook page: sepia ink on stained parchment, hatching, compass constructions, red-chalk highlights and illegible script. Thoughtful and exploratory; suits theory, methods, and design posts.

Prompt recipe:

> Renaissance notebook page about {subject}, 1:1, with the central diagram kept within the middle 56% of the canvas height for a 16:9 crop. In the manner of Leonardo's codices. Sepia ink #4A2E17 on stained, mottled parchment #EADCB8. Hand-drawn diagrams with slightly shaky lines: perspective construction lines, compass arcs, gears, flasks or simple machines, diagonal hatching for shade. Red chalk #A8432A for the one key element. Blocks of small illegible cursive script in the margins. No modern colours or type.

When to use: the article is conceptual, historical, or process-driven rather than data-driven — a framework, a legal argument, a methods discussion, a review essay.

### Style C — Field collage

Photoreal, on-the-ground subject matter (infrastructure, machinery, landscapes) treated as a bold editorial collage: the photographic subject sits against a flat, saturated colour block (never a literal sky or ground), with a graphic accent shape (a wave, a circle, a radiating line) layered over or behind it, and a subtle film-grain/halftone texture over the whole image. Two known compositions work well: a single centred subject on a two-tone flat ground (example: stacked stones on sapphire-over-cream, with a flat ellipse shadow in an accent colour), or a subject photographed at an angle with one bold flat-colour band cutting across the frame (example: solar panels against a sky/ground colour block, a dam against a grid pattern and a flowing ribbon shape).

Prompt recipe:

> Photoreal editorial collage illustration about {subject}, 1:1, with the main subject kept within the middle 56% of the canvas height for a 16:9 crop. A single real-world object or scene related to {subject} (machinery, infrastructure, a landscape, an object), lit and photographed cleanly, isolated against a flat saturated colour block background — never a literal sky or ground photo. Layer in one bold flat-colour graphic shape (a ribbon, a wave, a circle, a diagonal colour band, or a flat-colour drop shadow) that cuts across or behind the subject. Add a subtle fine film-grain texture over the whole image. No text, no logos. Leap palette only, used as flat colour blocks: peach #FF5F57, mud #87270E, jade #13A555, forest #003F24, sky #00B7E2, sapphire #002668, yellow #FFCE00, cream #FFF9E0, ink #161615, grey #8E8E88.

When to use: the article is about a physical, tangible thing — energy infrastructure, markets with a real-world object (batteries, solar panels, dams, ports), or any piece where a literal photo-real image communicates faster than an abstract diagram would.

Honest caveat on this style: unlike A and B, this one was not built from a working, tested Leap example — it's reverse-engineered from reference images in a different publication's style. Treat the first few outputs as a calibration round: check they still read as "Leap" (palette discipline, no literal sky/ground) rather than drifting into generic stock-photo collage, and tighten the prompt based on what the generator actually returns.

## 3. Rotation logic: content-matched, not sequential

Don't rotate by posting order. Assign per article, based on what kind of piece it is:

- **Data viz** → the paper's core contribution is a dataset, measurement, index, or quantitative result.
- **Codex notebook** → the paper is theoretical, historical, methodological, or about process/design rather than a result.
- **Field collage** → the paper is substantially about a physical, named, real-world system (a plant, a market in a tangible commodity, infrastructure).

Some pieces could plausibly fit two categories — when in doubt, pick by what the headline visual of the piece would actually be if you had to draw it by hand. A piece on battery storage economics with no site-specific detail is Data viz; a piece anchored in one named auction, plant, or project (concrete, not aggregate) is Field collage.

Keep a simple running log (even a spreadsheet column) of which style each published piece used, so an editor can glance back and confirm the three aren't clustering — if ten straight pieces land in Data viz because the backlog happens to be data papers, pages feel repetitive regardless of correct logic. When two adjacent-dated pieces would otherwise match the same style, prefer the second-best fit for one of them to keep the rotation visually alive.
