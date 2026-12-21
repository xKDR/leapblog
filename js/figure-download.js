// Download any figure as a Leap-branded PNG.
//
// Every figure on a page (chart cards, Plotly charts, matplotlib output,
// images, the before/after carousel) gets a small download button in its
// top-right corner. Clicking it builds a PNG in the browser:
//
//   title and subtitle      (chart cards: their own; carousel: the slide name)
//   the figure itself       (Plotly charts are re-rendered at high resolution)
//   ─────────────────────
//   caption / source notes                                     [Leap logo]
//   From "<article title>", The Leap Journal · <page link>
//
// Branding: the yellow Leap logo, bottom-right in the source row (the
// user's call, overriding the dataviz guide's solid ink burst).
// Everything is drawn from files on this site, so nothing leaves the browser.
document.addEventListener("DOMContentLoaded", function () {
  var main = document.querySelector("main.content");
  if (!main || !document.createElement("canvas").getContext) return;

  // ---- tokens (theme/leap.scss, dataviz guide) ----------------------------
  var INK = "#161615", CANVAS = "#FFFEFA", GREY = "#8E8E88", RULE = "#E8E6DF";
  var SERIF = '"Spectral", Georgia, serif';
  var SANS = '"Public Sans", "Helvetica Neue", Arial, sans-serif';
  var MARK = "/assets/logo/leap-logo.svg";   // yellow Leap logo, 294 x 61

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

  seen.forEach(function (f, n) {
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "leap-fig-download";
    btn.title = "Download as PNG";
    btn.setAttribute("aria-label", "Download this figure as a PNG");
    btn.innerHTML = '<i class="bi bi-download" aria-hidden="true"></i>';
    f.anchor.classList.add("leap-fig-anchor");
    f.anchor.appendChild(btn);
    btn.addEventListener("click", function () { download(f, n, btn); });
  });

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
  function articleTitle() {
    var h = document.querySelector(".leap-article-header h1, h1.title");
    return clean(h ? h.textContent : document.title.split(" – ")[0]);
  }
  // The published address, not wherever the page is being viewed from: the
  // citation block (js/article-cite.js) carries it, built from site-url
  function pageUrl() {
    var c = document.querySelector('link[rel="canonical"]');
    var cite = document.querySelector(".leap-cite-text a[href^='http'], .quarto-appendix-citeas a[href^='http']");
    var url = (c && c.href) || (cite && cite.href) || location.href.split("#")[0];
    return url.replace(/^https?:\/\//, "").replace(/\/$/, "");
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
    var root = f.root, out = { title: "", subtitle: "", notes: "" };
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
        return visible(im) && !im.closest(".leap-fig-download");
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

  // ---- compose the PNG ----------------------------------------------------
  function compose(parts, pic, mark) {
    var iw = pic.naturalWidth || pic.width, ih = pic.naturalHeight || pic.height;
    var W = Math.min(2400, Math.max(1200, iw));   // inner width, in pixels
    var k = W / 1000;                              // 1 design px at 1000 wide
    var pad = 48 * k, gap = 24 * k;
    var picH = Math.round(ih * (W / iw));
    var markH = 34 * k, markW = markH * 294 / 61;

    var c = document.createElement("canvas"), ctx = c.getContext("2d");
    var F = {
      title: "600 " + 30 * k + "px " + SERIF,
      sub: "italic 400 " + 18 * k + "px " + SERIF,
      notes: "400 " + 15 * k + "px " + SANS,
      credit: "400 " + 13 * k + "px " + SANS
    };
    var textW = W - markW - gap;
    ctx.font = F.title;  var tl = parts.title ? wrap(ctx, parts.title, W) : [];
    ctx.font = F.sub;    var sl = parts.subtitle ? wrap(ctx, parts.subtitle, W) : [];
    ctx.font = F.notes;  var nl = parts.notes ? wrap(ctx, parts.notes, textW) : [];
    ctx.font = F.credit;
    var credit = "From “" + articleTitle() + "”, The Leap Journal · " + pageUrl();
    var cl = wrap(ctx, credit, textW);

    var LH = { title: 38 * k, sub: 26 * k, notes: 22 * k, credit: 19 * k };
    var headH = tl.length * LH.title + (sl.length ? 8 * k + sl.length * LH.sub : 0);
    var footText = nl.length * LH.notes + (nl.length ? 8 * k : 0) + cl.length * LH.credit;
    var footH = Math.max(markH, footText);
    var H = pad + (headH ? headH + gap : 0) + picH + gap + 20 * k + footH + pad;

    c.width = Math.round(W + 2 * pad);
    c.height = Math.round(H);
    ctx.fillStyle = CANVAS;
    ctx.fillRect(0, 0, c.width, c.height);
    ctx.textBaseline = "top";

    var y = pad;
    ctx.fillStyle = INK;
    ctx.font = F.title;
    tl.forEach(function (l) { ctx.fillText(l, pad, y + 4 * k); y += LH.title; });
    if (sl.length) {
      y += 8 * k; ctx.font = F.sub;
      sl.forEach(function (l) { ctx.fillText(l, pad, y + 3 * k); y += LH.sub; });
    }
    if (headH) y += gap;

    ctx.drawImage(pic, pad, y, W, picH);
    y += picH + gap;

    ctx.fillStyle = RULE;                         // hairline above the source row
    ctx.fillRect(pad, y, W, Math.max(1, Math.round(k)));
    y += 20 * k;

    var ty = y + (footH - footText);              // text sits on the row's baseline
    ctx.fillStyle = INK; ctx.font = F.notes;
    nl.forEach(function (l) { ctx.fillText(l, pad, ty + 2 * k); ty += LH.notes; });
    if (nl.length) ty += 8 * k;
    ctx.fillStyle = GREY; ctx.font = F.credit;
    cl.forEach(function (l) { ctx.fillText(l, pad, ty + 2 * k); ty += LH.credit; });

    ctx.drawImage(mark, pad + W - markW, y + footH - markH, markW, markH);
    return c;
  }

  function download(f, n, btn) {
    if (btn.disabled) return;
    btn.disabled = true;
    var icon = btn.querySelector("i");
    icon.className = "bi bi-hourglass-split";
    var parts = collect(f);
    var fonts = document.fonts
      ? Promise.all([
          document.fonts.load("600 30px Spectral"), document.fonts.load("italic 400 18px Spectral"),
          document.fonts.load('400 15px "Public Sans"')
        ]).catch(function () {})
      : Promise.resolve();
    Promise.all([picture(parts), loadImage(MARK), fonts]).then(function (r) {
      var canvas = compose(parts, r[0], r[1]);
      return new Promise(function (resolve, reject) {
        canvas.toBlob(function (b) { b ? resolve(b) : reject(new Error("toBlob")); }, "image/png");
      });
    }).then(function (blob) {
      var id = f.root.id || (f.root.querySelector("[id^=fig-]") || {}).id || "";
      // named after the title, else the caption (without "Figure 2:"), else the id
      var cap = parts.notes.replace(/^(Figure|Fig\.?)\s*[\d.]+\s*[:.]\s*/i, "").split(/[.:;]| Source/)[0];
      var name = slug(parts.title) || slug(cap) || slug(id) || "figure-" + (n + 1);
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "leap-journal-" + name + ".png";
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
      icon.className = "bi bi-check2";
    }).catch(function (e) {
      console.error("Figure download failed:", e);
      icon.className = "bi bi-exclamation-circle";
      btn.title = "Download failed";
    }).then(function () {
      setTimeout(function () {
        icon.className = "bi bi-download";
        btn.title = "Download as PNG";
        btn.disabled = false;
      }, 1800);
    });
  }
});
