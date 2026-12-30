#!/usr/bin/env python3
"""Draw the linen tile that the site lays over every thumbnail.

A thumbnail is a flat picture. Its cloth texture is not part of the picture:
the browser lays this small repeating tile over it (theme/leap.scss, section
14, `.leap-thumb::after`), at the screen's own resolution. So the weave is
equally sharp on a small card, at the top of an article and on the home page,
it is never an enlarged or reduced picture, and it costs about 40 KB once for
the whole site.

Two files, the same cloth at two screen densities, one thread every 4 CSS
pixels:

  assets/images/linen-1x.png   128 x 128, for ordinary screens
  assets/images/linen-2x.png   256 x 256, for high-resolution screens

Run it only to change the cloth (thread spacing, depth); the files are in
the repository:

  .venv/bin/python scripts/make-linen-tile.py
"""
import pathlib

import numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "images"
DEPTH = 0.10        # how far the darkest part of a thread darkens what is under it
SEED = 11           # the same cloth every time


def tile(size, per):
    """A square of `size` pixels with a thread every `per` pixels. It repeats
    without a seam: size is a whole, even number of threads."""
    rng = np.random.default_rng(SEED)
    yy, xx = np.mgrid[0:size, 0:size]
    n = size // per
    # every thread is a little different: its brightness, and how far it sits off-centre
    warp_gain, weft_gain = rng.normal(1, 0.18, n), rng.normal(1, 0.18, n)
    warp_off, weft_off = rng.normal(0, 0.35, n), rng.normal(0, 0.35, n)
    cx, cy = (xx // per) % n, (yy // per) % n
    warp = np.cos((xx % per - (per - 1) / 2 + warp_off[cx]) * 2 * np.pi / per) * warp_gain[cx]
    weft = np.cos((yy % per - (per - 1) / 2 + weft_off[cy]) * 2 * np.pi / per) * weft_gain[cy]
    # plain weave: over one, under one
    weave = np.where((cx + cy) % 2 == 0, warp, weft)
    weave = weave + rng.normal(0, 0.22, (size, size))       # the fibre's own grain
    weave = np.clip(weave, -1.6, 1.6) / 1.6                 # -1 .. 1
    # the tile is multiplied over the picture: white leaves it as it is
    value = 1 - DEPTH * (1 - weave) / 2
    return Image.fromarray(np.uint8(np.clip(value, 0, 1) * 255), "L")


if __name__ == "__main__":
    tile(128, 4).save(OUT / "linen-1x.png", optimize=True)
    tile(256, 8).save(OUT / "linen-2x.png", optimize=True)
    print("wrote", OUT / "linen-1x.png", "and", OUT / "linen-2x.png")
