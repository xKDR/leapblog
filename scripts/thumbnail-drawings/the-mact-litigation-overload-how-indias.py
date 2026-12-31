"""The MACT litigation overload: How India's regulatory trifecta forces cases into court.

Shows      The real streets of central Delhi. From nine cars, routes along the real roads all end at
           one court.
Yellow     The routes, and the court they all lead to.
Finding    "When regulation simultaneously mandates purchase, fixes prices without regard to risk, and
           imposes uncapped liability, it makes fighting every claim the most sensible financial
           strategy for insurers." More than a million claims await resolution.
Picture    Roads, water and parks from OpenStreetMap (ODbL). https://www.openstreetmap.org/copyright
Court      The Patiala House courts, New Delhi. Position checked against OpenStreetMap (28.6154 N,
           77.2348 E). Motor accident claims for New Delhi district are heard there: a list of Delhi's
           tribunals published on a Delhi district courts site in August 2023 has "PO MACT, New
           Delhi (Patiala House Courts)", and the page on Patiala House at session.delhi.gov.in lists
           a Motor Accident Claim Tribunal. The other districts of Delhi have tribunals of their own,
           so claims from the outer cars would not all come to this court.
Not data   The nine cars and their routes are illustrative, not accident records: the starting points
           were chosen to spread over the map. The article is about all of India; Delhi is an example,
           and the article does not name Patiala House.
"""
import heapq
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import thumblib as tl  # noqa: E402

SLUG = "the-mact-litigation-overload-how-indias"
FOLDER = "2026/02/" + SLUG
PAPER = "sage"
KIND = "real picture"
CREDIT = "Map data: OpenStreetMap contributors. Central Delhi, with the Patiala House district courts marked."
ALT = ("A street map of central Delhi on which yellow routes from nine cars all lead to one court, "
       "the Patiala House district courts.")

COURT = (77.2348, 28.6155)                       # Patiala House Courts, New Delhi
MAP = {"square": (77.225, 28.62, 11), "wide": (77.21, 28.62, 16)}       # what is fetched: centre, km wide
WINDOW = {"square": MAP["square"], "wide": (77.219, 28.617, 14)}        # what is shown, inside it
STARTS = {"square": ((8, 7), (30, 8), (54, 9), (6, 24), (58, 26), (8, 43), (25, 56), (40, 60), (58, 50)),
          "wide": ((8.6, 4), (22.5, 4), (41.5, 4), (6, 14), (58, 12), (6, 29), (19.5, 29.5), (29.2, 31.5), (44.7, 32.5))}


def car(b, x, y, k="m"):
    """A car seen from the side, 5 x 3 cells, centred on x, y."""
    x, y = x - 2.5, y - 1.6
    b.box(x - .4, y + .6, 5.8, 2.8, "g"); b.box(x + .6, y - .4, 3.8, 1.4, "g")
    b.box(x + 1, y, 3, 1, k); b.box(x, y + 1, 5, 1.4, k)
    b.box(x + .8, y + 2.4, 1, .8, k); b.box(x + 3.2, y + 2.4, 1, .8, k)


def court(b, x, y):
    """A small courthouse on a yellow tile, centred on x, y."""
    b.box(x - 6, y - 6, 12, 12, "g"); b.box(x - 5.5, y - 5.5, 11, 11, "y")
    for i, w in enumerate((1, 3, 5, 7)):
        b.box(x - w / 2, y - 4 + i, w, 1)
    for i in range(4):
        b.box(x - 3.5 + i * 2, y + .5, 1, 2.5)
    b.box(x - 4.5, y + 3.5, 9, 1)


def largest(graph):
    """The largest connected piece of the road network."""
    seen, best = set(), set()
    for s in graph:
        if s in seen:
            continue
        part, todo = {s}, [s]
        while todo:
            for t, _ in graph[todo.pop()]:
                if t not in part:
                    part.add(t); todo.append(t)
        seen |= part
        if len(part) > len(best):
            best = part
    return best


def draw(shape):
    b = tl.Board(shape, PAPER)
    v = tl.streets(*MAP[shape], "square", tl.CACHE / SLUG)
    if shape == "wide":
        v.box, v.shape = tl._window(*WINDOW[shape], shape), shape
    for pts in v.parks:
        if len(pts) > 3:
            b.poly([v.to(*p) for p in pts], "q")
    for pts in v.water:
        if pts[0] == pts[-1] and len(pts) > 3:
            b.poly([v.to(*p) for p in pts], "s")
    width = {"motorway": .55, "trunk": .5, "primary": .42, "secondary": .32, "tertiary": .24}
    graph = {}
    for kind, pts in sorted(v.roads, key=lambda r: width.get(r[0], .2)):
        q = [v.to(*p) for p in pts]
        b.line(q, width.get(kind, .2), tl.mix(b.p["s"], b.p["m"], .55))
        n = [(round(x, 2), round(y, 2)) for x, y in q]
        for c, d in zip(n, n[1:]):
            if shape == "wide" and not all(1.5 < x < 62.5 and 1.5 < y < 34.5 for x, y in (c, d)):
                continue                                       # no route may leave the picture
            w = math.dist(c, d) / (1.25 if kind in ("trunk", "primary", "motorway") else 1)
            graph.setdefault(c, []).append((d, w)); graph.setdefault(d, []).append((c, w))
    cx, cy = v.to(*COURT)
    best = largest(graph)
    near = lambda x, y: min(best, key=lambda n: math.dist(n, (x, y)))
    end = near(cx, cy)
    dist, back, heap = {end: 0}, {}, [(0, end)]                # shortest ways to the court, from everywhere
    while heap:
        d, n = heapq.heappop(heap)
        if d > dist[n]:
            continue
        for t, w in graph[n]:
            if d + w < dist.get(t, 1e9):
                dist[t], back[t] = d + w, n
                heapq.heappush(heap, (d + w, t))
    starts = [near(*p) for p in STARTS[shape]]
    routes = []
    for s in starts:
        r = [s]
        while r[-1] != end:
            r.append(back[r[-1]])
        routes.append(r)
    for w, k in ((1.25, "m"), (.75, "y")):
        for r in routes:
            b.line(r, w, k)
            for x, y in r:
                b.dot(x, y, w / 2, k)
    for s in starts:
        car(b, *s)
    court(b, cx, cy)
    return b.image()
