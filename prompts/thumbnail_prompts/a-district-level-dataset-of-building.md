# A District-Level Dataset of Building Volume and Nighttime Lights

- Article: `posts/2026/10/a-district-level-dataset-of-building/`
- Published: 2026-10-22
- Style: A — Generative data art
- Why this style: The contribution is the dataset itself.

## Prompt

> Abstract generative data artwork about a district-level dataset of India's building volume and nighttime lights measured from satellites, 1:1, with the central composition kept within the middle 56% of the canvas height for a 16:9 crop. Draw it as hundreds of small repeated marks driven by data: a treemap, network graph, dot-density field, Gantt-style timelines or radial bars. No labels, axes or numbers. Dark or solid background, thin precise marks, one highlight colour picking out the key element. Leap palette: peach #FF5F57, mud #87270E, jade #13A555, forest #003F24, sky #00B7E2, sapphire #002668, yellow #FFCE00, cream #FFF9E0, ink #161615.

## What the current image shows

A lattice of marks on a near-black ground: an outlined square sized by built volume with a glowing dot sized by night lights, one value per district, with thin district boundaries; the brightest city cores glow yellow to cream.

The current image was drawn in code by `scripts/make-thumbnails.py`, not by an image generator. It writes `thumbnail-square.png` (1600×1600, the 1:1 master) and `thumbnail.png` (1600×900, the centre crop of that master) into the article folder.
