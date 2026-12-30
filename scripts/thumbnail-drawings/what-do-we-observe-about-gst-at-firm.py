"""What do we observe about GST at the firm level? (2026-08-11): an object.

Shows   Three filing cabinets, one for each firm the article looks up: Tata Steel, Britannia
        Industries and Shriram Finance. The same drawer is blank in all three, with no label and
        no handle.
Yellow  The blank drawers: the GST record.
Finding "Consequently, firm-level GST in India is functionally unobserved." The article's table of CMIE Prowess fields for the three firms in 2024-25 has
        "exp_gst (GST Expenses)" as "Missing / Empty" for all three.

Illustrative: the number of other drawers, and which drawer is the blank one. Firms do show some
year-end GST balances in their annual reports; what is missing is the flow of GST in the year.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl

FOLDER = "2026/08/what-do-we-observe-about-gst-at-firm"
PAPER = "beige"
KIND = "object"
CREDIT = ""
ALT = "Three identical filing cabinets, each with the same drawer blank and yellow, without a label or a handle."


def draw(shape):
    mt = tl.drawing_tools()
    if shape == "square":
        a = mt.Pixel(shape, PAPER)
        for i in range(3):
            x, y = 5 + i * 19, 7
            a.box(x, y, 16, 49)
            a.box(x + 1, y + 49, 3, 2); a.box(x + 12, y + 49, 3, 2)
            for d in range(4):
                t = y + 2 + d * 12
                a.box(x + 2, t, 12, 10, "y" if d == 2 else "s")
                if d != 2:
                    a.box(x + 5, t + 2, 6, 2, "g"); a.box(x + 6, t + 6, 4, 1, "m")
        return a.image()
    a = mt.Fine(shape, PAPER)                 # the same cabinets, broader, with shallower drawers
    for i in range(3):
        x, y = 4 + i * 25, 3
        a.box(x, y, 22, 38)
        a.box(x + 1, y + 38, 4, 2); a.box(x + 17, y + 38, 4, 2)
        for d in range(4):
            t = y + 2 + d * 9
            a.box(x + 2, t, 18, 7, "y" if d == 2 else "s")
            if d != 2:
                a.box(x + 7, t + 1, 8, 2, "g"); a.box(x + 8, t + 5, 6, 1, "m")
    return a.image()
