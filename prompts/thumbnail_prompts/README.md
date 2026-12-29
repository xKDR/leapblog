# Thumbnail style

One recognisable object from the article, large and centred on a plain paper, with Leap yellow marking the finding. It comes from the logo: clean, solid bands, each ending in one square pixel.

## Making one for a new article

1. Open `article-to-thumbnail.md`, paste everything below its line into Claude, and attach the article.
2. Claude draws four options, A to D: the object, the count, the journey (all in pixels) and a clean one. Reply with a letter, and any changes.
3. It saves `thumbnail.png`, `thumbnail-square.png` and `thumbnail-tall.png`. Put all three in the article's folder. There is nothing else to set.
4. To keep the drawing in code with the others, ask Claude to add it to `scripts/make-thumbnails.py`, then add a note and a line in `log.md`.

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

## Sizes

| File | Size | Mostly seen |
|---|---|---|
| `thumbnail.png` | 1600 x 900 | cards on computers, link previews, very wide screens |
| `thumbnail-square.png` | 1600 x 1600 | home page hero, the Articles list, everything on phones |
| `thumbnail-tall.png` | 1200 x 1600 | the top of an article with a long title or abstract, small laptops |

Each is composed for its own shape, not cropped from another.

The site chooses by itself. `scripts/optimize-site.py` puts the three in one box, and the stylesheet (`theme/leap.scss`, section 14) shows whichever is closest to the box's shape at that moment. If the picture sits on plain paper, all of it is shown and the paper colour fills any space left over, so nothing is cut off. If it runs off its sides or top, as a map or a city does, it fills the box and only its outer edge is trimmed. An article with fewer than three files still works with what it has.

## Redrawing the existing ones

```
.venv/bin/python scripts/make-thumbnails.py --only part-of-the-slug --out /tmp/preview
.venv/bin/python scripts/make-thumbnails.py --only part-of-the-slug
```
