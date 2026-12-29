#!/usr/bin/env python3
"""Post-render: make every page load only what it needs, when it needs it.

Runs after scripts/localize-plotly.py, over the whole built site (_site).
Each step is idempotent: a page already rewritten is left as it is, so a
partial `quarto render some/page.qmd` is safe.

1. Charts (pages with Plotly figures)
   Quarto/plotly.py write a <script src=plotly.min.js> (4.8 MB) and a
   MathJax <script> (2.3 MB) into EVERY chart's output, plus require.js,
   jQuery and a broken `import "/js/vendor/plotly.min"` in the head. All of
   that goes. Each chart's own drawing script is kept but made inert
   (type="text/plain" data-leap-plot); js/lazy-load.js loads Plotly once,
   only when a chart comes near the screen (or is opened in the viewer),
   and then draws just the charts that are needed.

2. MathJax
   Removed from the head of every page. js/lazy-load.js loads it only on
   pages with math, when the first formula comes near the screen.

3. Images
   Every raster image in the page gets
     - width/height from the file, so nothing jumps while it loads
     - loading="lazy" decoding="async" (except the article's header image
       and the first hero slide, which get fetchpriority="high": they are
       what the reader sees first)
     - WebP versions at several widths (srcset + sizes), so a phone gets a
       ~480 px file instead of a 1600 px PNG. Animated GIFs become animated
       WebP. The original stays as `src` (fallback) and as data-full (the
       branded PNG download uses it); data-large is what the viewer opens.
   Encoded files are cached in _cache/img by content hash, so a rebuild
   only encodes images that changed.

4. Article thumbnails
   Each article has three: thumbnail.png (wide), thumbnail-square.png and
   thumbnail-tall.png. Wherever a page shows one, all that exist are put in a
   .leap-thumb box, and the stylesheet shows the one closest in shape to the
   box (the others are never downloaded). So nothing is cropped, the box also
   gets data-fit:
     - "whole"   the picture sits on plain paper: show all of it, and let the
                 paper colour (--paper, read from the file) fill the rest
     - "ground"  the same, but it stands on the bottom edge
     - "fill"    the picture runs off its edges (a map, a city): fill the box
   Nothing to set in the article: the three files only have to be there.

5. Render-blocking
   - Quarto's head scripts (search, Bootstrap, tippy, clipboard, nav) get
     `defer`: all their callers wait for DOMContentLoaded, which deferred
     scripts still run before.
   - The dark stylesheet (and dark syntax theme) stay: the site has a dark
     theme (theme/leap-dark.scss). They used to be removed, when Quarto
     shipped an unused dark copy.
"""
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys

OUT = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site")).resolve()
ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "_cache" / "img"

try:
    from PIL import Image
except ImportError:            # images are skipped, everything else still runs
    Image = None

CWEBP = shutil.which("cwebp")
GIF2WEBP = shutil.which("gif2webp")

# ---------------------------------------------------------------------------
# 4. article thumbnails
# ---------------------------------------------------------------------------
THUMB = re.compile(r'<img\b[^>]*\ssrc="([^"]*/|)thumbnail(?:-square)?\.png"[^>]*>')
SHAPES = (("square", "thumbnail-square.png"), ("wide", "thumbnail.png"), ("tall", "thumbnail-tall.png"))
_fit = {}


def fit(path):
    """How a picture meets its edges, and the colour of its paper."""
    if path not in _fit:
        with Image.open(path) as im:
            im = im.convert("RGB")
            w, h = im.size
            paper = im.getpixel((0, 0))
            same = lambda box: all(abs(a - p) < 6 and abs(b - p) < 6
                                   for (a, b), p in zip(im.crop(box).getextrema(), paper))
            sides = same((0, 0, w, 4)) and same((0, 0, 4, h - 4)) and same((w - 4, 0, w, h - 4))
            _fit[path] = ("fill" if not sides else "whole" if same((0, h - 4, w, h)) else "ground",
                          "#%02x%02x%02x" % paper)
    return _fit[path]


def thumbnails(html, page):
    if Image is None:
        return html

    def box(m):
        tag, folder = m.group(0), m.group(1)
        before = html[max(0, m.start() - 200):m.start()]
        if "leap-thumb-" in tag:
            return tag
        first = resolve(attr(tag, "src"), page)
        if not first:
            return tag
        # Quarto copies only the files a page names: bring the others along
        source = ROOT / first.parent.relative_to(OUT)
        found = []
        for shape, name in SHAPES:
            built = first.with_name(name)
            if (source / name).is_file() and not built.is_file():
                shutil.copyfile(source / name, built)
            if built.is_file():
                found.append((shape, name, *fit(built)))
        if len(found) < 2:
            return tag
        slot = next((s for s in ("leap-article-image", "leap-hero", "leap-card", "leap-row")
                     if s in before + tag), "leap-card")
        kinds = {f[2] for f in found}
        how = "fill" if "fill" in kinds else "ground" if "ground" in kinds else "whole"
        imgs = "".join(f'<img class="leap-thumb-{shape} {slot}-shape" src="{folder}{name}" alt="">'
                       for shape, name, *_ in found)
        has = " ".join(f[0] for f in found)
        return (f'<span class="leap-thumb" data-fit="{how}" data-has="{has}" '
                f'style="--paper: {found[0][3]}">{imgs}</span>')
    return THUMB.sub(box, html)


# ---------------------------------------------------------------------------
# 1. charts
# ---------------------------------------------------------------------------
CHART_JUNK = [
    # per-chart MathJax + its config line
    re.compile(r'<script src="/js/vendor/mathjax-tex-svg-full\.js"></script>'
               r'\s*<script>if \(window\.MathJax[^<]*</script>'),
    re.compile(r"<script>window\.PlotlyConfig = \{MathJaxConfig: 'local'\};</script>"),
    re.compile(r'<script charset="utf-8" src="/js/vendor/plotly\.min\.js"></script>'),
    # head: require.js + jQuery (only there for Jupyter widgets, unused)
    re.compile(r'<script src="/js/vendor/require\.min\.js"></script>\s*'),
    re.compile(r'<script src="/js/vendor/jquery\.min\.js"></script>\s*'),
    re.compile(r"<script type=\"application/javascript\">define\('jquery'[^<]*</script>\s*"),
    re.compile(r"<script>\s*window\.PlotlyConfig = \{MathJaxConfig: 'local'\};\s*"
               r"if \(window\.MathJax[^<]*</script>\s*"),
    # head: `import "/js/vendor/plotly.min"` — a 404 and a sixth Plotly load
    re.compile(r'<script type="module">import "/js/vendor/plotly\.min"</script>\s*'),
]
PLOT_SCRIPT = re.compile(r'<script>(\s*window\.PLOTLYENV=.*?)</script>', re.S)
TEX_IN_PLOT = re.compile(r'"\$[^"$]+\$"')


def lazy_charts(html):
    if "plotly-graph-div" not in html:
        return html
    for pat in CHART_JUNK:
        html = pat.sub("", html)

    def inert(m):
        body = m.group(1)
        flag = "mathjax" if TEX_IN_PLOT.search(body) else ""
        return f'<script type="text/plain" data-leap-plot="{flag}">{body}</script>'
    return PLOT_SCRIPT.sub(inert, html)


# ---------------------------------------------------------------------------
# 2. MathJax
# ---------------------------------------------------------------------------
HEAD_MATHJAX = re.compile(
    r'(\s*<script src="/js/vendor/polyfill-noop\.js"></script>)?'
    r'\s*<script src="/js/vendor/mathjax-tex-svg-full\.js" type="text/javascript"( async)?></script>')


def mathjax(html):
    # never in the head: js/lazy-load.js loads it when a formula (or a chart
    # with TeX labels) comes near the screen
    return HEAD_MATHJAX.sub("", html)


# ---------------------------------------------------------------------------
# 4. render-blocking head
# ---------------------------------------------------------------------------
DARK_LINK = re.compile(r'<link [^>]*class="quarto-color-scheme quarto-color-alternate"[^>]*>\s*')
HEAD_LIB = re.compile(r'<script src="([^"]*site_libs/[^"]+\.js)"></script>')


def unblock(html):
    # (dark theme in use: its <link>s are kept; see the note at the top)
    head_end = html.find("</head>")
    head = HEAD_LIB.sub(r'<script defer src="\1"></script>', html[:head_end])
    return head + html[head_end:]


# ---------------------------------------------------------------------------
# 3. images
# ---------------------------------------------------------------------------
IMG = re.compile(r"<img\b[^>]*>")
WIDTHS = (480, 800, 1200, 1600, 2400)
QUALITY = 82
SIZES = [   # (class or marker in the tag, sizes) — first match wins
    ("leap-article-image", "(max-width: 991px) 476px, 802px"),
    ("hx-slide", "(max-width: 767px) 100vw, 560px"),       # carousel: height-capped
    ("leap-hero", "(max-width: 991px) 476px, max(50vw, 680px)"),
    ("leap-card", "(max-width: 767px) 100vw, 400px"),
    ("leap-row", "(max-width: 767px) 100vw, 320px"),
]
DEFAULT_SIZES = "(max-width: 767px) 100vw, 760px"
_info = {}


def attr(tag, name):
    m = re.search(r'\s%s="([^"]*)"' % re.escape(name), tag)
    return m.group(1) if m else None


def set_attr(tag, name, value):
    if attr(tag, name) is not None:
        return re.sub(r'\s%s="[^"]*"' % re.escape(name), f' {name}="{value}"', tag, count=1)
    return tag[:-1].rstrip("/").rstrip() + f' {name}="{value}">'


def pick_sizes(html, at, tag):
    context = html[max(0, at - 200):at] + tag      # the tag and what wraps it
    return next((s for k, s in SIZES if k in context), DEFAULT_SIZES)


def resolve(src, page):
    if not src or src.startswith(("data:", "http:", "https:", "//")):
        return None
    clean = src.split("?")[0].split("#")[0]
    p = (OUT / clean.lstrip("/")) if clean.startswith("/") else (page.parent / clean)
    p = p.resolve()
    return p if p.is_file() and OUT in p.parents else None


def info(path):
    if path not in _info:
        with Image.open(path) as im:
            _info[path] = (im.width, im.height, bool(getattr(im, "is_animated", False)))
    return _info[path]


def encode(path, width, animated):
    """Return the served path of a WebP version, encoding it if needed."""
    data = path.read_bytes()
    key = hashlib.sha1(data).hexdigest()[:16]
    name = f"{path.stem}.{width}.webp" if not animated else f"{path.stem}.webp"
    dest = path.with_name(name)
    cached = CACHE / f"{key}-{'anim' if animated else width}-q{QUALITY}.webp"
    if not cached.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = cached.with_suffix(".tmp")
        if animated:
            if not GIF2WEBP:
                return None
            cmd = [GIF2WEBP, "-lossy", "-q", "70", "-m", "6", "-mt", "-quiet", str(path), "-o", str(tmp)]
        elif CWEBP:
            cmd = [CWEBP, "-quiet", "-q", str(QUALITY), "-m", "6", "-mt", "-sharp_yuv",
                   "-metadata", "none", "-resize", str(width), "0", str(path), "-o", str(tmp)]
        else:
            cmd = None
        if cmd:
            if subprocess.run(cmd, capture_output=True).returncode != 0:
                return None
        else:                                            # Pillow fallback
            with Image.open(path) as im:
                im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
                h = round(im.height * width / im.width)
                im.resize((width, h), Image.LANCZOS).save(tmp, "WEBP", quality=QUALITY, method=6)
        tmp.replace(cached)
    if cached.stat().st_size >= len(data):              # no gain: keep the original
        return None
    if not dest.exists() or dest.stat().st_size != cached.stat().st_size:
        shutil.copyfile(cached, dest)
    return dest


def rel(target, page):
    return os.path.relpath(target, page.parent).replace(os.sep, "/")


def images(html, page):
    if Image is None:
        return html

    def fix(m):
        tag = m.group(0)
        if "navbar-logo" in tag:
            return tag
        if "data-leap-img" in tag:          # built already: just keep sizes current
            if attr(tag, "sizes") is None:
                return tag
            return set_attr(tag, "sizes", pick_sizes(html, m.start(), tag))
        src = attr(tag, "src")
        if not src or src.lower().endswith(".svg"):
            return tag
        path = resolve(src, page)
        if not path:
            return tag
        try:
            w, h, animated = info(path)
        except Exception:
            return tag
        tag = set_attr(tag, "width", str(w))
        tag = set_attr(tag, "height", str(h))
        first_hero = "leap-hero" in html[max(0, m.start() - 200):m.start()] and "is-on" in html[max(0, m.start() - 200):m.start()]
        lead = "leap-article-image" in tag or first_hero
        # a thumbnail in three shapes stays lazy, or all three would download
        eager = lead and "leap-thumb-" not in tag
        if eager:
            # the lead image is painted with the page, never after it
            tag = set_attr(tag, "decoding", "sync")
            tag = set_attr(tag, "fetchpriority", "high")
        else:
            tag = set_attr(tag, "decoding", "async")
            tag = set_attr(tag, "loading", "lazy")
            if lead:
                tag = set_attr(tag, "fetchpriority", "high")

        sizes = pick_sizes(html, m.start(), tag)
        srcset = []
        if animated:
            out = encode(path, w, True)
            if out:
                srcset.append((out, w))
        elif path.stat().st_size > 40_000:
            for target in [x for x in WIDTHS if x < w] + [min(w, WIDTHS[-1])]:
                out = encode(path, target, False)
                if out:
                    srcset.append((out, target))
        if srcset:
            tag = set_attr(tag, "srcset", ", ".join(f"{rel(p, page)} {x}w" for p, x in srcset))
            # explicit sizes, never "auto": with CSS width:auto (the carousel)
            # "auto" collapses the picture to 300 px. The width attribute
            # already gives the layout its width (img { max-width: 100% }).
            tag = set_attr(tag, "sizes", sizes)
            tag = set_attr(tag, "data-large", rel(srcset[-1][0], page))
        tag = set_attr(tag, "data-full", src)
        tag = set_attr(tag, "data-leap-img", "1")
        return tag
    return IMG.sub(fix, html)


# ---------------------------------------------------------------------------
def main():
    pages = list(OUT.rglob("*.html"))
    changed = 0
    for page in pages:
        html = page.read_text(encoding="utf-8")
        new = unblock(mathjax(lazy_charts(html)))
        new = images(thumbnails(new, page), page)
        if new != html:
            page.write_text(new, encoding="utf-8")
            changed += 1
    print(f"optimize-site: rewrote {changed} of {len(pages)} page(s)")


if __name__ == "__main__":
    sys.exit(main())
