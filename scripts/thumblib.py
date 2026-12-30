"""Found pictures for thumbnails: fetch a picture anyone may reuse, recolour it
into one of the journal's papers, and draw on top of it.

This is the library behind option B of prompts/thumbnails/article-to-thumbnail.md
("the real picture"). scripts/fetch-picture.py is its command line; a drawing
function in scripts/make-thumbnails.py uses it through the Found class there.

The recipe, always the same three steps:

  1. Fetch    terrain(), outline(), satellite(), nightlights(), streets(), powerlines(), commons()
              Every fetch is cached under _cache/thumbnails/ and adds a record
              (what, where from, licence, credit) to sources.json in the
              article's working folder. commons() refuses a licence that does
              not allow changes or that would bind the journal's own licence.
  2. Recolour lum(), ramp(), poster(), clean(), mosaic()
              The picture's tones become the paper's ground, pale shade, middle
              shade and main colour. No other colour survives.
  3. Draw     Board: square pixels and dots in the 25-unit cells of the approved
              drawings (64 x 64 square, 64 x 36 wide). Yellow is the finding.

What may be fetched, and what each source asks for:

  Natural Earth                 public domain, nothing asked
  Terrain Tiles on AWS          open data (mostly NASA SRTM); a short credit
  Sentinel-2, Copernicus        free to use and change; the credit
                                "Contains modified Copernicus Sentinel data YEAR"
  NASA Black Marble             lights at night, 2016; public domain
  OpenStreetMap                 roads, railways, water and parks of a city; open
                                (ODbL), with the credit "Map data: OpenStreetMap
                                contributors"
  Wikimedia Commons             only files marked public domain, CC0 or CC BY;
                                CC BY needs the author, the licence and
                                "changed" in the credit

Never: Google Earth or Google Maps pictures, news or stock photographs, anything
marked SA, NC or ND, and ordinary street photographs (they do not take the
recolouring well). Never draw India's outer boundary from these files: open
world datasets draw it differently from the Survey of India.
"""
import json
import math
import pathlib
import re
import struct
import time
import urllib.parse
import urllib.request
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "_cache" / "thumbnails"
SHARED = CACHE / "_shared"                 # tiles and world files, shared by every article
AGENT = {"User-Agent": "thumbnail-tools/1.0"}

SS, U = 2, 25                              # drawn at 2x; one cell is 25 px of the finished picture
SIZES = {"square": (1600, 1600), "wide": (1600, 900)}
PAPERS = {  # ground, main shapes, middle shade, pale shade
    "beige": ("#F1E9D6", "#161615", "#C3B797", "#DDD2B8"),
    "sage": ("#CFDDD0", "#161615", "#94AC99", "#B7CAB9"),
    "blush": ("#F3D6CC", "#161615", "#CF9D90", "#E4BCB0"),
    "black": ("#161615", "#FFF3DC", "#8B8677", "#34332F"),    # night only
}
YELLOW = "#FFCE00"

# Natural Earth draws these differently from the Survey of India: do not use its outlines for them.
DISPUTED = {"jammu and kashmir", "ladakh", "arunachal pradesh", "india"}
ALLOWED = re.compile(r"^(public domain|pd\b.*|cc0( 1\.0)?|cc[ -]by( \d\.\d)?( [a-z]{2,3})?)$", re.I)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def pal(paper):
    """The five colours of a paper: g ground, m main, s middle, q pale, y yellow."""
    p = dict(zip("gmsq", map(rgb, PAPERS[paper])))
    p["y"] = rgb(YELLOW)
    return p


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


# Hosts that refuse callers who ask too fast. Every process that uses this file (several people or
# agents may be fetching at once) takes its turn through one lock file per host, so requests to a
# host are spaced at least this many seconds apart across all of them.
SPACING = {"commons.wikimedia.org": 3.0, "upload.wikimedia.org": 1.5, "nominatim.openstreetmap.org": 2.5,
           "overpass-api.de": 4.0, "overpass.kumi.systems": 4.0, "overpass.private.coffee": 4.0, "photon.komoot.io": 1.0, "earth-search.aws.element84.com": 0.5}


def _turn(url):
    """Wait for this process's turn to call the host of `url`."""
    host = urllib.parse.urlsplit(url).netloc
    gap = SPACING.get(host)
    if not gap:
        return
    import fcntl
    (SHARED / "turns").mkdir(parents=True, exist_ok=True)
    with open(SHARED / "turns" / host, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        try:
            last = float(f.read().strip() or 0)
        except ValueError:
            last = 0.0
        wait = last + gap - time.time()
        if wait > 0:
            time.sleep(min(wait, 60))
        f.seek(0); f.truncate(); f.write(str(time.time())); f.flush()


def _get(url, data=None, headers=None, timeout=120, tries=5):
    for i in range(tries):
        _turn(url)
        try:
            req = urllib.request.Request(url, data, {**AGENT, **(headers or {})})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except Exception as e:                                  # refused for asking too fast, or a network hiccup
            if i == tries - 1:
                host = urllib.parse.urlsplit(url).netloc
                raise SystemExit(f"fetch: {host} did not answer after {tries} tries ({e}). Wait a minute and try again, "
                                 "or use another kind of picture.")
            busy = getattr(e, "code", 0) in (429, 503, 509, 629)
            time.sleep((20 if busy else 4) * (i + 1))


def note(work, record):
    """Add a record to sources.json in the article's working folder (replacing one with the same key)."""
    work = pathlib.Path(work)
    work.mkdir(parents=True, exist_ok=True)
    f = work / "sources.json"
    all_ = json.loads(f.read_text()) if f.exists() else []
    all_ = [r for r in all_ if r.get("key") != record["key"]] + [record]
    f.write_text(json.dumps(all_, indent=1, ensure_ascii=False) + "\n")
    return record


def credit(work):
    """One credit line for everything fetched into a working folder, ready for `thumbnail-credit`."""
    f = pathlib.Path(work) / "sources.json"
    seen = []
    for r in json.loads(f.read_text()) if f.exists() else []:
        if r.get("credit") and r["credit"] not in seen:
            seen.append(r["credit"])
    return " ".join(seen)


# ---- 1. fetch ----------------------------------------------------------------
def _merc(lon, lat, z):
    k = 2 ** z * 256
    return (lon + 180) / 360 * k, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * k


class Terrain:
    """Heights in metres for a window of the Earth, and where a place falls in it.

    el      float32 array, one value per pixel (sea is 0 or below)
    to()    lon, lat -> position in the drawing's 25-unit cells
    """

    def __init__(self, el, z, x0, y0, shape):
        self.el, self.z, self.x0, self.y0, self.shape = el, z, x0, y0, shape

    def to(self, lon, lat):
        x, y = _merc(lon, lat, self.z)
        w, h = SIZES[self.shape]
        return (x - self.x0) / self.el.shape[1] * w / U, (y - self.y0) / self.el.shape[0] * h / U

    def relief(self, size=9):
        """How far the ground rises and falls within `size` pixels: large on a mountain front, small on a plateau."""
        lo, hi = float(self.el.min()), float(self.el.max())
        im = Image.fromarray(((self.el - lo) / max(hi - lo, 1) * 255).astype(np.uint8))
        top = np.asarray(im.filter(ImageFilter.MaxFilter(size)), np.float32)
        bot = np.asarray(im.filter(ImageFilter.MinFilter(size)), np.float32)
        return (top - bot) / 255 * (hi - lo)

    def mask(self, rings):
        """A true/false array of the pixels inside the rings of outline()."""
        m = Image.new("L", self.el.shape[::-1], 0)
        d = ImageDraw.Draw(m)
        for ring in rings:
            d.polygon([(x - self.x0, y - self.y0) for x, y in (_merc(lon, lat, self.z) for lon, lat in ring)], fill=255)
        return np.asarray(m) > 127


def terrain(lon, lat, width_deg, shape="square", work=None):
    """Heights around (lon, lat), `width_deg` degrees of longitude wide, in the proportions of `shape`."""
    w, h = SIZES[shape]
    z = max(3, min(12, math.ceil(math.log2(w * 360 / (256 * width_deg)))))
    cx, cy = _merc(lon, lat, z)
    pw = width_deg / 360 * 2 ** z * 256
    ph = pw * h / w
    x0, y0, x1, y1 = cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    big = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), np.float32)
    folder = SHARED / "terrain"
    folder.mkdir(parents=True, exist_ok=True)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            f = folder / f"{z}-{tx}-{ty}.png"
            if not f.exists():
                f.write_bytes(_get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"))
            a = np.asarray(Image.open(f).convert("RGB"), np.float32)
            big[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = \
                a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    left, top = round(x0 - tx0 * 256), round(y0 - ty0 * 256)
    el = big[top:top + round(ph), left:left + round(pw)]
    if work:
        note(work, {"key": "terrain", "kind": "terrain", "what": f"heights around {lat:.2f} N, {lon:.2f} E, {width_deg} degrees wide",
                    "from": "Terrain Tiles on AWS (Mapzen), built mostly from NASA SRTM",
                    "url": "https://registry.opendata.aws/terrain-tiles/", "licence": "open data",
                    "credit": "Terrain: Mapzen terrain tiles, from NASA SRTM and other open data."})
    return Terrain(el, z, tx0 * 256 + left, ty0 * 256 + top, shape)


def outline(name, work=None):
    """The outline of a state or province, from Natural Earth: a list of rings of (lon, lat)."""
    if name.strip().lower() in DISPUTED:
        raise SystemExit(f"outline: Natural Earth draws {name} differently from the Survey of India. Use another source.")
    f = SHARED / "natural-earth" / "admin-1.geojson"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(_get("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
                           "ne_10m_admin_1_states_provinces.geojson", timeout=600))
    hits = [x for x in json.loads(f.read_text())["features"] if (x["properties"].get("name") or "").lower() == name.lower()]
    if not hits:
        raise SystemExit(f"outline: Natural Earth has no state or province named {name!r}")
    g = hits[0]["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    if work:
        note(work, {"key": f"outline-{name.lower()}", "kind": "outline", "what": f"outline of {name}", "from": "Natural Earth",
                    "url": "https://www.naturalearthdata.com/", "licence": "public domain", "credit": "Outline: Natural Earth."})
    return [[tuple(p[:2]) for p in poly[0]] for poly in polys]


def _utm(lon, lat, zone):
    a, f = 6378137.0, 1 / 298.257223563
    e2, k0 = f * (2 - f), 0.9996
    phi, lam0 = math.radians(lat), math.radians(zone * 6 - 183)
    n = a / math.sqrt(1 - e2 * math.sin(phi) ** 2)
    t, c, aa = math.tan(phi) ** 2, e2 / (1 - e2) * math.cos(phi) ** 2, (math.radians(lon) - lam0) * math.cos(phi)
    m = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * phi
             - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * phi)
             + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * phi) - 35 * e2 ** 3 / 3072 * math.sin(6 * phi))
    east = k0 * n * (aa + (1 - t + c) * aa ** 3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * e2 / (1 - e2)) * aa ** 5 / 120) + 500000
    north = k0 * (m + n * math.tan(phi) * (aa * aa / 2 + (5 - t + 9 * c + 4 * c * c) * aa ** 4 / 24
                                           + (61 - 58 * t + t * t + 600 * c - 330 * e2 / (1 - e2)) * aa ** 6 / 720))
    return east, north if lat >= 0 else north + 10000000


def _cog_window(url, lon, lat, half_m):
    """A square from a Sentinel-2 true-colour file, reading only the tiles it needs. None if it leaves the scene."""
    rng = lambda a, n: _get(url, headers={"Range": f"bytes={a}-{a + n - 1}"})
    head = rng(0, 262144)
    bo = "<" if head[:2] == b"II" else ">"
    if struct.unpack(bo + "H", head[2:4])[0] != 42:
        return None
    off = struct.unpack(bo + "I", head[4:8])[0]
    count = struct.unpack(bo + "H", head[off:off + 2])[0]
    size, fmt = {1: 1, 2: 1, 3: 2, 4: 4, 12: 8, 16: 8}, {1: "B", 3: "H", 4: "I", 12: "d", 16: "Q"}
    tags = {}
    for i in range(count):
        e = head[off + 2 + 12 * i: off + 14 + 12 * i]
        tag, typ, cnt = struct.unpack(bo + "HHI", e[:8])
        if typ not in size:
            continue
        sz = size[typ] * cnt
        if sz <= 4:
            raw = e[8:8 + sz]
        else:
            p = struct.unpack(bo + "I", e[8:12])[0]
            raw = head[p:p + sz] if p + sz <= len(head) else rng(p, sz)
        tags[tag] = raw.decode("latin1") if typ == 2 else struct.unpack(bo + fmt[typ] * cnt, raw)
    width, height, comp = tags[256][0], tags[257][0], tags[259][0]
    tw, th, pred = tags[322][0], tags[323][0], tags.get(317, (1,))[0]
    offs, cnts = tags[324], tags[325]
    sx, sy = tags[33550][:2]
    x0, y0 = tags[33922][3], tags[33922][4]
    epsg = dict(zip(tags[34735][4::4], tags[34735][7::4])).get(3072)
    east, north = _utm(lon, lat, epsg % 100)
    px, py, r = (east - x0) / sx, (y0 - north) / sy, half_m / sx
    c0, r0, c1, r1 = (int(round(v)) for v in (px - r, py - r, px + r, py + r))
    if c0 < 0 or r0 < 0 or c1 > width or r1 > height or comp not in (1, 8, 32946):
        return None
    across = -(-width // tw)
    out = np.zeros((r1 - r0, c1 - c0, 3), np.uint8)
    for ty in range(r0 // th, (r1 - 1) // th + 1):
        for tx in range(c0 // tw, (c1 - 1) // tw + 1):
            i = ty * across + tx
            if not cnts[i]:
                continue
            raw = rng(offs[i], cnts[i])
            raw = raw if comp == 1 else zlib.decompress(raw)
            t = np.frombuffer(raw, np.uint8).reshape(th, tw, 3)
            if pred == 2:
                t = np.cumsum(t, axis=1, dtype=np.uint8)
            ys, xs = ty * th, tx * tw
            a0, b0, a1, b1 = max(r0, ys), max(c0, xs), min(r1, ys + th), min(c1, xs + tw)
            out[a0 - r0:a1 - r0, b0 - c0:b1 - c0] = t[a0 - ys:a1 - ys, b0 - xs:b1 - xs]
    return out


def satellite(lon, lat, half_km, work, start=None, end=None, cloud=2):
    """A Sentinel-2 true-colour picture: a square reaching `half_km` each way from (lon, lat), 10 m a pixel.

    The newest scene between `start` and `end` (YYYY-MM-DD) with under `cloud` per cent cloud that
    holds the whole square. Defaults to the last twelve months.
    """
    work = pathlib.Path(work)
    end = end or time.strftime("%Y-%m-%d")
    start = start or f"{int(end[:4]) - 1}{end[4:]}"
    key = f"s2-{lon:.4f}-{lat:.4f}-{half_km:g}-{start}-{end}"
    f = work / "sources" / f"{key}.png"
    if f.exists():
        return Image.open(f).convert("RGB")
    body = {"collections": ["sentinel-2-l2a"], "intersects": {"type": "Point", "coordinates": [lon, lat]},
            "datetime": f"{start}T00:00:00Z/{end}T23:59:59Z", "query": {"eo:cloud_cover": {"lt": cloud}}, "limit": 24,
            "sortby": [{"field": "properties.datetime", "direction": "desc"}]}
    found = json.loads(_get("https://earth-search.aws.element84.com/v1/search", json.dumps(body).encode(),
                            {"Content-Type": "application/json"}))["features"]
    for scene in found:
        a = _cog_window(scene["assets"]["visual"]["href"], lon, lat, half_km * 1000)
        if a is None or (a.max(-1) == 0).mean() > 0.01:        # leaves the scene, or the edge of the satellite's path
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(a).save(f)
        day = scene["properties"]["datetime"][:10]
        note(work, {"key": key, "kind": "satellite", "what": f"{2 * half_km:g} km around {lat:.4f} N, {lon:.4f} E on {day}",
                    "from": f"Sentinel-2, scene {scene['id']}", "url": scene["assets"]["visual"]["href"],
                    "licence": "Copernicus Sentinel data: free to use and change",
                    "credit": f"Contains modified Copernicus Sentinel data {day[:4]}.", "file": f"sources/{f.name}"})
        return Image.fromarray(a)
    raise SystemExit(f"satellite: no cloud-free Sentinel-2 scene holds the whole square ({len(found)} tried). "
                     "Try a smaller half_km, other dates, or a higher cloud limit.")


class View:
    """A picture or a set of map lines covering a window of the Earth, and where a place falls in it.

    im      the picture (nightlights), or None
    to()    lon, lat -> position in the drawing's 25-unit cells
    """

    def __init__(self, west, south, east, north, shape, im=None):
        self.box, self.shape, self.im = (west, south, east, north), shape, im

    def to(self, lon, lat):
        west, south, east, north = self.box
        w, h = SIZES[self.shape]
        return (lon - west) / (east - west) * w / U, (north - lat) / (north - south) * h / U


def _window(lon, lat, width_km, shape):
    """The lon/lat box `width_km` wide about a point, in the proportions of `shape`."""
    w, h = SIZES[shape]
    dx = width_km / (111.32 * math.cos(math.radians(lat)))
    dy = width_km * h / w / 110.57
    return lon - dx / 2, lat - dy / 2, lon + dx / 2, lat + dy / 2


def nightlights(lon, lat, width_km, shape="square", work=None):
    """Lights at night around a point, from NASA's Black Marble (2016, about 500 m a pixel): view.im is the picture.

    Good from about 60 km wide (a city) to a few thousand (a country). It is the 2016 picture: never
    use it to show a change over time."""
    west, south, east, north = _window(lon, lat, width_km, shape)
    w, h = SIZES[shape]
    f = SHARED / "nightlights" / f"{lon:.3f}-{lat:.3f}-{width_km:g}-{shape}.png"
    if not f.exists():
        q = urllib.parse.urlencode({"SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.3.0", "LAYERS": "VIIRS_Black_Marble",
                                    "CRS": "EPSG:4326", "BBOX": f"{south},{west},{north},{east}", "WIDTH": w, "HEIGHT": h,
                                    "FORMAT": "image/png", "TIME": "2016-01-01"})
        data = _get("https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?" + q)
        if data[:4] != b"\x89PNG":
            raise SystemExit("nightlights: NASA GIBS did not return a picture: " + data[:200].decode("latin1"))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    if work:
        note(work, {"key": "nightlights", "kind": "nightlights", "what": f"lights at night, {width_km:g} km around {lat:.2f} N, {lon:.2f} E, 2016",
                    "from": "NASA Black Marble 2016, through NASA GIBS", "url": "https://earthdata.nasa.gov/gibs",
                    "licence": "public domain", "credit": "Night lights: NASA Black Marble, 2016."})
    return View(west, south, east, north, shape, Image.open(f).convert("RGB"))


ROADS = ("motorway", "trunk", "primary", "secondary", "tertiary")


def streets(lon, lat, width_km, shape="square", work=None, minor=False, buildings=False):
    """The real map of a place from OpenStreetMap: a View with .roads, .rail, .water and .parks.

    roads   list of (class, [(lon, lat), ...]); class is one of ROADS (and "minor" if asked for)
    rail    list of lines; water and parks: lists of closed outlines
    Good up to about 40 km wide; ask for minor streets only under about 5 km.
    buildings=True adds .buildings, a list of closed outlines with each building's name ("" if it has
    none); ask for it only under about 4 km.
    """
    west, south, east, north = _window(lon, lat, width_km, shape)
    f = SHARED / "osm" / f"{lon:.4f}-{lat:.4f}-{width_km:g}-{shape}{'-minor' if minor else ''}{'-buildings' if buildings else ''}.json"
    if not f.exists():
        kinds = "|".join(ROADS + (("residential", "unclassified", "living_street") if minor else ()))
        box = f"({south},{west},{north},{east})"
        q = (f'[out:json][timeout:90];(way["highway"~"^({kinds})$"]{box};way["railway"="rail"]{box};'
             f'way["natural"="water"]{box};way["leisure"~"^(park|garden)$"]{box};way["landuse"="forest"]{box};'
             f'relation["natural"="water"]{box};' + (f'way["building"]{box};' if buildings else "") + ');out geom;')
        data = _overpass(q)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    v = View(west, south, east, north, shape)
    v.roads, v.rail, v.water, v.parks, v.buildings = [], [], [], [], []
    def take(tags, geom):
        pts = [(p["lon"], p["lat"]) for p in geom if p]
        if len(pts) < 2:
            return
        if "building" in tags:
            v.buildings.append((tags.get("name", ""), pts))
        elif "highway" in tags:
            v.roads.append((tags["highway"] if tags["highway"] in ROADS else "minor", pts))
        elif tags.get("railway") == "rail":
            v.rail.append(pts)
        elif tags.get("natural") == "water":
            v.water.append(pts)
        elif "leisure" in tags or tags.get("landuse") == "forest":
            v.parks.append(pts)
    for e in json.loads(f.read_text())["elements"]:
        if e["type"] == "way" and "geometry" in e:
            take(e.get("tags", {}), e["geometry"])
        elif e["type"] == "relation":
            for m in e.get("members", []):
                if m.get("role") == "outer" and "geometry" in m:
                    take(e.get("tags", {}), m["geometry"])
    if work:
        note(work, {"key": "streets", "kind": "streets", "what": f"roads, railways, water and parks, {width_km:g} km around {lat:.3f} N, {lon:.3f} E",
                    "from": "OpenStreetMap, through the Overpass API", "url": "https://www.openstreetmap.org/copyright",
                    "licence": "ODbL", "credit": "Map data: OpenStreetMap contributors."})
    return v


OVERPASS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
            "https://overpass.private.coffee/api/interpreter")


def _overpass(query, timeout=240):
    """Ask OpenStreetMap's Overpass service, trying its public mirrors in turn."""
    last = None
    for url in OVERPASS:
        try:
            data = _get(url, urllib.parse.urlencode({"data": query}).encode(), timeout=timeout, tries=2)
            json.loads(data)
            return data
        except (SystemExit, ValueError) as e:
            last = e
    raise SystemExit(f"overpass: no OpenStreetMap server answered ({last})")


def powerlines(west, south, east, north, shape="square", work=None, kv=400):
    """The real high-voltage grid inside a lon/lat box, from OpenStreetMap: a View with .lines,
    a list of (kilovolts, [(lon, lat), ...]), for lines of `kv` kilovolts and above, and .stations,
    a list of (lon, lat) of substations at that voltage. Give the box the proportions of `shape`
    (use _window() for a box about a point). For a whole country ask for 400 or 765 kV only."""
    f = SHARED / "osm" / f"power-{west:.2f}-{south:.2f}-{east:.2f}-{north:.2f}-{kv}.json"
    if not f.exists():
        box = f"({south},{west},{north},{east})"
        q = f'[out:json][timeout:200];(way["power"="line"]["voltage"]{box};node["power"="substation"]["voltage"]{box};way["power"="substation"]["voltage"]{box};);out geom;'
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(_overpass(q))
    def top(v):
        nums = [int(x) for x in re.findall(r"\d+", v or "")]
        return max(nums) / 1000 if nums else 0
    v = View(west, south, east, north, shape)
    v.lines, v.stations = [], []
    for e in json.loads(f.read_text())["elements"]:
        k = top(e.get("tags", {}).get("voltage"))
        if k < kv:
            continue
        if e["type"] == "way" and e.get("tags", {}).get("power") == "line" and "geometry" in e:
            v.lines.append((k, [(p["lon"], p["lat"]) for p in e["geometry"]]))
        elif e.get("tags", {}).get("power") == "substation":
            if e["type"] == "node":
                v.stations.append((e["lon"], e["lat"]))
            elif "geometry" in e:
                g = e["geometry"]
                v.stations.append((sum(p["lon"] for p in g) / len(g), sum(p["lat"] for p in g) / len(g)))
    if work:
        note(work, {"key": "powerlines", "kind": "powerlines", "what": f"power lines of {kv} kV and above",
                    "from": "OpenStreetMap, through the Overpass API", "url": "https://www.openstreetmap.org/copyright",
                    "licence": "ODbL", "credit": "Power lines: OpenStreetMap contributors."})
    return v


def _plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def _commons(params, tries=5):
    """One question to the Wikimedia Commons API. Its search often answers "too busy": wait and ask again."""
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", **params})
    for i in range(tries):
        d = json.loads(_get(url))
        if "error" not in d:
            return d
        time.sleep(8 * (i + 1))
    raise SystemExit(f"commons: Wikimedia is too busy ({d['error'].get('code')}). Wait a minute and try again.")


def commons_info(title, width=2400, page=None):
    size = {"iiurlparam": f"page{page}-{width or 2400}px"} if page else ({"iiurlwidth": width} if width else {})
    page = next(iter(_commons({"titles": title, "prop": "imageinfo", "iiprop": "url|size|extmetadata", **size})["query"]["pages"].values()))
    if "imageinfo" not in page:
        raise SystemExit(f"commons: no file called {title!r}")
    ii = page["imageinfo"][0]
    em = ii.get("extmetadata", {})
    g = lambda k: _plain((em.get(k) or {}).get("value", "")) if isinstance(em, dict) else ""
    return {"title": page["title"], "page": ii["descriptionurl"], "licence": g("LicenseShortName"), "author": g("Artist"),
            "date": g("DateTimeOriginal")[:10], "get": ii.get("thumburl", ii["url"]), "size": [ii["width"], ii["height"]]}


def commons_search(words, limit=12):
    """Files on Wikimedia Commons matching `words`, each with its licence and whether we may use it."""
    pages = _commons({"generator": "search", "gsrsearch": words + " filetype:bitmap", "gsrnamespace": 6, "gsrlimit": limit,
                      "prop": "imageinfo", "iiprop": "size|extmetadata",
                      "iiextmetadatafilter": "LicenseShortName|Artist|DateTimeOriginal"}).get("query", {}).get("pages", {})
    out = []
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = p["imageinfo"][0]
        em = ii.get("extmetadata") or {}
        g = lambda k: _plain((em.get(k) or {}).get("value", "")) if isinstance(em, dict) else ""
        out.append({"title": p["title"], "size": f'{ii["width"]}x{ii["height"]}', "licence": g("LicenseShortName"),
                    "author": g("Artist")[:40], "date": g("DateTimeOriginal")[:10], "usable": bool(ALLOWED.match(g("LicenseShortName")))})
    return out


def commons(title, work, width=2400, page=None):
    """A file from Wikimedia Commons, only if its licence is public domain, CC0 or CC BY.

    width=None fetches the full-size original (for cropping deep into a large chart).
    page=N fetches page N of a PDF or DjVu (an old law volume, a report)."""
    work = pathlib.Path(work)
    info = commons_info(title, width, page)
    if not ALLOWED.match(info["licence"]):
        raise SystemExit(f"commons: {info['title']} is marked {info['licence']!r}. Only public domain, CC0 and CC BY may be used.")
    key = "commons-" + re.sub(r"[^a-z0-9]+", "-", info["title"].lower().removeprefix("file:").rsplit(".", 1)[0]).strip("-")[:60]
    key += (f"-page-{page}" if page else "") + ("-full" if not width and not page else "")
    f = next(iter((work / "sources").glob(key + ".*")), None)
    if not f:
        data = _get(info["get"])
        f = work / "sources" / (key + (".png" if data[:4] == b"\x89PNG" else ".jpg"))
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    free = not info["licence"].lower().startswith("cc") or info["licence"].lower().startswith("cc0")
    who = info["author"] or "unknown author"
    text = (f"{who}, {info['date'][:4] or 'undated'}, public domain, via Wikimedia Commons." if free else
            f"{who}, {info['licence']}, via Wikimedia Commons, changed.")
    note(work, {"key": key, "kind": "commons", "what": info["title"], "from": "Wikimedia Commons", "url": info["page"],
                "licence": info["licence"], "credit": text, "file": f"sources/{f.name}"})
    return Image.open(f).convert("RGB")


def place(name):
    """Where a named place is: a list of (lon, lat, display name), from OpenStreetMap data.

    Asks Photon first (it tolerates many callers), then Nominatim."""
    q = urllib.parse.urlencode({"q": name, "limit": 3})
    try:
        out = []
        for ft in json.loads(_get("https://photon.komoot.io/api/?" + q, tries=2))["features"]:
            p = ft["properties"]
            label = ", ".join(str(p[k]) for k in ("name", "street", "district", "city", "state", "country") if p.get(k))
            out.append((float(ft["geometry"]["coordinates"][0]), float(ft["geometry"]["coordinates"][1]), label))
        if out:
            return out
    except (SystemExit, KeyError, ValueError):
        pass
    q = urllib.parse.urlencode({"q": name, "format": "json", "limit": 3})
    return [(float(r["lon"]), float(r["lat"]), r["display_name"]) for r in json.loads(_get("https://nominatim.openstreetmap.org/search?" + q, tries=2))]


def drawing_tools():
    """The module scripts/make-thumbnails.py (Pixel, Fine, Clean, Scene, Found and its helpers), loaded once.
    For a drawing kept in its own file under scripts/thumbnail-drawings/."""
    import importlib.util
    import sys
    if "make_thumbnails" not in sys.modules:
        spec = importlib.util.spec_from_file_location("make_thumbnails", ROOT / "scripts" / "make-thumbnails.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["make_thumbnails"] = mod
        spec.loader.exec_module(mod)
    return sys.modules["make_thumbnails"]


# ---- 2. recolour -------------------------------------------------------------
def lum(im):
    """Brightness of a picture, 0 to 1."""
    a = np.asarray(im.convert("RGB") if isinstance(im, Image.Image) else im, np.float32) / 255
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def soft(g, radius):
    """Blur a 0-to-1 array a little, so that flat tones come out in clean patches."""
    return np.asarray(Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255


def ramp(g, stops):
    """Smooth tones: 0-to-1 values run through (position, colour) stops. For night lights and printed charts only."""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(g, xs, [s[1][c] for s in stops]) for c in range(3)], -1).astype(np.uint8)


def poster(g, cuts, cols):
    """Flat tones, the usual choice: below cuts[0] is cols[0], and so on."""
    out = np.zeros(g.shape + (3,), np.uint8)
    idx = np.digitize(g, cuts)
    for i, c in enumerate(cols):
        out[idx == i] = c
    return out


def clean(arr, size=7):
    """Take the specks out of a flat-tone picture."""
    return np.array(Image.fromarray(arr).quantize(16, dither=Image.NONE).filter(ImageFilter.ModeFilter(size)).convert("RGB"))


def mosaic(g, cuts, cols, shape="square"):
    """Square pixels in flat tones, one per 25-unit cell. Only for very simple shapes."""
    w, h = SIZES[shape]
    small = np.asarray(Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)).resize((w // U, h // U), Image.BOX), np.float32) / 255
    return np.asarray(Image.fromarray(poster(small, cuts, cols)).resize((w * SS, h * SS), Image.NEAREST))


def crop(im, cx, cy, half):
    """A square of a picture: centre and half-width in its own pixels."""
    return im.crop((round(cx - half), round(cy - half), round(cx + half), round(cy + half)))


# ---- 3. draw -----------------------------------------------------------------
class Board:
    """The finished picture: the recoloured ground with the drawn layer on it.

    Positions and sizes are in cells of 25 px (64 x 64 square, 64 x 36 wide) and may be fractions.
    Colours: g ground, m main, s middle, q pale, y yellow, or an (r, g, b).
    """

    def __init__(self, shape, paper):
        self.shape, self.paper, self.p = shape, paper, pal(paper)
        self.w, self.h = SIZES[shape]
        self.cols, self.rows = self.w // U, self.h // U
        self.im = Image.new("RGB", (self.w * SS, self.h * SS), self.p["g"])
        self.d = ImageDraw.Draw(self.im)

    def fit(self, a, order=Image.BICUBIC):
        """A 2-D array (heights, brightness, a mask) stretched to the drawing's size, ready for cutting into tones."""
        im = Image.fromarray(np.asarray(a, np.float32), "F").resize((self.w * SS, self.h * SS), order)
        return np.asarray(im)

    def cover(self, im):
        """A picture cut to the drawing's proportions about its centre and enlarged to the drawing's size."""
        im = im if isinstance(im, Image.Image) else Image.fromarray(im)
        w, h = im.size
        k = min(w / self.w, h / self.h)
        cw, ch = self.w * k, self.h * k
        return im.crop((round((w - cw) / 2), round((h - ch) / 2), round((w + cw) / 2), round((h + ch) / 2))) \
                 .resize((self.w * SS, self.h * SS), Image.LANCZOS)

    def ground(self, arr):
        """Lay the recoloured picture: an RGB array or image at the drawing's proportions."""
        im = arr if isinstance(arr, Image.Image) else Image.fromarray(arr)
        self.im = im.convert("RGB") if im.size == (self.w * SS, self.h * SS) else self.cover(im)
        self.d = ImageDraw.Draw(self.im)

    def col(self, k):
        return self.p[k] if isinstance(k, str) else tuple(k)

    def box(self, x, y, w=1, h=1, k="m"):
        s = U * SS
        self.d.rectangle([round(x * s), round(y * s), round((x + w) * s) - 1, round((y + h) * s) - 1], fill=self.col(k))

    def frame(self, x, y, w, h, k="m", t=1):
        self.box(x, y, w, t, k); self.box(x, y + h - t, w, t, k)
        self.box(x, y, t, h, k); self.box(x + w - t, y, t, h, k)

    def dot(self, x, y, r, k="m"):
        s = U * SS
        self.d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=self.col(k))

    def poly(self, pts, k="m"):
        s = U * SS
        self.d.polygon([(x * s, y * s) for x, y in pts], fill=self.col(k))

    def line(self, pts, w=0.3, k="m"):
        """A clean line of width w through points (in cells), with round joins: roads, rivers, railways."""
        s = U * SS
        self.d.line([(x * s, y * s) for x, y in pts], fill=self.col(k), width=max(1, round(w * s)), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.dot(x, y, w / 2, k)

    def path(self, pts, k="m", t=1, step=2):
        """Square pixels of side t along straight runs, one every `step` cells; step = t makes a solid band."""
        done = 0.0
        for (a, b), (c, d) in zip(pts, pts[1:]):
            n = max(abs(c - a), abs(d - b))
            i = (-done) % step
            while n and i <= n + 1e-6:
                self.box(a + (c - a) * i / n, b + (d - b) * i / n, t, t, k)
                i += step
            done += n

    def curve(self, p0, p1, p2, k="m", t=0.5, gap=1.4):
        """A dotted curve of small squares from p0 to p2, bending toward p1."""
        pts = [tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p0, p1, p2)) for u in np.linspace(0, 1, 400)]
        acc, last = 0.0, pts[0]
        self.box(last[0] - t / 2, last[1] - t / 2, t, t, k)
        for q in pts[1:]:
            acc += math.dist(q, last)
            last = q
            if acc >= gap:
                self.box(q[0] - t / 2, q[1] - t / 2, t, t, k)
                acc = 0

    def ring(self, cx, cy, r, n, dr, k="m", phase=0.0):
        """n dots of radius dr on a circle."""
        for i in range(n):
            a = 2 * math.pi * (i + phase) / n
            self.dot(cx + r * math.cos(a), cy + r * math.sin(a), dr, k)

    def image(self):
        return self.im.resize((self.w, self.h), Image.LANCZOS)


def write(im, path, limit=900):
    """Save a thumbnail as PNG. A picture with smooth tones is cut to 256 colours if it would pass `limit` KB."""
    path = pathlib.Path(path)
    im.save(path, optimize=True)
    if path.stat().st_size > limit * 1024:
        im.quantize(256, method=Image.MEDIANCUT, dither=Image.NONE).save(path, optimize=True)
    return path.stat().st_size // 1024
