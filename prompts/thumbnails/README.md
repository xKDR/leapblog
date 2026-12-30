# Thumbnails

Every article and announcement has one picture, in two shapes: a square, which is what the site shows, and a wide one for link previews. This folder
holds the prompt that makes them, the pictures that show the level to reach, and the record of each one.

| File | What it is |
|---|---|
| `article-to-thumbnail.md` | The prompt. This is the stable version: change the wording here and nowhere else. |
| `examples/` | Ten pictures at the level the prompt asks for. `a-` files are option A, `b-` option B, `c-` option C. Attach them when using the prompt by hand. |
| `log.md` | The record: one entry per published picture, with its idea and what is yellow. |

A picture tells the article's finding in the place where it happens, on one of
our papers, with Leap yellow marking the finding. It comes from the logo:
clean, solid bands, each ending in one square pixel.

## Three options, and a person chooses

Since 2026-12-30 the prompt makes three options for every article, each
telling the finding in a different way:

| | Kind | What it is |
|---|---|---|
| A | The place | A full scene, drawn by us: where the article happens, with the finding built into it. |
| B | The real picture | A map, satellite view or old chart that anyone may reuse, recoloured into our colours, with our drawing on top. Only when the article has a real, named place or something seen from above. Otherwise B is a second scene. |
| C | The number | The finding as things you can count, large, on or beside something real. |

The three go on one sheet, `options.png`, each shown large and at the size of
a card, with the linen on and a few lines underneath: what it shows, what is
yellow, one weak point and, for B, where the picture is from. The author
answers with a letter and at most one round of changes. The editor has the
final say.

## When an article is written

1. **Make the options.** Both ways use the same prompt.
   - **With Claude Code, in this repository:** run
     `scripts/new-thumbnail.sh posts/YYYY/MM/slug`. Claude reads the article,
     makes the three options and the sheet in `_cache/thumbnails/slug/`, and
     waits.
   - **By hand, anywhere:** open `article-to-thumbnail.md`, paste everything
     below its line into Claude, and attach the article and the pictures in
     `examples/`. If Claude cannot fetch pictures where it runs, B comes back
     as a second scene.
2. **Choose.** Send `options.png` to the author. Answer Claude with the
   letter and any changes.
3. **Finish.** Claude saves the two files in the article's folder, adds the
   drawing to `scripts/make-thumbnails.py` and an entry to `log.md`, and, if a
   real picture was used, writes its credit into the article's header. By
   hand: save the two files it gives you under the names below, add the
   `thumbnail-credit` line yourself, and add the log entry.
4. **Check.** `.venv/bin/python scripts/check-names.py posts/YYYY/MM/slug`
   confirms the two files are there, named and sized correctly.
5. **Look.** `quarto preview`, then the home page, Articles and the article
   itself, at a wide window and at phone width.

Before a sheet goes to anyone, four things must be true: every number drawn
matches the article; a real picture is from the list below and shows the
actual place; no outer boundary of India is drawn; yellow is only on the
finding.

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

- **Serious.** Real things from the article, drawn calmly. No people, animals, faces, puns or gags.
- **A scene, not an object.** The frame is full: a foreground, a middle and a background, with small true details. One clear centre of attention that still reads on a card.
- **Layered by tone.** The setting is pale, supporting things are the middle shade, the subject is black, the finding is yellow.
- **Pixel and clean.** Pixel for built or digital things: courts, lorries, packs, screens. Clean for anything that needs a curve or a taper: trees, water, coastlines, spreading light. A scene may use both. When both would work, pixel.
- **Yellow #FFCE00 is the finding.** The sun or a light may also be yellow.
- **Dots and pixels that mean something.** Things counted, scattered, fading or missing. No tight grids of small black squares or dots.
- **Pale papers.** Black only for night. Neighbouring articles in the list should not share a paper.
- **Real numbers.** If a count or share is drawn, it is right; if a size or position is illustrative, the note says so.

| Paper | Ground | Main shapes | Middle shade | Pale shade |
|---|---|---|---|---|
| Beige | #F1E9D6 | #161615 | #C3B797 | #DDD2B8 |
| Sage | #CFDDD0 | #161615 | #94AC99 | #B7CAB9 |
| Blush | #F3D6CC | #161615 | #CF9D90 | #E4BCB0 |
| Black, night only | #161615 | #FFF3DC | #8B8677 | #34332F |

## Real pictures: what may be used

Option B starts from someone else's picture, so it has rules the drawings do
not need. `scripts/fetch-picture.py` fetches from these sources only, keeps a
record of each fetch in `_cache/thumbnails/slug/sources.json`, and refuses a
licence that is not on the list.

| Source | What it gives | What it asks | Use it? |
|---|---|---|---|
| Natural Earth | Outlines of states and provinces | Nothing. Public domain. | Yes |
| Terrain height data (NASA SRTM, through Terrain Tiles on AWS) | Hills, coasts, plains, anywhere | A short credit | Yes |
| Sentinel-2 satellite (Copernicus) | A recent picture of any place, 10 m detail | The credit "Contains modified Copernicus Sentinel data" and the year | Yes |
| NASA pictures | Cities at night, large landscapes | Nothing required; we credit NASA | Yes |
| Wikimedia Commons, public domain or CC0 | Old maps, charts, engravings | Nothing required; we name the source | Yes |
| Wikimedia Commons, CC BY | Modern pictures | The author, the licence and the word "changed" | With credit |
| Anything marked SA, NC or ND | | SA would bind our own licence, ND forbids changes | No |
| Google Earth and Google Maps | | Not open, even where the article itself uses them. Use Sentinel-2 for the same place. | No |
| News, stock and agency photographs | | Not ours to change | No |

- **The picture must be the thing itself.** A real picture looks like evidence. It shows the actual plant, city or coast in the article, never a stand-in of the same kind.
- **No outer boundary of India.** Open world datasets draw it differently from the Survey of India. States, districts, terrain and satellite pictures are fine. `fetch-picture.py` refuses the outlines that differ.
- **No street photographs.** They turn heavy when recoloured and fight the drawing. Maps, terrain, satellite pictures, night lights and old printed charts work.
- **Always recoloured, never as found.** Every tone becomes one of the paper's four, in flat areas. Smooth tones only for lights at night and printed charts. No grain or halftone.
- **The credit is printed.** The article's header gets one line, `thumbnail-credit: "..."`, and the site prints it small under the citation box at the end of the article (`theme/thumbnail-credit.lua`). `fetch-picture.py slug credit` writes the line.
- **Size.** A drawn thumbnail is about 50 KB; one from a real picture can be a few hundred. `thumblib.write()` keeps it under 900 KB, and the checker fails anything over 2 MB. The site serves smaller WebP copies to readers either way.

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
