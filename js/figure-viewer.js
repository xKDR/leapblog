// Figure viewer: click any figure to open it full screen.
//
// Images (PNG, GIF, the before/after carousel): zoom and pan.
//   wheel or trackpad pinch   zoom around the pointer
//   drag                      pan once zoomed in
//   double-click / double-tap toggle 2.5x at that point
//   two-finger pinch          zoom on touch screens
//   + / - / 0                 zoom in, zoom out, fit
//
// Live charts (Plotly) and other interactive figures (anything with sliders,
// dropdowns, inputs): the chart itself is moved into the viewer, not copied,
// so hover tooltips, legends, sliders and any state the reader already set
// keep working at the larger size. Plotly charts also get scroll-to-zoom and
// drag-to-zoom while open. Closing puts the chart back exactly where it was.
//
//   ← / →   previous / next figure on the page     Esc   close
//
// An author can opt a block in or out by hand:
//   <div data-viewer>…</div>        make any block openable (moved live)
//   <figure data-viewer="off">…     never open this one
// Set up at load, and again for an article unfolded on the home page
// (js/unfold-article.js): inside the element given, nothing else.
(function (setUp) {
  document.addEventListener("DOMContentLoaded", function () { setUp(document.querySelector("main.content")); });
  document.addEventListener("leap:content", function (e) { setUp(e.detail.root); });
})(function (main) {
  if (!main) return;

  // ---- find the figures (same order and roots as js/figure-download.js) ----
  var items = [];
  function owned(el) {
    return items.some(function (it) { return it.root.contains(el); });
  }
  function clean(s) { return (s || "").replace(/\s+/g, " ").trim(); }
  function capText(root) {
    var c = root.querySelector(".leap-figure-notes, figcaption");
    return c ? clean(c.textContent) : "";
  }
  // a Plotly chart: .plotly-graph-div from the start, .js-plotly-plot once
  // drawn (js/lazy-load.js draws them only when needed)
  var PLOT = ".plotly-graph-div, .js-plotly-plot";
  function liveIn(root) {
    // the bit that moves into the viewer: a Plotly chart, or the whole body
    // of a figure that holds its own controls
    return root.querySelector(PLOT) ||
      (root.querySelector("input, select, textarea, [role=slider], .observablehq, canvas, svg:not(.leap-icon)")
        ? (root.querySelector(".leap-figure-body, .cell-output-display") || null) : null);
  }

  // 1. chart cards
  main.querySelectorAll(".leap-figure").forEach(function (card) {
    if (card.dataset.viewer === "off") return;
    var head = card.querySelector(".leap-figure-head");
    var title = clean((card.querySelector(".leap-figure-title, .leap-figure-head h4") || {}).textContent);
    var sub = clean((card.querySelector(".leap-figure-head p") || {}).textContent);
    var live = liveIn(card);
    var img = card.querySelector(".leap-figure-body img");
    if (live) items.push({ kind: "live", root: card, node: live, title: title, sub: sub, notes: capText(card) });
    else if (img) items.push({ kind: "image", root: card, img: img, title: title, sub: sub, notes: capText(card) });
    else items.push({ kind: "skip", root: card });
  });
  // 2. hand-marked blocks
  main.querySelectorAll("[data-viewer]:not([data-viewer=off])").forEach(function (el) {
    if (owned(el)) return;
    items.push({ kind: "live", root: el, node: el.querySelector(".leap-figure-body") || el,
      title: el.dataset.viewerTitle || "", sub: "", notes: capText(el) });
  });
  // 3. Quarto figures: images, the carousel, plots from code cells
  main.querySelectorAll(".quarto-float.quarto-figure, div.quarto-figure, .cell-output-display").forEach(function (fig) {
    if (owned(fig) || fig.closest(".leap-article-header, [data-viewer=off]")) return;
    var notes = capText(fig);
    var slides = fig.querySelectorAll(".hx-slide");
    if (slides.length) {                         // carousel: one item per slide
      slides.forEach(function (s) {
        var im = s.querySelector("img");
        if (im) items.push({ kind: "image", root: fig, slide: s, img: im, title: s.dataset.name || "", sub: "", notes: notes });
      });
      return;
    }
    var plot = fig.querySelector(PLOT);
    if (plot) { items.push({ kind: "live", root: fig, node: plot, title: "", sub: "", notes: notes }); return; }
    var img = fig.querySelector("img");
    if (img) { items.push({ kind: "image", root: fig, img: img, title: "", sub: "", notes: notes }); return; }
  });
  items = items.filter(function (it) { return it.kind !== "skip"; });
  if (!items.length) return;
  // page order, so ← / → walk the article top to bottom
  items.sort(function (a, b) {
    var x = a.slide || a.img || a.node, y = b.slide || b.img || b.node;
    return x.compareDocumentPosition(y) & Node.DOCUMENT_POSITION_FOLLOWING ? -1 : 1;
  });

  // ---- open from the page --------------------------------------------------
  // Clicks on controls inside a figure (legend, modebar, sliders, buttons,
  // links) keep doing their own job; so does a drag (Plotly box-zoom).
  var CONTROLS = "a, button, input, select, textarea, label, [role=slider], [role=button], " +
    ".modebar, .legend, .slider-container, .updatemenu-container, .rangeslider-container, .hx-bar";
  var down = null;
  main.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY }; }, true);

  items.forEach(function (it, n) {
    var target = it.slide ? it.slide : (it.kind === "live" ? it.node : it.img);
    if (it.kind === "image") target.classList.add("leap-viewable");
    else it.node.classList.add("leap-viewable-live");
    target.addEventListener("click", function (e) {
      var ctl = e.target.closest(CONTROLS);
      if (ctl && ctl !== target && target.contains(ctl)) return;
      if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6) return;
      if (it.slide && !it.slide.classList.contains("is-on")) return;
      e.preventDefault();
      open(n);
    });
    if (it.kind === "image" && !it.slide) {
      target.setAttribute("tabindex", "0");
      target.setAttribute("role", "button");
      target.setAttribute("aria-label", "Open figure full screen" + (it.title ? ": " + it.title : ""));
      target.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(n); }
      });
    }
  });

  // an expand button beside each download button (one per figure root)
  var done = [];
  items.forEach(function (it, n) {
    if (done.indexOf(it.root) >= 0) return;
    done.push(it.root);
    var dl = it.root.querySelector(".leap-fig-download");
    var host = dl ? dl.parentElement : (it.root.classList.add("leap-fig-anchor"), it.root);
    var b = document.createElement("button");
    b.type = "button";
    b.className = "leap-fig-expand";
    b.title = "Open full screen";
    b.setAttribute("aria-label", "Open this figure full screen");
    b.innerHTML = '<i class="bi bi-arrows-fullscreen" aria-hidden="true"></i>';
    if (dl) host.insertBefore(b, dl); else host.appendChild(b);
    b.addEventListener("click", function () {
      // carousel: open whichever slide is showing
      var k = n;
      if (it.slide) items.forEach(function (o, j) {
        if (o.root === it.root && o.slide.classList.contains("is-on")) k = j;
      });
      open(k);
    });
  });

  // ---- the viewer ------------------------------------------------------------
  var ui = document.createElement("div");
  ui.className = "leap-viewer";
  ui.setAttribute("role", "dialog");
  ui.setAttribute("aria-modal", "true");
  ui.setAttribute("aria-label", "Figure viewer");
  ui.hidden = true;
  ui.innerHTML =
    '<div class="leap-viewer-panel">' +
      '<header class="leap-viewer-bar">' +
        '<div class="leap-viewer-heading"><span class="leap-viewer-count"></span>' +
          '<span class="leap-viewer-title"></span><span class="leap-viewer-sub"></span></div>' +
        '<div class="leap-viewer-tools">' +
          '<button type="button" data-act="out" title="Zoom out (−)" aria-label="Zoom out"><i class="bi bi-zoom-out"></i></button>' +
          '<button type="button" data-act="fit" class="leap-viewer-zoom" title="Fit to screen (0)" aria-label="Fit to screen">100%</button>' +
          '<button type="button" data-act="in" title="Zoom in (+)" aria-label="Zoom in"><i class="bi bi-zoom-in"></i></button>' +
          '<span class="leap-viewer-sep" aria-hidden="true"></span>' +
          '<button type="button" data-act="download" title="Download as PNG" aria-label="Download as PNG"><i class="bi bi-download"></i></button>' +
          '<button type="button" data-act="close" title="Close (Esc)" aria-label="Close viewer"><i class="bi bi-x-lg"></i></button>' +
        '</div>' +
      '</header>' +
      '<div class="leap-viewer-stage">' +
        '<button type="button" class="leap-viewer-nav leap-viewer-prev" data-act="prev" aria-label="Previous figure"><i class="bi bi-chevron-left"></i></button>' +
        '<div class="leap-viewer-canvas"></div>' +
        '<button type="button" class="leap-viewer-nav leap-viewer-next" data-act="next" aria-label="Next figure"><i class="bi bi-chevron-right"></i></button>' +
        '<p class="leap-viewer-hint"></p>' +
      '</div>' +
      '<footer class="leap-viewer-notes"></footer>' +
    '</div>';
  document.body.appendChild(ui);
  var $ = function (s) { return ui.querySelector(s); };
  var canvas = $(".leap-viewer-canvas"), zoomLabel = $(".leap-viewer-zoom"), hint = $(".leap-viewer-hint");

  var cur = -1, lastFocus = null, moved = null, pic = null;
  var view = { s: 1, x: 0, y: 0 };        // image zoom and pan

  function open(n) {
    if (cur < 0) {
      lastFocus = document.activeElement;
      ui.hidden = false;
      document.documentElement.classList.add("leap-viewer-open");
      requestAnimationFrame(function () { ui.classList.add("is-on"); });
    }
    show(n);
    $('[data-act="close"]').focus();
  }

  function close() {
    if (cur < 0) return;
    putBack();
    cur = -1;
    ui.classList.remove("is-on");
    ui.hidden = true;
    document.documentElement.classList.remove("leap-viewer-open");
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }

  function show(n) {
    putBack();
    cur = (n + items.length) % items.length;
    var it = items[cur];
    canvas.innerHTML = "";
    canvas.className = "leap-viewer-canvas is-" + it.kind;
    $(".leap-viewer-count").textContent = items.length > 1 ? (cur + 1) + " / " + items.length : "";
    $(".leap-viewer-title").textContent = it.title;
    $(".leap-viewer-sub").textContent = it.sub;
    $(".leap-viewer-notes").textContent = it.notes;
    $(".leap-viewer-notes").hidden = !it.notes;
    ui.querySelectorAll(".leap-viewer-nav").forEach(function (b) { b.hidden = items.length < 2; });
    if (it.kind === "image") showImage(it); else showLive(it);
  }

  // ---- images: zoom and pan ------------------------------------------------
  function showImage(it) {
    pic = document.createElement("img");
    // the loading mark (theme/leap.scss) shows until this picture has arrived
    var mine = pic, done = function () { if (pic === mine) canvas.classList.remove("is-loading"); };
    canvas.classList.add("is-loading");
    pic.onload = pic.onerror = done;
    // the largest WebP the build made (js: scripts/optimize-site.py), else the file
    pic.src = it.img.dataset.large || it.img.currentSrc || it.img.src;
    pic.alt = it.img.alt || it.title || "";
    pic.draggable = false;
    canvas.appendChild(pic);
    view = { s: 1, x: 0, y: 0 };
    apply();
    hint.textContent = matchMedia("(pointer: coarse)").matches
      ? "Pinch or double-tap to zoom" : "Scroll or double-click to zoom · drag to pan";
    flashHint();
  }
  function bounds() {
    // keep the picture from being dragged off screen
    var r = canvas.getBoundingClientRect();
    var w = pic.offsetWidth * view.s, h = pic.offsetHeight * view.s;
    var mx = Math.max(0, (w - r.width) / 2), my = Math.max(0, (h - r.height) / 2);
    view.x = Math.min(mx, Math.max(-mx, view.x));
    view.y = Math.min(my, Math.max(-my, view.y));
  }
  function apply() {
    if (!pic) return;
    if (view.s <= 1.001) { view.s = 1; view.x = 0; view.y = 0; } else bounds();
    pic.style.transform = "translate(" + view.x + "px," + view.y + "px) scale(" + view.s + ")";
    canvas.classList.toggle("is-zoomed", view.s > 1);
    zoomLabel.textContent = Math.round(view.s * 100) + "%";
  }
  // zoom by factor f keeping the screen point (cx, cy) still
  function zoomAt(f, cx, cy) {
    var r = canvas.getBoundingClientRect();
    var ox = (cx == null ? r.left + r.width / 2 : cx) - (r.left + r.width / 2);
    var oy = (cy == null ? r.top + r.height / 2 : cy) - (r.top + r.height / 2);
    var s = Math.min(8, Math.max(1, view.s * f));
    f = s / view.s;
    view.x = ox - (ox - view.x) * f;
    view.y = oy - (oy - view.y) * f;
    view.s = s;
    apply();
  }

  canvas.addEventListener("wheel", function (e) {
    if (!pic || cur < 0 || items[cur].kind !== "image") return;
    e.preventDefault();
    // trackpad pinch arrives as ctrl+wheel with small deltas
    var d = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
    zoomAt(Math.exp(-d * (e.ctrlKey ? 0.01 : 0.002)), e.clientX, e.clientY);
  }, { passive: false });

  var pointers = {}, pan = null, pinch = null, lastTap = 0;
  canvas.addEventListener("pointerdown", function (e) {
    if (!pic || items[cur].kind !== "image") return;
    canvas.setPointerCapture(e.pointerId);
    pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pointers);
    if (ids.length === 2) {
      var a = pointers[ids[0]], b = pointers[ids[1]];
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s: view.s };
      pan = null;
    } else {
      pan = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y };
      // double-tap (touch), handled here so it works where dblclick doesn't
      var now = Date.now();
      if (e.pointerType === "touch" && now - lastTap < 300) { toggleZoom(e.clientX, e.clientY); pan = null; }
      lastTap = now;
    }
  });
  canvas.addEventListener("pointermove", function (e) {
    if (!pointers[e.pointerId]) return;
    pointers[e.pointerId] = { x: e.clientX, y: e.clientY };
    var ids = Object.keys(pointers);
    if (pinch && ids.length === 2) {
      var a = pointers[ids[0]], b = pointers[ids[1]];
      var target = pinch.s * Math.hypot(a.x - b.x, a.y - b.y) / pinch.d;
      zoomAt(target / view.s, (a.x + b.x) / 2, (a.y + b.y) / 2);
    } else if (pan && view.s > 1) {
      view.x = pan.vx + e.clientX - pan.x;
      view.y = pan.vy + e.clientY - pan.y;
      canvas.classList.add("is-panning");
      apply();
    }
  });
  function lift(e) {
    delete pointers[e.pointerId];
    if (Object.keys(pointers).length < 2) pinch = null;
    if (!Object.keys(pointers).length) { pan = null; canvas.classList.remove("is-panning"); }
  }
  canvas.addEventListener("pointerup", lift);
  canvas.addEventListener("pointercancel", lift);
  canvas.addEventListener("dblclick", function (e) {
    if (pic && items[cur].kind === "image") toggleZoom(e.clientX, e.clientY);
  });
  function toggleZoom(x, y) { view.s > 1 ? fit() : zoomAt(2.5, x, y); }
  function fit() { view = { s: 1, x: 0, y: 0 }; apply(); }

  // ---- live figures: move the real node in, and back out on close ----------
  function showLive(it) {
    pic = null;
    var node = it.node, gd = node.matches(PLOT) ? node : node.querySelector(PLOT);
    var holder = document.createElement("div");
    holder.className = "leap-viewer-placeholder";
    holder.style.height = node.offsetHeight + "px";
    node.parentNode.insertBefore(holder, node);
    moved = { node: node, holder: holder, gd: gd, style: node.getAttribute("style") };
    canvas.appendChild(node);
    if (gd) {
      zoomLabel.textContent = "Reset";
      hint.textContent = "Hover for values · drag to zoom a region · scroll to zoom · double-click to reset";
      var mine = moved;
      (window.leapCharts ? window.leapCharts.ensure(gd) : Promise.resolve()).then(function () {
        if (moved !== mine || !window.Plotly || !gd._fullLayout) return;   // closed or moved on meanwhile
        enlarge(gd);
      });
    } else {
      zoomLabel.textContent = "100%";
      hint.textContent = "This figure is interactive — use its controls here";
      window.dispatchEvent(new Event("resize"));
    }
    flashHint();
  }
  function enlarge(gd) {
    moved.layout = { width: gd.layout.width, height: gd.layout.height, dragmode: gd.layout.dragmode };
    moved.ranges = axisRanges(gd);
    moved.config = { scrollZoom: gd._context.scrollZoom, displayModeBar: gd._context.displayModeBar };
    gd.style.width = "100%";
    gd.style.height = "100%";
    // a fresh config needs Plotly.react; it keeps data, layout and state
    Plotly.react(gd, gd.data, Object.assign(gd.layout, { width: null, height: null, autosize: true,
      dragmode: gd.layout.dragmode === false ? false : "zoom" }),
      Object.assign({}, gd._context, { scrollZoom: true, displayModeBar: true, responsive: true }))
      .then(function () { Plotly.Plots.resize(gd); });
  }
  function axisRanges(gd) {
    var out = {};
    Object.keys(gd.layout).forEach(function (k) {
      if (/^[xy]axis\d*$/.test(k) && gd.layout[k]) {
        out[k + ".range"] = gd.layout[k].range ? gd.layout[k].range.slice() : null;
        out[k + ".autorange"] = gd.layout[k].autorange;
      }
    });
    return out;
  }
  function plotZoom(f) {
    var gd = moved && moved.gd;
    if (!gd || !window.Plotly) return;
    var upd = {};
    Object.keys(gd.layout).forEach(function (k) {
      var ax = gd.layout[k];
      if (!/^[xy]axis\d*$/.test(k) || !ax || !ax.range) return;
      var r = ax.range;
      if (ax.type === "date") {
        var a = new Date(r[0]).getTime(), b = new Date(r[1]).getTime(), m = (a + b) / 2, h = (b - a) / 2 / f;
        upd[k + ".range"] = [new Date(m - h).toISOString(), new Date(m + h).toISOString()];
      } else {
        var c = (r[0] + r[1]) / 2, half = (r[1] - r[0]) / 2 / f;
        upd[k + ".range"] = [c - half, c + half];
      }
    });
    Plotly.relayout(gd, upd);
  }
  function plotReset() {
    if (moved && moved.gd && window.Plotly) Plotly.relayout(moved.gd, moved.ranges);
  }
  function putBack() {
    if (!moved) return;
    var m = moved;
    moved = null;
    m.holder.parentNode.insertBefore(m.node, m.holder);
    m.holder.remove();
    if (m.style == null) m.node.removeAttribute("style"); else m.node.setAttribute("style", m.style);
    if (m.gd && window.Plotly && m.layout) {
      m.gd.style.width = "";
      m.gd.style.height = "";
      var restore = Object.assign({}, m.ranges, m.layout);
      Object.keys(restore).forEach(function (k) { if (restore[k] === undefined) restore[k] = null; });
      Plotly.relayout(m.gd, restore).then(function () {
        return Plotly.react(m.gd, m.gd.data, m.gd.layout, Object.assign({}, m.gd._context, m.config));
      }).then(function () { Plotly.Plots.resize(m.gd); });
    } else {
      if (m.gd) { m.gd.style.width = ""; m.gd.style.height = ""; }
      window.dispatchEvent(new Event("resize"));
    }
  }

  // ---- toolbar, keys ---------------------------------------------------------
  function act(a) {
    var live = cur >= 0 && items[cur].kind === "live";
    if (a === "close") close();
    else if (a === "prev") show(cur - 1);
    else if (a === "next") show(cur + 1);
    else if (a === "in") live ? plotZoom(1.6) : zoomAt(1.5);
    else if (a === "out") live ? plotZoom(1 / 1.6) : zoomAt(1 / 1.5);
    else if (a === "fit") live ? plotReset() : fit();
    else if (a === "download") download(items[cur]);
  }
  ui.addEventListener("click", function (e) {
    var b = e.target.closest("[data-act]");
    if (b) { act(b.dataset.act); return; }
    // a click on the empty backdrop or stage margin closes
    if (e.target === ui || e.target.classList.contains("leap-viewer-stage") ||
        (e.target === canvas && items[cur].kind === "image" && view.s === 1)) close();
  });
  document.addEventListener("keydown", function (e) {
    if (cur < 0) return;
    var inField = e.target.closest && e.target.closest("input, select, textarea, [contenteditable]");
    if (e.key === "Escape") { e.preventDefault(); close(); }
    else if (inField) return;
    else if (e.key === "ArrowLeft") { e.preventDefault(); act("prev"); }
    else if (e.key === "ArrowRight") { e.preventDefault(); act("next"); }
    else if (e.key === "+" || e.key === "=") { e.preventDefault(); act("in"); }
    else if (e.key === "-" || e.key === "_") { e.preventDefault(); act("out"); }
    else if (e.key === "0") { e.preventDefault(); act("fit"); }
    else if (e.key === "Tab") {
      // keep focus inside the dialog
      var f = Array.prototype.filter.call(ui.querySelectorAll("button, [tabindex], a, input, select"),
        function (el) { return !el.hidden && el.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });
  window.addEventListener("resize", function () { if (pic) apply(); });

  var hintTimer;
  function flashHint() {
    hint.classList.add("is-on");
    clearTimeout(hintTimer);
    hintTimer = setTimeout(function () { hint.classList.remove("is-on"); }, 2600);
  }

  // Download reuses the page's own branded PNG (js/figure-download.js). It
  // reads the chart where it sits, so put a live chart back first; for a
  // carousel slide, bring that slide forward on the page.
  function download(it) {
    var btn = it.root.querySelector(".leap-fig-download");
    if (!btn) {
      var a = document.createElement("a");
      a.href = it.img ? (it.img.currentSrc || it.img.src) : "#";
      a.download = "";
      a.click();
      return;
    }
    if (it.slide && !it.slide.classList.contains("is-on")) {
      var slides = Array.prototype.slice.call(it.root.querySelectorAll(".hx-slide"));
      var dots = it.root.querySelectorAll(".hx-dot");
      var k = slides.indexOf(it.slide);
      if (dots[k]) dots[k].click();
    }
    if (it.kind === "live") {
      var n = cur;
      close();
      setTimeout(function () { btn.click(); open(n); }, 350);
    } else btn.click();
  }
});
