#!/usr/bin/env python3
"""Post-render: point every page at the self-hosted plotly.js.

Quarto emits <script src="https://cdn.plot.ly/plotly-X.Y.Z.min.js"> for pages
with plotly figures. A blocked or slow CDN then leaves silent empty boxes
where charts should be, so the site vendors the exact plotly.js bundle that
plotly.py shipped with (js/vendor/plotly.min.js) and this hook rewrites the
CDN reference on every rendered page. The site stays fully self-contained.
"""
import os
import pathlib
import re

out = pathlib.Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))
# Three things to neutralise:
#   1. <script src="https://cdn.plot.ly/plotly-X.Y.Z.min.js" integrity=...>
#      — the whole tag is replaced, because the SRI integrity hash matches
#      the CDN file, not ours; a browser silently refuses a mismatch (this
#      is also how a tampering proxy turns CDN charts into blank boxes).
#   2. require.js config paths, which reference the URL without ".js".
#   3. Any stray plain URL occurrences.
plotly_tag = re.compile(
    r'<script[^>]*src="https://cdn\.plot\.ly/plotly-[\w.\-]+?\.min\.js"[^>]*>')
jquery_tag = re.compile(
    r'<script[^>]*src="https://cdn\.jsdelivr\.net/npm/jquery@[\w.\-]+?/dist/jquery\.min\.js"[^>]*>')
require_tag = re.compile(
    r'<script[^>]*src="https://cdn\.jsdelivr\.net/npm/requirejs@[\w.\-]+?/require\.min\.js"[^>]*>')
plotly_js = re.compile(r"https://cdn\.plot\.ly/plotly-[\w.\-]+?\.min\.js")
plotly_bare = re.compile(r"https://cdn\.plot\.ly/plotly-[\w.\-]+?\.min")
# MathJax (both the jsdelivr chtml build Quarto references and the cdnjs svg
# build plotly injects) and the es6 polyfill, all pointed at local copies
mathjax = re.compile(r"https://cdn(?:js\.cloudflare\.com/ajax/libs/mathjax/[\w.\-]+|\.jsdelivr\.net/npm/mathjax@3)/es5/tex-(?:chtml|svg)[\w\-]*(?:\.min)?\.js")
polyfill = re.compile(r"https://cdnjs\.cloudflare\.com/polyfill/v3/polyfill\.min\.js[^\"' ]*")
rewritten = 0
for page in out.rglob("*.html"):
    html = page.read_text(encoding="utf-8")
    if "cdn.plot.ly" in html or "cdn.jsdelivr.net" in html or "cdnjs.cloudflare.com" in html:
        html = plotly_tag.sub(
            '<script charset="utf-8" src="/js/vendor/plotly.min.js">', html)
        html = jquery_tag.sub('<script src="/js/vendor/jquery.min.js">', html)
        html = require_tag.sub('<script src="/js/vendor/require.min.js">', html)
        html = plotly_js.sub("/js/vendor/plotly.min.js", html)
        html = plotly_bare.sub("/js/vendor/plotly.min", html)
        html = mathjax.sub("/js/vendor/mathjax-tex-svg-full.js", html)
        html = polyfill.sub("/js/vendor/polyfill-noop.js", html)
        page.write_text(html, encoding="utf-8")
        rewritten += 1
print(f"localize-plotly: rewrote {rewritten} page(s)")
