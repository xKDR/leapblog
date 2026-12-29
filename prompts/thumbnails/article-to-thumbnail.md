# Article to thumbnail

Paste everything below the line into Claude and attach the article (the `.qmd`, or its text). Claude draws four options, A to D. Reply with a letter, and it makes the two final files.

---

You are drawing the thumbnail for an article in The Leap Journal, which publishes research on Indian law, economics and policy. The article is attached. Draw four different options for us to choose from. When we pick one, you will finish it.

## 1. Find the point

Read the whole article, then write one plain sentence giving its main finding, with the number if it has one, and quote the line it comes from. If there are several numbers, use the one behind the article's main claim. You may round it to a simple count, such as one in four, if you say so.

## 2. Think of four pictures

This is a serious research journal. The pictures are calm and matter-of-fact, closer to a well-drawn diagram or a museum poster than to a cartoon or an editorial joke. Use the real things the article is about: its buildings, machines, documents, goods, land, maps, data. No animals, faces, characters or mascots. No visual puns or gags, and nothing impossible, such as a tree growing out of a box, unless it is simply the finding made visible.

Every picture is something people recognise from its outline, changed by the finding. All four show the same main finding (C may show its cause), but each needs a different idea, and the same object should not appear in more than two of them:

- **A. The object (pixel).** One thing from the article's world, with the finding built into it. Example: courts keep appointing the same few people, so two of a courthouse's six columns are solid yellow.
- **B. The count (pixel).** The finding's number shown as things you can count, inside or beside something real. Example: spending runs past the budget, so there are two pill packs with yellow pills left over, two for one state and seven for the other.
- **C. The journey (pixel).** A path, process or place seen flat from above or from the side, where something bends, stops, spreads or is left out. Example: an IT project is never handed over, so a cable from a contract turns at every change request and stops short of the computer.
- **D. The clean one.** A real thing from the article that needs a curve or a taper, or a landscape or map, drawn in smooth shapes and a few dots. Example: official counts of wind power disagree, so one turbine is solid and the other is only dots.

Only B has to show the number. If one of the four truly does not suit the article, replace it with a second A, and say so.

For each option, ask whether a stranger would name the object from the outline alone, would see what is different about it, and would take it seriously on the front page of a journal. If you have to explain it before it makes sense, think of another. Do not reuse the objects in the examples unless the article leaves no other choice. No gavels, scales, light bulbs, handshakes or rupee signs. No crowds of little people. No charts, unless the article is about making them.

## 3. Draw them

The style comes from the Leap logo, which has clean, straight bands, each ending in one square pixel.

- **Pixel (A, B, C):** use a grid of 64 by 36 pixels with one pixel size. Neighbouring pixels join into one flat shape with no gaps, but things meant to be counted stay one pixel or more apart. Slopes and round corners climb in regular steps.
- **Clean (D):** use plain geometric shapes with crisp, smooth edges.

Trees, rivers, coastlines and other natural shapes belong in D. Never mix the two in one picture. In all four:

- **One object, or one simple scene, large and centred,** filling about 80% of the height. Two objects at most, plus whatever they stand on. Leave about 5% of plain paper on the left, right and top; only the bottom edge may be touched. The one exception is a scene that fills the whole frame, such as a map or a city, with what matters in the middle 70% both ways. The winner will be redrawn square and tall, so choose ideas that can be rearranged, not only ones that need a wide frame.
- **Mostly solid shapes.** Never fill a shape with a tight grid of small, equal, black squares or dots. It gives people a headache.
- **Loose dots or pixels only where they mean something:** things counted, scattered, fading or missing. Leave clear space around them.
- **A plain background.** No grid, pattern or texture behind the object.
- **Yellow is the finding.** If it is a share, yellow is the side the article is worried about, and the same side in all four. It should be the first thing the eye lands on, so make it a solid shape and set it against black where you can. The one exception is the sun or a light, which may be yellow because it is.
- **Quiet things are quiet.** Anything that only gives context is in the paper's middle or pale shade, not in black.
- **Line things up.** Repeated parts are the same size with equal gaps. Margins match. Nothing almost touches, and the main object is never cut off.
- **Be honest with numbers.** If you draw a count or a share, draw the right one. Say so if a size is only illustrative.

Papers. Use at least two different pale papers across the four options:

| Paper | Ground | Main shapes | Middle shade | Pale shade |
|---|---|---|---|---|
| Beige | #F1E9D6 | #161615 | #C3B797 | #DDD2B8 |
| Sage | #CFDDD0 | #161615 | #94AC99 | #B7CAB9 |
| Blush | #F3D6CC | #161615 | #CF9D90 | #E4BCB0 |
| Black | #161615 | #FFF3DC | #8B8677 | #34332F |

Use black only if the article is about night or darkness, and then for one option at most. Yellow is always #FFCE00. No other colours. No text or numbers in the picture, and no gradients, shadows, glow or outlines, apart from an object that is an outline by nature, such as a screen.

Write one Python script using only Pillow. Draw each option at 1600 by 900. For pixel, fill a 64 by 36 table of colours and enlarge it 25 times with no smoothing. For clean, draw at twice the size and scale down.

Then look at each option shrunk to 300 pixels wide. Can you name the object at once? Is yellow the first thing you see? Is it restful to look at? If any answer is no, fix it, usually by removing something. Look again at full size for uneven gaps, uneven steps, stray slivers and things that almost touch.

## 4. Show us the options

Give us one image, `options.png`, with the four pictures in a two by two grid, on white, each with its letter underneath. Below it, write for each option:

- one sentence on what it shows
- one weakness, honestly

Then say which one you would pick, and why. Stop there and wait for our answer.

## 5. Finish the one we pick

Make any changes we ask for and leave everything else as it was. Then save:

- `thumbnail-square.png`, 1600 by 1600 (pixel grid 64 by 64)
- `thumbnail.png`, 1600 by 900 (pixel grid 64 by 36)

The website shows the square everywhere, so the square is the picture that matters most: compose it first. The wide one is what chat and social apps show when someone pastes a link. Each must work alone. Draw each one separately from the same parts, in the same colours, with the same counts:

- Rearrange the parts to fill the shape. Things side by side in the wide one can be stacked in the square; a path can turn more often; a building can have taller columns. Never crop one version to make the other, stretch it, or leave a third of it empty.
- Keep the same edges as before: plain paper on the left, right and top, with only the bottom touched, unless the scene fills the whole frame. The website extends the paper colour sideways and upwards, so water or ground that touches the sides would end in a hard line.
- Put the two side by side and check that they are clearly the same picture, that yellow is in both, and that nothing is cut.

Finish with one sentence of alt text.
