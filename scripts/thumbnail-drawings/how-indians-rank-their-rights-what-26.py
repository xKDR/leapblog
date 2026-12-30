"""How Indians rank their rights: what 26 interviews tell us about Article 19 and property.

Shows: a public building with six columns, three on each side. Where the middle one
should be, a home holds up the roof.
Yellow: the home: property, still carrying the building.
Finding: "In 1978, the Forty-Fourth Amendment removed the right to property from the
Constitution's catalogue of fundamental rights" (index.qmd, first paragraph), and yet
"Across backgrounds, respondents described property as livelihood, security, and
autonomy" ("What we heard", under "Property as cornerstone").
The six columns are the six freedoms still listed in Article 19(1): speech, assembly,
association, movement, residence and profession. The article speaks of "the Article 19(1)
freedoms" without saying how many there are; six is from the Constitution, not the article.
Illustrative: the building is no particular one. That property stands in the middle is
our choice, not the order of the list.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib  # noqa: E402

FOLDER = "2025/10/how-indians-rank-their-rights-what-26"
PAPER = "sage"
KIND = "object"
CREDIT = ""
ALT = "A black public building with three columns on each side and, where the middle column should be, a yellow home holding up the roof."

# For each shape: the pediment (top, steps, height of a step, cells each step adds on a side);
# the beam (top, height); the columns (top, height); the home (top, height of its walls);
# its door's height; the two steps at the foot (top, height)
PARTS = {
    "square": ((5, 8, 1.5, 3), (18, 4), (23, 30), (22, 21), 8, ((54, 3), (58, 3))),
    "wide": ((1.5, 7, 1, 3.5), (9.5, 2.5), (13, 17), (12, 8), 5, ((31, 1.5), (33.5, 1.5))),
}


def draw(shape):
    b = thumblib.Board(shape, PAPER)
    (top, steps, tall, out), beam, column, (roof, wall), door, (upper, lower) = PARTS[shape]
    for r in range(steps):
        b.box(32 - 4 - r * out, top + r * tall, 8 + r * 2 * out, tall)
    b.box(3, beam[0], 58, beam[1])
    for x in (4, 10, 16, 44, 50, 56):
        b.box(x, column[0], 4, column[1])
    for i in range(5):                            # the home: a stepped roof, then its walls
        b.box(30 - 2 * i, roof + 2 * i, 4 + 4 * i, 2, "y")
    b.box(25, roof + 10, 14, wall, "y")
    b.box(30, roof + 10 + wall - door, 4, door)
    b.box(3, upper[0], 58, upper[1])
    b.box(1, lower[0], 62, lower[1])
    return b.image()
