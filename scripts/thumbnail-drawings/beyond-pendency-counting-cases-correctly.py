"""Beyond Pendency: Counting Cases Correctly.

Shows: the same court's files piled twice on one shelf. On the left as officially
counted, ten files; on the right as they really are, six.
Yellow: the four files in ten that are sub-cases and should not be counted on their own.
Finding: "the caseload at the Original Side of the Bombay High Court (the Court) is being
overcounted by 66%" (index.qmd, first paragraph), because "about 40% of these cases are
sub-cases": 95,435 of 2,36,953 filings, against 1,41,608 main cases (Table 1).
Rounded: 40.3 per cent is drawn as four in ten. Ten files against six is an overcount of
67 per cent; the article's figure is 66.
Illustrative: that the sub-cases lie together on top. In truth each belongs to a main case.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2025/10/beyond-pendency-counting-cases-correctly"
PAPER = "blush"
KIND = "object"
CREDIT = ""
ALT = "Two piles of case files on one shelf: ten on the left, the top four of them yellow, and only six on the right."


def bundle(a, x, y, w, h, label, k):
    """One case file lying flat, spine to the left: covers, the open end with its pages, a label."""
    a.box(x, y, w, h, k)
    a.box(x + w - 4, y + 1, 4, h - 2, "g")
    a.box(x + 3, y + 1, label, h - 2, "g" if k == "m" else "m")


def draw(shape):
    mt = thumblib.drawing_tools()
    if shape == "square":
        a = mt.Pixel(shape, PAPER)
        left, right, low, pitch, size, shelf = 6, 34, 51, 5, (23, 4, 6), (3, 56, 58, 2)
    else:                                         # finer pixels, so that ten thinner files still stand in the height
        a = mt.Fine(shape, PAPER)
        left, right, low, pitch, size, shelf = 6, 43, 37, 4, (30, 3, 8), (3, 41, 74, 2)
    for n in range(10):
        y = low - n * pitch
        bundle(a, left + n % 2, y, *size, "m" if n < 6 else "y")
        if n < 6:
            bundle(a, right + n % 2, y, *size, "m")
    a.box(*shelf)
    return a.image()
