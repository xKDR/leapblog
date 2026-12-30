# Thumbnails

Every article and announcement has one picture, in two shapes: a square, which is what the site shows, and a wide one for link previews. This folder
holds the prompt that makes them and the record of each one.

| File | What it is |
|---|---|
| `article-to-thumbnail.md` | The prompt. This is the stable version: change the wording here and nowhere else. |
| `log.md` | The record: one entry per published picture, with its idea and what is yellow. |

One recognisable object from the article, large and centred on a plain paper,
with Leap yellow marking the finding. It comes from the logo: clean, solid
bands, each ending in one square pixel.

## When an article is written

1. **Make the picture.** Both ways use the same prompt and end with the same two files.
   - **With Claude Code, in this repository:** run
     `scripts/new-thumbnail.sh posts/YYYY/MM/slug`. Claude reads the article,
     draws four options (A to D) and waits. Answer with a letter and any
     changes. It then saves the two files in the article's folder, adds the
     drawing to `scripts/make-thumbnails.py` and an entry to `log.md`.
   - **By hand, anywhere:** open `article-to-thumbnail.md`, paste everything
     below its line into Claude, attach the article, and answer with a letter.
     Save the two files it gives you under the names below, put them in the
     article's folder, and add an entry to `log.md`.
2. **Check.** `.venv/bin/python scripts/check-names.py posts/YYYY/MM/slug`
   confirms the two files are there, named and sized correctly.
3. **Look.** `quarto preview`, then the home page, Articles and the article
   itself, at a wide window and at phone width.

## Names and sizes

| File | Size | Mostly seen |
|---|---|---|
| `thumbnail-square.png` | 1600 x 1600 | everywhere on the site: home hero and cards, every list, the top of the article, at every screen size |
| `thumbnail.png` | 1600 x 900 | link previews (the card a chat or social app shows for a pasted link, and the feed). Not shown on the site's own pages |

There was a third, tall shape until 2026-12-30. It was dropped: one square
everywhere is easier to draw well, easier to check, and makes the lists and
the article pages line up. Chat and social apps need 16:9, which is the only
reason the wide one stays.

- The two names are the same in every article folder. The folder says which
  article it is, so a file name never carries the slug, a date, a version
  number or the letter of the option chosen.
- Each is composed for its own shape, not cropped from another.
- Always PNG, always exactly these sizes.
- Outside the repository (email, a shared drive) send the two files in a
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

## How the site uses the two files

The site shows the square, and only the square: in the home page hero and cards, in every list and at the top of the article, at every screen size. The wide file is named in the article's header (`image: thumbnail.png`) because that is where link-preview cards and the feed take their picture from.

## The linen

On the site every thumbnail has a fine cloth texture. It is not in the picture. The two files stay flat, and the browser lays one small repeating tile over each thumbnail at the screen's own resolution (`theme/leap.scss`, section 14). That keeps the weave equally sharp on a small card and at the top of an article, and it costs about 40 KB once for the whole site.

- Draw thumbnails flat, as the prompt says. Never draw or bake a texture into `thumbnail-square.png` or `thumbnail.png`: a texture inside the picture is blurred whenever the page shows it at another size.
- The tile is `assets/images/linen-1x.png` and `linen-2x.png`. `scripts/make-linen-tile.py` draws them; run it only to change the cloth.
- The wide file, which chat and social apps show, has no linen.
- On a black paper the weave hardly shows, because it works by darkening.

## Redrawing the ones kept in code

```
.venv/bin/python scripts/make-thumbnails.py --only part-of-the-slug --out /tmp/preview
.venv/bin/python scripts/make-thumbnails.py --only part-of-the-slug
```
