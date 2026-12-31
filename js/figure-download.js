// Figure tools: the chart card's footer strip, the download menu, and the
// Leap-branded downloads.
//
// Chart cards (.leap-figure) — Figma "Leap Website", Desktop, 2095:150:
//   a footer strip under the notes (2187:616) with the yellow Leap mark and
//   the journal's name on the left and two 32px icon buttons on the right: download and share. Download
//   opens a menu (Figma "Options", 2190:1048):
//       Download Image        a PNG laid out as Figma "Downloaded" (2187:652)
//       Download Chart Data   a CSV of exactly what the chart plots
//   Share hands the figure's link to the phone's share sheet, or copies it.
//
// Other figures (images, the before/after carousel, plain chart output)
// keep a small download button in their top-right corner: PNG only.
//
// The PNG: title band (title + subtitle), the figure, then a band with the
// notes and, under a rule, the credit: the yellow Leap logo beside how to
// cite the article the figure came from (authors, year, the article's name,
// the journal and the address). A picture an author sent in gets the same
// band, so it carries the journal and the article wherever it is pasted.
// Everything is drawn from files on this site, so nothing leaves the browser.
// Set up at load, and again for an article unfolded on the home page
// (js/unfold-article.js): inside the element given, nothing else.
(function (setUp) {
  document.addEventListener("DOMContentLoaded", function () { setUp(document.querySelector("main.content")); });
  document.addEventListener("leap:content", function (e) { setUp(e.detail.root); });
})(function (main) {
  if (!main || !document.createElement("canvas").getContext) return;

  // ---- tokens (theme/leap.scss, dataviz guide) ----------------------------
  var INK = "#161615", CANVAS = "#FFFEFA", GREY = "#8E8E88", PANEL = "#F2F1EC";
  var SOFT = "#4A4A46";                      // the credit line: ink, a step quieter
  var DISPLAY = '"Loretta", "Spectral", Georgia, serif';
  var SERIF = '"Spectral", Georgia, serif';
  var SANS = '"Public Sans", "Helvetica Neue", Arial, sans-serif';
  var MARK = "/assets/logo/leap-logo.svg";   // yellow Leap logo, 294 x 61
  // on the page the strip is quieter: the mark alone, and the name in type
  var CREDIT = '<span class="leap-figure-credit">' +
    '<img class="leap-figure-mark" src="/assets/logo/leap-logomark.svg" alt="">' +
    '<span>The Leap Journal</span></span>';
  var ICONS = "/assets/icons/";              // exported from the Figma file

  // ---- find the figures ---------------------------------------------------
  // Plotly charts are .plotly-graph-div before js/lazy-load.js draws them
  var PLOT = ".plotly-graph-div, .js-plotly-plot";
  var seen = [];
  function claimed(el) {
    return seen.some(function (f) { return f.root.contains(el); });
  }
  // 1. chart cards: title band + chart + notes
  main.querySelectorAll(".leap-figure").forEach(function (card) {
    seen.push({ root: card, anchor: card, kind: "card" });
  });
  // 2. Quarto figures (images, the carousel)
  main.querySelectorAll(".quarto-float.quarto-figure, div.quarto-figure").forEach(function (fig) {
    if (claimed(fig) || fig.closest(".leap-article-header")) return;
    if (!fig.querySelector("img, " + PLOT)) return;
    var anchor = fig.querySelector(".hx-stage") ||
                 (fig.querySelector("img, " + PLOT) || fig).parentElement;
    seen.push({ root: fig, anchor: anchor, kind: "figure" });
  });
  // 3. any other chart output from code cells
  main.querySelectorAll(".cell-output-display").forEach(function (out) {
    if (claimed(out) || !out.querySelector("img, " + PLOT)) return;
    seen.push({ root: out, anchor: out, kind: "output" });
  });

  var closers = [];              // one per card: closes its download menu
  // ---- small pictures are not blown up -------------------------------------
  // In a figure's frame a picture is never drawn much wider than its own
  // pixels: up to a quarter more, so that it does not look lost, then centred
  // (theme/leap.scss). The width attribute is the file's real width; with a
  // srcset, naturalWidth is not. Drawings (SVG) have no pixels to run out of.
  function holdSize(img) {
    if (/\.svg(\?|#|$)/i.test(img.getAttribute("src") || "")) return;
    function cap() {
      var w = +img.getAttribute("width") || img.naturalWidth;
      if (w) img.style.maxWidth = "min(100%, " + Math.round(w * 1.25) + "px)";
    }
    if (+img.getAttribute("width") || img.complete) cap();
    else img.addEventListener("load", cap);
  }
  seen.forEach(function (f) {
    if (f.kind === "card" || f.root.querySelector(".hx-stage")) return;
    f.root.querySelectorAll("img").forEach(holdSize);
  });

  seen.forEach(function (f, n) {
    if (f.kind === "card") { strip(f, n); return; }
    if (isPicture(f)) { plate(f, n); return; }
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "leap-fig-download";
    btn.title = "Download as PNG";
    btn.setAttribute("aria-label", "Download this figure as a PNG");
    btn.innerHTML = '<i class="bi bi-download" aria-hidden="true"></i>';
    f.anchor.classList.add("leap-fig-anchor");
    f.anchor.appendChild(btn);
    btn.addEventListener("click", function () { downloadImage(f, n, btn); });
  });

  // The viewer (js/figure-viewer.js) adds its enlarge button after this
  // script has run. In a framed figure it joins the other two in the strip,
  // so that it never covers what is in the picture.
  setTimeout(function () {
    seen.forEach(function (f) {
      var expand = f.root.querySelector(".leap-fig-expand");
      var actions = f.root.querySelector(".leap-figure-actions");
      if (expand && actions) actions.insertBefore(expand, actions.firstChild);
    });
  }, 0);

  // ---- the before/after carousel on a phone -------------------------------
  // It is written in its article (.hx-carousel), with arrows and buttons laid
  // over the picture. On a phone nothing sits over it: the arrows go down
  // beside the dots, and enlarge and download go into a strip under the
  // picture, like any other figure's. Wider screens keep the article's own.
  var narrow = window.matchMedia("(max-width: 767.98px)");
  main.querySelectorAll(".hx-carousel").forEach(function (car) {
    var stage = car.querySelector(".hx-stage"), dots = car.querySelector(".hx-dots");
    var prev = car.querySelector(".hx-prev"), next = car.querySelector(".hx-next");
    if (!stage || !dots || !prev || !next) return;
    var foot = document.createElement("div");
    foot.className = "leap-figure-foot hx-foot";
    foot.innerHTML = CREDIT + '<div class="leap-figure-actions"></div>';
    function place() {
      var buttons = car.querySelectorAll(".leap-fig-expand, .leap-fig-download");
      if (narrow.matches) {
        stage.insertAdjacentElement("afterend", foot);
        buttons.forEach(function (b) { foot.lastChild.appendChild(b); });
        dots.insertAdjacentElement("beforebegin", prev);
        dots.insertAdjacentElement("afterend", next);
      } else {
        buttons.forEach(function (b) { stage.appendChild(b); });
        stage.insertBefore(prev, stage.firstChild);
        stage.appendChild(next);
        foot.remove();
      }
    }
    // after the viewer (js/figure-viewer.js) has added its button
    setTimeout(place, 0);
    narrow.addEventListener("change", place);
  });

  // ---- pictures an author sent in: the Leap frame --------------------------
  // A chart or photograph that arrives as an image file is not redrawn. It is
  // set, untouched, on the same panel as the journal's own charts, with the
  // same strip under it: the journal's mark and name on the left, download and
  // share on the right. The caption stays below, as "Figure N: ...".
  function isPicture(f) {
    if (f.kind !== "figure" || f.anchor.classList.contains("hx-stage")) return false;
    return f.anchor.querySelectorAll("img").length === 1 && !f.anchor.querySelector(PLOT);
  }
  function plate(f, n) {
    var box = f.anchor;
    box.classList.add("leap-plate", "leap-fig-anchor");
    var foot = document.createElement("div");
    foot.className = "leap-figure-foot";
    foot.innerHTML =
      CREDIT +
      '<div class="leap-figure-actions">' +
        '<button type="button" class="leap-fig-btn leap-fig-dl" title="Download as PNG" ' +
          'aria-label="Download this figure as a PNG">' + icon("download-simple", 32, 32) + '</button>' +
        '<button type="button" class="leap-fig-btn leap-fig-share" title="Share" ' +
          'aria-label="Share this figure">' + icon("share-network", 30, 32) + '</button>' +
      '</div>';
    box.appendChild(foot);
    var dl = foot.querySelector(".leap-fig-dl");
    dl.addEventListener("click", function () { downloadImage(f, n, dl); });
    foot.querySelector(".leap-fig-share").addEventListener("click", function () { share(f, this); });
  }

  // ---- chart cards: footer strip, menu, share -----------------------------
  function icon(name, w, h) {
    return '<img src="' + ICONS + name + '.svg" width="' + w + '" height="' + h + '" alt="">';
  }
  function strip(f, n) {
    var card = f.root;
    var foot = document.createElement("div");
    foot.className = "leap-figure-foot";
    foot.innerHTML =
      CREDIT +
      '<div class="leap-figure-actions">' +
        '<div class="leap-fig-menu-wrap">' +
          '<button type="button" class="leap-fig-btn leap-fig-dl" title="Download" ' +
            'aria-label="Download this figure" aria-haspopup="menu" aria-expanded="false">' +
            icon("download-simple", 32, 32) + '</button>' +
          '<div class="leap-fig-menu" role="menu" hidden>' +
            '<button type="button" role="menuitem" data-act="image">' +
              icon("image-square", 24, 24) + '<span>Download Image</span></button>' +
            '<button type="button" role="menuitem" data-act="data">' +
              icon("brackets-square", 24, 24) + '<span>Download Chart Data</span></button>' +
          '</div>' +
        '</div>' +
        '<button type="button" class="leap-fig-btn leap-fig-share" title="Share" ' +
          'aria-label="Share this figure">' + icon("share-network", 30, 32) + '</button>' +
      '</div>';
    card.appendChild(foot);
    card.classList.add("has-foot");

    var dl = foot.querySelector(".leap-fig-dl"), menu = foot.querySelector(".leap-fig-menu");
    var dataItem = menu.querySelector('[data-act="data"]');
    // chart data only where there is a chart to read it from
    if (!card.querySelector(PLOT)) dataItem.remove();

    function close() {
      if (menu.hidden) return;
      menu.hidden = true; dl.setAttribute("aria-expanded", "false");
    }
    dl.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = menu.hidden;
      closeAll();
      if (open) { menu.hidden = false; dl.setAttribute("aria-expanded", "true"); }
    });
    menu.addEventListener("click", function (e) {
      var item = e.target.closest("[data-act]");
      if (!item) return;
      e.stopPropagation();
      close(); dl.focus();
      if (item.dataset.act === "image") downloadImage(f, n, dl);
      else downloadData(f, n, dl);
    });
    menu.addEventListener("keydown", function (e) {
      var items = Array.prototype.slice.call(menu.querySelectorAll("[data-act]"));
      var i = items.indexOf(document.activeElement);
      if (e.key === "ArrowDown") { e.preventDefault(); items[(i + 1) % items.length].focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    });
    dl.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (menu.hidden) dl.click();
        var items = menu.querySelectorAll("[data-act]");
        items[e.key === "ArrowDown" ? 0 : items.length - 1].focus();
      }
    });
    closers.push(close);
    foot.querySelector(".leap-fig-share").addEventListener("click", function () { share(f, this); });
  }
  function closeAll() { closers.forEach(function (c) { c(); }); }
  document.addEventListener("click", closeAll);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeAll(); });

  // a short message above a button, in the menu's own style ("Link copied")
  function say(btn, text) {
    var wrap = btn.closest(".leap-fig-menu-wrap") || btn.parentElement;
    var old = wrap.querySelector(".leap-fig-said");
    if (old) old.remove();
    var el = document.createElement("div");
    el.className = "leap-fig-said";
    el.setAttribute("role", "status");
    el.textContent = text;
    wrap.appendChild(el);
    setTimeout(function () { el.remove(); }, 2200);
  }

  function share(f, btn) {
    var id = f.root.id || (f.root.querySelector("[id^=fig-]") || {}).id || "";
    var url = pageHref() + (id ? "#" + id : "");
    var title = collect(f).title || articleTitle();
    if (navigator.share) {
      navigator.share({ title: title, url: url }).catch(function () {});
      return;
    }
    var copied = navigator.clipboard && navigator.clipboard.writeText
      ? navigator.clipboard.writeText(url)
      : Promise.reject(new Error("no clipboard"));
    copied.then(function () { say(btn, "Link copied"); })
      .catch(function () { window.prompt("Copy this link", url); });
  }

  // ---- helpers ------------------------------------------------------------
  function clean(s) { return (s || "").replace(/\s+/g, " ").trim(); }
  function slug(s) {
    return clean(s).toLowerCase().replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "").slice(0, 60).replace(/-+$/, "");
  }
  function loadImage(src) {
    return new Promise(function (resolve, reject) {
      var im = new Image();
      im.onload = function () { resolve(im); };
      im.onerror = reject;
      im.src = src;
    });
  }
  function visible(el) { return !!(el && el.offsetParent !== null); }
  // (an article unfolded on the home page says its own title, address and
  // citation: the page it is on is not its page)
  function articleTitle() {
    if (main.dataset.leapTitle) return main.dataset.leapTitle;
    var h = document.querySelector(".leap-article-header h1, h1.title");
    return clean(h ? h.textContent : document.title.split(" – ")[0]);
  }
  // The published address, not wherever the page is being viewed from: the
  // citation block (js/article-cite.js) carries it, built from site-url
  function pageUrl() {
    if (main.dataset.leapUrl) return main.dataset.leapUrl.replace(/^https?:\/\//, "").replace(/\/$/, "");
    var c = document.querySelector('link[rel="canonical"]');
    var cite = document.querySelector(".leap-cite-text a[href^='http'], .quarto-appendix-citeas a[href^='http']");
    var url = (c && c.href) || (cite && cite.href) || location.href.split("#")[0];
    return url.replace(/^https?:\/\//, "").replace(/\/$/, "");
  }
  // the same address, in full, for sharing
  function pageHref() {
    if (main.dataset.leapUrl) return main.dataset.leapUrl;
    var c = document.querySelector('link[rel="canonical"]');
    var cite = document.querySelector(".leap-cite-text a[href^='http'], .quarto-appendix-citeas a[href^='http']");
    return ((c && c.href) || (cite && cite.href) || location.href).split("#")[0];
  }
  // How to cite the article, word for word as the box at its end gives it
  // (js/article-cite.js). Pages without one get the title and the address.
  function citation() {
    if (main.dataset.leapCite) return main.dataset.leapCite;
    var c = document.querySelector(".leap-cite-text, .quarto-appendix-citeas");
    var t = clean(c ? c.textContent : "");
    return t || clean(articleTitle() + ". The Leap Journal. " + pageHref());
  }
  function save(blob, filename) {
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
  }
  function fileStem(f, parts, n) {
    var id = f.root.id || (f.root.querySelector("[id^=fig-]") || {}).id || "";
    // named after the title, else the caption (without "Figure 2:"), else the id
    var cap = parts.notes.replace(/^(Figure|Fig\.?)\s*[\d.]+\s*[:.]\s*/i, "").split(/[.:;]| Source/)[0];
    return "leap-journal-" + (slug(parts.title) || slug(cap) || slug(id) || "figure-" + (n + 1));
  }
  function wrap(ctx, text, width) {
    var words = clean(text).split(" "), lines = [], line = "";
    words.forEach(function (w) {
      var test = line ? line + " " + w : w;
      if (line && ctx.measureText(test).width > width) { lines.push(line); line = w; }
      else line = test;
    });
    if (line) lines.push(line);
    return lines;
  }

  // What goes in the PNG for this figure: title, subtitle, notes, image
  function collect(f) {
    var root = f.root, out = { title: "", subtitle: "", notes: "", cite: citation() };
    if (f.kind === "card") {
      out.title = clean((root.querySelector(".leap-figure-title, .leap-figure-head h4") || {}).textContent);
      out.subtitle = clean((root.querySelector(".leap-figure-head p") || {}).textContent);
      out.notes = clean((root.querySelector(".leap-figure-notes") || {}).textContent);
    } else {
      var cap = root.querySelector("figcaption");
      // carousel: the caption is plain text after the carousel, not a figcaption
      if (!cap) {
        var ps = root.querySelectorAll(":scope > p, :scope > figure > p, figure > figcaption");
        cap = ps[ps.length - 1];
      }
      out.notes = clean(cap ? cap.textContent : "");
      var slide = root.querySelector(".hx-slide.is-on");
      if (slide) out.title = clean(slide.dataset.name);
    }
    out.plot = Array.prototype.find.call(root.querySelectorAll(PLOT), visible);
    out.img = root.querySelector(".hx-slide.is-on img") ||
      Array.prototype.find.call(root.querySelectorAll("img"), function (im) {
        return visible(im) && !im.closest(".leap-fig-download, .leap-figure-foot");
      });
    return out;
  }

  function picture(parts) {
    if (parts.plot) {
      var ready = window.leapCharts ? window.leapCharts.ensure(parts.plot) : Promise.resolve();
      return ready.then(function () {
        if (!window.Plotly || !window.Plotly.toImage) throw new Error("Plotly not loaded");
        var w = parts.plot.offsetWidth || 800, h = parts.plot.offsetHeight || 450;
        return window.Plotly.toImage(parts.plot, {
          format: "png", width: w, height: h, scale: Math.max(2, 1600 / w)
        }).then(loadImage);
      });
    }
    if (parts.img) {
      // the original file at full resolution (the page may show a smaller
      // WebP: data-full is set by scripts/optimize-site.py)
      return loadImage(parts.img.dataset.full || parts.img.currentSrc || parts.img.src);
    }
    return Promise.reject(new Error("nothing to draw"));
  }

  // ---- compose the PNG — Figma "Downloaded" (2187:652) ----------------------
  // 863 design px wide. Title band: panel fill, 48px padding, Loretta 36/43.2
  // title, 14px, Spectral Light 18/27 subtitle. The figure on the canvas
  // white, 48px in from each side. Notes band: panel fill, 24/48 padding,
  // Public Sans Light 16/19 notes, a 0.5px rule, then the credit row: the Leap
  // logo 150 x 31.22 and, 32px to its right, the citation in Public Sans
  // Light 12.5/17 (not in Figma: added so a downloaded figure names its
  // article). Bands are ruled off in 0.5px grey.
  function compose(parts, pic, mark) {
    var iw = pic.naturalWidth || pic.width, ih = pic.naturalHeight || pic.height;
    var D = 863, PAD = 48, TEXT = D - 2 * PAD;           // design px
    var k = Math.min(3, Math.max(2, iw / TEXT));        // canvas px per design px
    var c = document.createElement("canvas"), ctx = c.getContext("2d");
    var F = {
      title: "400 " + 36 * k + "px " + DISPLAY,
      sub: "300 " + 18 * k + "px " + SERIF,
      notes: "300 " + 16 * k + "px " + SANS,
      cite: "300 " + 12.5 * k + "px " + SANS
    };
    var LH = { title: 43.2, sub: 27, notes: 19, cite: 17 };
    var markW = 150, markH = 31.22, CITE_X = PAD + markW + 32, CITE_W = TEXT - markW - 32;
    ctx.font = F.title;  var tl = parts.title ? wrap(ctx, parts.title, TEXT * k) : [];
    ctx.font = F.sub;    var sl = parts.subtitle ? wrap(ctx, parts.subtitle, TEXT * k) : [];
    ctx.font = F.notes;  var nl = parts.notes ? wrap(ctx, parts.notes, TEXT * k) : [];
    ctx.font = F.cite;   var cl = parts.cite ? wrap(ctx, "Cite as: " + parts.cite, CITE_W * k) : [];

    var headH = tl.length || sl.length
      ? 48 + tl.length * LH.title + (tl.length && sl.length ? 14 : 0) + sl.length * LH.sub + 48 : 0;
    var picH = ih * (TEXT / iw);
    var bodyH = 24 + picH + 24;
    var creditH = Math.max(markH, cl.length * LH.cite);
    var footH = 24 + nl.length * LH.notes + (nl.length ? 20 + 20 : 0) + creditH + 24;
    var H = headH + bodyH + footH;

    c.width = Math.round(D * k);
    c.height = Math.round(H * k);
    ctx.scale(k, k);
    ctx.textBaseline = "alphabetic";
    function text(lines, font, lh, size, x, y) {      // y: top of the first line box
      ctx.font = font.replace(/[\d.]+px/, size + "px");
      lines.forEach(function (l, i) {
        // baseline: half-leading above, then roughly the ascent of the face
        ctx.fillText(l, x, y + i * lh + (lh - size) / 2 + size * 0.8);
      });
    }
    ctx.fillStyle = CANVAS; ctx.fillRect(0, 0, D, H);
    ctx.fillStyle = PANEL;
    if (headH) ctx.fillRect(0, 0, D, headH);
    ctx.fillRect(0, headH + bodyH, D, footH);

    ctx.fillStyle = INK;
    var y = 48;
    text(tl, F.title, LH.title, 36, PAD, y);
    y += tl.length * LH.title + (tl.length && sl.length ? 14 : 0);
    text(sl, F.sub, LH.sub, 18, PAD, y);

    ctx.drawImage(pic, PAD, headH + 24, TEXT, picH);

    y = headH + bodyH + 24;
    text(nl, F.notes, LH.notes, 16, PAD, y);
    y += nl.length * LH.notes;
    var ruleY = 0;
    if (nl.length) { ruleY = y + 20; y += 40; }
    ctx.drawImage(mark, PAD, y, markW, markH);
    ctx.fillStyle = SOFT;
    text(cl, F.cite, LH.cite, 12.5, CITE_X, y + (cl.length === 1 ? (markH - LH.cite) / 2 : 0));
    ctx.fillStyle = INK;

    // 0.5px rules: around the whole image and between the bands
    ctx.strokeStyle = GREY; ctx.lineWidth = 0.5;
    ctx.strokeRect(0.25, 0.25, D - 0.5, H - 0.5);
    [headH, headH + bodyH].forEach(function (ly) {
      if (!ly) return;
      ctx.beginPath(); ctx.moveTo(0, ly); ctx.lineTo(D, ly); ctx.stroke();
    });
    if (ruleY) { ctx.beginPath(); ctx.moveTo(PAD, ruleY); ctx.lineTo(D - PAD, ruleY); ctx.stroke(); }
    return c;
  }

  // the button shows what is happening, then goes back to its icon
  function busy(btn, state) {
    var bi = btn.querySelector("i.bi");
    if (bi) bi.className = "bi " + { work: "bi-hourglass-split", done: "bi-check2",
      fail: "bi-exclamation-circle", idle: "bi-download" }[state];
    btn.classList.toggle("is-busy", state === "work");
    btn.disabled = state === "work";
  }
  function settle(btn, ok) {
    busy(btn, ok ? "done" : "fail");
    if (!ok && btn.classList.contains("leap-fig-btn")) say(btn, "Download failed");
    setTimeout(function () { busy(btn, "idle"); }, 1800);
  }

  function downloadImage(f, n, btn) {
    if (btn.disabled) return;
    busy(btn, "work");
    var parts = collect(f);
    var fonts = document.fonts
      ? Promise.all([
          document.fonts.load("400 36px Loretta"), document.fonts.load("300 18px Spectral"),
          document.fonts.load('300 16px "Public Sans"')
        ]).catch(function () {})
      : Promise.resolve();
    Promise.all([picture(parts), loadImage(MARK), fonts]).then(function (r) {
      var canvas = compose(parts, r[0], r[1]);
      return new Promise(function (resolve, reject) {
        canvas.toBlob(function (b) { b ? resolve(b) : reject(new Error("toBlob")); }, "image/png");
      });
    }).then(function (blob) {
      save(blob, fileStem(f, parts, n) + ".png");
      settle(btn, true);
    }).catch(function (e) {
      console.error("Figure download failed:", e);
      settle(btn, false);
    });
  }

  // ---- chart data: a CSV of what the chart plots ---------------------------
  function list(v) {
    return v && typeof v !== "string" && typeof v.length === "number"
      ? Array.prototype.slice.call(v) : null;
  }
  function cell(v) {
    if (v === null || v === undefined || (typeof v === "number" && isNaN(v))) return "";
    var t = String(v);
    return /[",\n\r]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t;
  }
  function axisName(gd, ax, fallback) {
    var a = gd._fullLayout && gd._fullLayout[ax];
    var t = a && a.title && a.title.text;
    return clean(String(t || "").replace(/<[^>]+>/g, "")) || fallback;
  }
  function chartCsv(gd) {
    var traces = (gd._fullData || gd.data || []).filter(function (t) { return t.visible !== false; });
    var rows = [];
    var xn = axisName(gd, "xaxis", "x"), yn = axisName(gd, "yaxis", "y");
    // a grid (heatmap, contour): one row per cell
    var grids = traces.filter(function (t) { return list(t.z) && list(t.z[0]); });
    if (grids.length) {
      rows.push([grids.length > 1 ? "series" : null, xn, yn, "value"].filter(Boolean));
      grids.forEach(function (t, k) {
        var xs = list(t.x), ys = list(t.y);
        list(t.z).forEach(function (zr, i) {
          list(zr).forEach(function (z, j) {
            var r = [xs ? xs[j] : j, ys ? ys[i] : i, z];
            if (grids.length > 1) r.unshift(t.name || "series " + (k + 1));
            rows.push(r);
          });
        });
      });
      return rows;
    }
    // shares of a whole (pie, donut)
    var pies = traces.filter(function (t) { return list(t.labels) && list(t.values); });
    if (pies.length) {
      rows.push(["label", "value"]);
      pies.forEach(function (t) {
        var v = list(t.values);
        list(t.labels).forEach(function (l, i) { rows.push([l, v[i]]); });
      });
      return rows;
    }
    var xy = traces.map(function (t, k) {
      return { name: t.name || "series " + (k + 1), x: list(t.x), y: list(t.y) };
    }).filter(function (t) { return t.x && t.y; });
    if (!xy.length) return null;
    // every series on the same x values: one column each
    var same = xy.every(function (t) {
      return t.x.length === xy[0].x.length &&
        t.x.every(function (v, i) { return String(v) === String(xy[0].x[i]); });
    });
    if (same) {
      rows.push([xn].concat(xy.length === 1 ? [yn] : xy.map(function (t) { return t.name; })));
      xy[0].x.forEach(function (v, i) {
        rows.push([v].concat(xy.map(function (t) { return t.y[i]; })));
      });
    } else {
      rows.push(["series", xn, yn]);
      xy.forEach(function (t) {
        t.x.forEach(function (v, i) { rows.push([t.name, v, t.y[i]]); });
      });
    }
    return rows;
  }
  function downloadData(f, n, btn) {
    if (btn.disabled) return;
    busy(btn, "work");
    var parts = collect(f);
    var ready = parts.plot && window.leapCharts ? window.leapCharts.ensure(parts.plot) : Promise.resolve();
    ready.then(function () {
      var rows = parts.plot && chartCsv(parts.plot);
      if (!rows) throw new Error("no plotted data to export");
      var csv = rows.map(function (r) { return r.map(cell).join(","); }).join("\r\n") + "\r\n";
      // the BOM makes Excel read the file as UTF-8
      save(new Blob(["\ufeff" + csv], { type: "text/csv;charset=utf-8" }), fileStem(f, parts, n) + ".csv");
      settle(btn, true);
    }).catch(function (e) {
      console.error("Chart data download failed:", e);
      settle(btn, false);
    });
  }
});
