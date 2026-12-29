# Thumbnails

Every article and announcement has one picture, in three shapes. This folder
holds the prompt that makes them and the record of each one.

| File | What it is |
|---|---|
| `article-to-thumbnail.md` | The prompt. This is the stable version: change the wording here and nowhere else. |
| `log.md` | The record: one entry per published picture, with its idea and what is yellow. |

One recognisable object from the article, large and centred on a plain paper,
with Leap yellow marking the finding. It comes from the logo: clean, solid
bands, each ending in one square pixel.

## When an article is written

1. **Make the picture.** Both ways use the same prompt and end with the same three files.
   - **With Claude Code, in this repository:** run
     `scripts/new-thumbnail.sh posts/YYYY/MM/slug`. Claude reads the article,
     draws four options (A to D) and waits. Answer with a letter and any
     changes. It then saves the three files in the article's folder, adds the
     drawing to `scripts/make-thumbnails.py` and an entry to `log.md`.
   - **By hand, anywhere:** open `article-to-thumbnail.md`, paste everything
     below its line into Claude, attach the article, and answer with a letter.
     Save the three files it gives you under the names below, put them in the
     article's folder, and add an entry to `log.md`.
2. **Check.** `.venv/bin/python scripts/check-names.py posts/YYYY/MM/slug`
   confirms the three files are there, named and sized correctly.
3. **Look.** `quarto preview`, then the home page, Articles and the article
   itself, at a wide window and at phone width.

## Names and sizes

| File | Size | Mostly seen |
|---|---|---|
| `thumbnail.png` | 1600 x 900 | link previews (social cards, the feed). Not shown on the site's own pages |
| `thumbnail-square.png` | 1600 x 1600 | everywhere on the site: home hero and cards, every list, the top of the article, at every screen size |
| `thumbnail-tall.png` | 1200 x 1600 | not used by the site since 2026-12-30 (kept so the set is complete) |

- The three names are the same in every article folder. The folder says which
  article it is, so a file name never carries the slug, a date, a version
  number or the letter of the option chosen.
- Each is composed for its own shape, not cropped from another.
- Always PNG, always exactly these sizes.
- Outside the repository (email, a shared drive) send the three files in a
  folder or zip named with the article's slug, for example
  `who-owns-frontier-technologies/thumbnail.png`. Inside it the names do not change.
- Working files (`options.png`, drawing scripts, drafts) never go in the
  article folder. `scripts/new-thumbnail.sh` keeps them in
  `_cache/thumbnails/slug/`, which git ignores.

The full naming rules for the repository are in `NAMING.md`.

## The style in short

- **Serious.** Real things from the article, drawn calmly. No animals, faces, puns or gags.
- **Pixel or clean.** Pixel for built or digital things: courts, chips, packs, screens. Clean for anything that needs a curve or a taper: turbines, trees, maps, spreading light. Never both in one picture. When both would work, pixel.
- **Yellow #FFCE00 is the finding.** The sun or a light may also be yellow.
- **Mostly solid shapes, a few dots.** No tight grids of small black squares or dots.
- **Pale papers.** Black only for night. Neighbouring articles in the list should not share a paper.
- **Real numbers.** If a count or share is drawn, it is right; if a size is illustrative, the note says so.

| Paper | Ground | Main shapes | Middle shade | Pale shade |
|---|---|---|---|---|
| Beige | #F1E9D6 | #161615 | #C3B797 | #DDD2B8 |
| Sage | #CFDDD0 | #161615 | #94AC99 | #B7CAB9 |
| Blush | #F3D6CC | #161615 | #CF9D90 | #E4BCB0 |
| Black, night only | #161615 | #FFF3DC | #8B8677 | #34332F |

## How the site uses the three files

The site chooses by itself. `scripts/optimize-site.py` puts the three in one box, and the stylesheet (`theme/leap.scss`, section 14) shows whichever is closest to the box's shape at that moment. If the picture sits on plain paper, all of it is shown and the paper colour fills any space left over, so nothing is cut off. If it runs off its sides or top, as a map or a city does, it fills the box and only its outer edge is trimmed. An article with fewer than three files still works with what it has.

## Redrawing the ones kept in code

```
.venv/bin/python scripts/make-thumbnails.py --only part-of-the-slug --out /tmp/preview
.venv/bin/python scripts/make-thumbnails.py --only part-of-the-slug
```
