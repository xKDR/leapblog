# Author photographs

Put one photograph per author here, named exactly like the author's page:

    authors/photos/ajay-shah.jpg      for  authors/ajay-shah.qmd
    authors/photos/k-p-krishnan.jpg   for  authors/k-p-krishnan.qmd

- `.jpg`, `.jpeg` or `.png`.
- Any size from 600 px on the short side. It is cropped to a square around
  the middle, a little above centre, so keep the face there.
- Then run `.venv/bin/python scripts/make-authors.py`. It makes the square
  picture the site shows (`authors/img/<name>.png`) and updates the pages.

An author with no photograph here gets a tile with their initials.
