#!/usr/bin/env python3
"""Build the mockups as self-contained pages.

    ../../.venv/bin/python build.py            # pages only
    ../../.venv/bin/python build.py --shots    # also re-take the overview's previews

src/*.html are the sources. Each is written next to this script as ONE file
with its stylesheet, scripts, the Loretta fonts and every image it shows
carried inside it, so it works when opened on its own (the desktop app's Files
pane, a double-click, an email attachment), not only from the preview server.
Spectral and Public Sans still come from Google Fonts, as on the live site.
"""
import base64, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image
import io

HERE = Path(__file__).resolve().parent
SRC, IMG, ROOT = HERE / "src", HERE / "img", HERE.parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DIRECTIONS = ["01-tune-up", "02-contents-page", "03-broadsheet",
              "04-three-verticals", "05-working-paper", "06-the-issue"]
IDS = ["renewable", "hansalpur", "frontier", "liquidity", "parks", "land",
       "arbitrators", "district", "itproc", "drugs"]


def uri(data: bytes, mime: str) -> str:
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def jpeg(path: Path, width: int, quality: int = 76) -> str:
    """An image from img/, scaled down for embedding."""
    im = Image.open(path).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True)
    return uri(buf.getvalue(), "image/jpeg")


def svg(name: str) -> str:
    return uri((ROOT / "assets/logo" / name).read_bytes(), "image/svg+xml")


_cache = {}
def asset(key: str) -> str:
    if key not in _cache:
        if key.startswith("logo/"):
            _cache[key] = svg(key[5:])
        else:
            name = key[4:]
            width = (640 if name.endswith("-sq.jpg") else 1100 if name.startswith("fig-")
                     else 640 if name.startswith("chart-") else 1400 if name.startswith("_") else 960)
            _cache[key] = jpeg(IMG / name, width)
    return _cache[key]


def assets_for(src: str) -> dict:
    """Only what this page shows, judged by which helpers its script calls."""
    keys = ["img/fig-timeline.jpg", "img/fig-decay.jpg"] if "L.body(" in src else []
    if "L.img(" in src:
        keys += [f"img/{i}.jpg" for i in IDS]
    if "L.sq(" in src:
        keys += ["img/hansalpur-sq.jpg"]            # the square is used for the lead only
    if "L.chart(" in src:
        keys += [f"img/chart-{i}.jpg" for i in ("frontier", "liquidity", "district", "drugs")]
    for k, f in (("L.logoWhite", "leap-logo-white.svg"), ("L.logo", "leap-logo.svg"),
                 ("L.markInk", "leap-mark-ink.svg"), ("L.mark", "leap-logomark.svg")):
        if k in src:
            keys.append(f"logo/{f}")
    return {k: asset(k) for k in dict.fromkeys(keys)}


def css() -> str:
    text = (SRC / "shared/base.css").read_text()
    def font(m):
        f = ROOT / "assets/fonts/loretta" / m.group(1)
        return f'url("{uri(f.read_bytes(), "font/woff2")}")'
    return re.sub(r'url\("[^"]*?/(Loretta-[A-Za-z]+\.woff2)"\)', font, text)


def js_object(d: dict) -> str:
    return "{" + ",".join(f'"{k}":"{v}"' for k, v in d.items()) + "}"


def build(name: str, extra_assets: dict | None = None) -> Path:
    src = (SRC / f"{name}.html").read_text()
    out = src.replace('<html lang="en">', f'<html lang="en" data-file="{name}.html">', 1)
    out = out.replace('<link rel="stylesheet" href="shared/base.css">', f"<style>\n{css()}</style>")
    table = assets_for(src) | (extra_assets or {})
    out = out.replace('<script src="shared/data.js"></script>',
                      f"<script>window.LEAP_ASSETS={js_object(table)};</script>\n"
                      f"<script>\n{(SRC / 'shared/data.js').read_text()}</script>")
    out = out.replace('<script src="shared/mock.js"></script>',
                      f"<script>\n{(SRC / 'shared/mock.js').read_text()}</script>")
    # images written straight into the markup (the overview page)
    out = re.sub(r'src="((?:img|logo)/[^"]+)"', lambda m: f'src="{asset(m.group(1))}"', out)
    assert 'src="shared/' not in out and 'href="shared/' not in out, f"{name}: still loads a file from shared/"
    dest = HERE / f"{name}.html"
    dest.write_text(out)
    return dest


def shots():
    """Preview pictures for the overview: each direction's two pages at 1440x900."""
    for name in DIRECTIONS:
        for view in ("home", "article"):
            with tempfile.TemporaryDirectory() as tmp:
                png = Path(tmp) / "s.png"
                subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                                "--window-size=1440,900", "--virtual-time-budget=6000",
                                f"--screenshot={png}",
                                f"{(HERE / (name + '.html')).as_uri()}?bare#{view}"],
                               check=True, capture_output=True, timeout=120)
                im = Image.open(png).convert("RGB").resize((1080, 675), Image.LANCZOS)
                im.save(IMG / f"_shot-{name[:2]}-{view}.jpg", "JPEG", quality=80, optimize=True)
        print("  shots", name)


if __name__ == "__main__":
    for n in DIRECTIONS:
        p = build(n)
        print(f"{p.name:26} {p.stat().st_size / 1e6:.2f} MB")
    if "--shots" in sys.argv:
        shots()
    p = build("index", {f"img/_shot-{n[:2]}-{v}.jpg": asset(f"img/_shot-{n[:2]}-{v}.jpg")
                        for n in DIRECTIONS for v in ("home", "article")})
    print(f"{p.name:26} {p.stat().st_size / 1e6:.2f} MB")
