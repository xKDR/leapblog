"""Reinforcing the Anchor: The Next Five Years of Inflation Targeting in India (2025-09-23): a drawn idea.

Shows   A graph of India's real consumer price inflation, year on year. The pale band is the range
        permitted today, 2 to 6 per cent. The line breaks into loose pixels where it leaves that range.
Yellow  The narrower range the authors want, 3 to 5 per cent.
Finding "The logical next step would now be to narrow the band to 3-5 percent, which would strengthen
        credibility and inspire greater public confidence than the relatively wide 2-6 percent range."

The article prints no inflation series, so the line is ours. It has eighteen readings, one month in
every seven counted back from the latest one, November 2026, to December 2016. They are the figures
for single months, not averages, so peaks and troughs in the months between are not drawn (the
highest since 2016 was 7.79, in April 2022; the lowest was in October 2025). Some readings are later
than the article. Bands and line share one scale from zero, rounded to whole pixels.

Data    International Monetary Fund, Consumer Price Index, India, all items, percentage change on the
        same month a year earlier (IND.CPI._T.YOY_PCH_PA_PT.M), fetched without a key on 2026-12-30 from
        https://api.imf.org/external/sdmx/2.1/data/CPI/IND.CPI._T.YOY_PCH_PA_PT.M?startPeriod=2016-01
        It is the national index the target is set on. The OECD's series for India is a different one.
        Up to January 2025 it equals the IMF series on DBnomics; from February to July 2025 it differs
        from it by up to half a point. Of the readings drawn, that touches only February 2025
        (3.73 here, 3.61 there). April and November 2026 match the figures India's statistics
        ministry announced (3.48 and 6.17, the second provisional).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2025/09/reinforcing-anchor-next-five-years-of"
PAPER = "sage"
KIND = "drawn idea"
CREDIT = ""
ALT = ("A graph of India's inflation from 2016 to 2026 as a stepped black line, over a pale band for the present range of 2 to 6 "
       "per cent and a yellow band for the proposed 3 to 5; the line breaks into loose pixels where it leaves the present range.")

INFLATION = [                               # per cent, every seventh month
    ("2016-12", 3.41), ("2017-07", 2.36), ("2018-02", 4.44), ("2018-09", 3.70), ("2019-04", 2.99), ("2019-11", 5.54),
    ("2020-06", 6.23), ("2021-01", 4.06), ("2021-08", 5.30), ("2022-03", 6.95), ("2022-10", 6.77), ("2023-05", 4.25),
    ("2023-12", 5.69), ("2024-07", 3.60), ("2025-02", 3.73), ("2025-09", 1.62), ("2026-04", 3.48), ("2026-11", 6.17)]


def draw(shape):
    mt = thumblib.drawing_tools()
    if shape == "square":                   # cells of 25: axis, zero line, cells a point, cells a reading
        a, left, top, zero, point, step = mt.Pixel(shape, PAPER), 5, 5, 56, 6, 3
    else:                                   # cells of 20
        a, left, top, zero, point, step = mt.Fine(shape, PAPER), 3, 3, 40, 5, 4
    x0, long = left + 2, step * len(INFLATION)

    def y(v):
        return round(zero - point * v)

    a.box(x0, y(6), long, 4 * point, "q")
    a.box(x0, y(5), long, 2 * point, "y")
    a.box(left, top, 2, zero + 2 - top)
    a.box(left, zero, long + 2, 2)
    prev = None
    for i, (_, v) in enumerate(INFLATION):
        x, t = x0 + step * i, y(v) - 1
        if 2 <= v <= 6:
            a.box(x, t, step, 2)
            if prev is not None:
                a.box(x, min(t, prev), 2, abs(t - prev) + 2)
            prev = t
        else:
            a.box(x + 1, t, 2, 2)
            prev = None
    return a.image()
