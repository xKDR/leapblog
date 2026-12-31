"""Lost in translation: Legislative drafting and judicial discretion (7 May 2023).

Shows   A page of the law, with one short word picked out.
Yellow  The word may, in "may admit the petition", Section 7 of the insolvency law.
Finding "Vidarbha conferred discretion on the NCLT to not accept an insolvency petition by relying on the use of the
        word may in the phrase, may admit the petition, in Section 7."
Illustrative  The page is not a copy of Section 7: its lines and words are only marks, and the word cannot be read.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2023/05/lost-in-translation-legislative"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "A black page of legal text drawn as plain bars, with one short word in the middle picked out as a large yellow block."

# page    left, top, width, height     title  left, top, width, height
# rows    top of each line, then its first word's left edge and the length of each word; one line holds the yellow word
# word    top and height of the line of the yellow word, the words beside it and the yellow word itself
LAYOUT = {
    "square": ((9, 3, 46, 58), (19, 9, 24, 2.5), 2,
               [(17, 15, 7, 5, 9, 6), (22, 15, 4, 10, 5, 8), (41, 15, 9, 6, 11), (46, 15, 5, 8, 4, 10), (51, 15, 10, 7)],
               (31.75, (15, 8), (41, 8)), (24.5, 28.75, 15, 8)),
    "wide": ((4, 2, 56, 32), (20, 4.25, 24, 1.75), 1.5,
             [(8.5, 9, 7, 5, 9, 6, 11), (11.5, 9, 4, 10, 5, 8, 9), (24.5, 9, 9, 6, 11, 5, 7), (27.5, 9, 5, 8, 4, 10, 8), (30.5, 9, 10, 7)],
             (18, (9, 13), (42, 13)), (24, 15, 16, 7.5))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (x, y, w, h), title, thick, rows, (at, *beside), word = LAYOUT[shape]
    b.box(x, y, w, h, "m")
    c = x + w - 6                                          # a folded corner
    b.box(c, y, 6, 1, "g")
    for i in range(1, 6):
        b.box(c + i, y + i, 6 - i, 1, "g")
        b.box(c, y + i, i, 1, "s")
    b.box(*title, "g")
    for top, u, *words in rows:
        for n in words:
            b.box(u, top, n, thick, "g")
            u += n + 1.5
    for u, n in beside:
        b.box(u, at, n, thick, "g")
    b.box(*word, "y")
    return b.image()
