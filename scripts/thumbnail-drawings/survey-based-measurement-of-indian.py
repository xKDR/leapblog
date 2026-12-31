"""Survey-based measurement of Indian courts (13 January 2024).

Shows   A courthouse whose seven columns are the seven answers of litigants surveyed at the Debt Recovery Tribunal in
        Bombay, each drawn to the article's percentages: black agree, middle shade neutral, yellow disagree. From
        the left: independence, efficiency, effectiveness, predictability of the case and of the hearing, cost and
        convenience of access.
Yellow  The litigants who disagree that the tribunal does well.
Finding "52% of litigants did not think that the DRT resolves cases in a timely manner." (the second column, 51.9%)
Checked All twenty-one percentages, against the article's figure of the litigant survey (01-on-sitesurvey.png). The
        second column's three add up to 100.1 there, by rounding.
"""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib

FOLDER = "2024/01/survey-based-measurement-of-indian"
PAPER = "blush"
KIND = "drawn idea"
CREDIT = ""
ALT = "A courthouse whose seven columns are bars of a survey, black for litigants who agree that the court does well and yellow for those who disagree, with yellow filling half of the second column."
# per cent who agree, are neutral, disagree
ANSWERS = ((69.1, 20, 10.9), (38.9, 9.3, 51.9), (43.6, 21.8, 34.6), (56.4, 3.6, 40), (74.1, 5.6, 20.4),
           (67.3, 10.9, 21.8), (47, 21, 32))
# gable: left edge of the top row, its width, step a side, first row, rows    beams: x, y, width, height
# columns: first left edge, pitch, width, top, height
LAYOUT = {"square": ((29.5, 5, 3, 6, 9), ((3.5, 16, 57, 3), (3.5, 54, 57, 2), (1.5, 57, 61, 2)), (5.5, 8, 5, 20, 33)),
          "wide": ((29.5, 5, 5, 2, 6), ((3.5, 8.6, 57, 2.4), (3.5, 30, 57, 1.6), (1.5, 32.4, 61, 1.6)), (5.5, 8, 5, 11.8, 17.4))}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (gx, gw, step, gy, rows), beams, (x0, pitch, w, top, H) = LAYOUT[shape]
    for j in range(rows):
        b.box(gx - j * step, gy + j, gw + 2 * step * j, 1)
    for beam in beams:
        b.box(*beam)
    for i, (yes, neutral, no) in enumerate(ANSWERS):
        x, a, c = x0 + i * pitch, no / 100 * H, neutral / 100 * H
        b.box(x, top, w, H, "m")
        b.box(x, top, w, a, "y")
        b.box(x, top + a, w, c, "s")
    return b.image()
