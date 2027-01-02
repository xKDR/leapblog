// Load the heavy libraries only when a page needs them; Plotly, only when
// the reader gets near a chart.
//
// MATH: a page with a formula (.math) asks for MathJax (2.3 MB, about 680 KB
// as sent) at once, not on scrolling: until it arrives all there is to show is
// the TeX source. On load it typesets the whole page by itself. Meanwhile
// scripts/optimize-site.py keeps the source out of sight (html.leap-math-wait).
//
// CHARTS:
// scripts/optimize-site.py strips the 4.8 MB Plotly bundle (and MathJax)
// that Quarto writes into every chart, and turns each chart's drawing code
// into an inert <script type="text/plain" data-leap-plot>. This file:
//   - watches the charts; when the first one comes within ~1.5 screens,
//     it loads Plotly ONCE, then draws each chart as it approaches
//   - waits for the webfonts before drawing, so Plotly measures labels in
//     Public Sans and nothing overlaps (this replaces js/chart-fonts.js)
//   - exposes window.leapCharts.ensure(div) → Promise, so the figure viewer
//     and the PNG download can draw a chart on demand
// A page without charts does nothing.
(function () {
  var PLOTLY = "/js/vendor/plotly.min.js";
  var MATHJAX = "/js/vendor/mathjax-tex-svg-full.js";
  var jobs = new Map(), lib = null, mathjax = null;

  function once(src) {
    return new Promise(function (resolve, reject) {
      var s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.onload = resolve;
      s.onerror = function () { s.remove(); reject(new Error("could not load " + src)); };
      document.head.appendChild(s);
    });
  }
  // one more try after a pause: a dropped connection should not leave the
  // page without its charts or its mathematics
  function load(src) {
    return once(src).catch(function () {
      return new Promise(function (r) { setTimeout(r, 1500); }).then(function () { return once(src); });
    });
  }
  function needMath() {
    if (window.MathJax && window.MathJax.version) return Promise.resolve();
    window.PlotlyConfig = { MathJaxConfig: "local" };
    return mathjax || (mathjax = load(MATHJAX).catch(function (e) { mathjax = null; throw e; }));
  }
  function plotly() {
    return lib || (lib = load(PLOTLY).catch(function (e) { lib = null; throw e; }));
  }
  var fonts = !document.fonts ? Promise.resolve() : Promise.race([
    document.fonts.load('400 12px "Public Sans"').then(function () { return document.fonts.ready; }),
    new Promise(function (r) { setTimeout(r, 2500); })       // never wait forever
  ]).catch(function () {});

  // the chart div belonging to each inert script (it sits right before it)
  function pairs(root) {
    var out = [];
    root.querySelectorAll('script[type="text/plain"][data-leap-plot]').forEach(function (s) {
      var m = /getElementById\("([^"]+)"\)/.exec(s.textContent);
      var div = m && document.getElementById(m[1]);
      if (div) out.push({ div: div, script: s });
    });
    return out;
  }
  // ---- math ---------------------------------------------------------------
  // The formulas are shown once they are typeset. If the library cannot be
  // fetched, their source is shown (better than a blank) and it is asked for
  // again when the connection returns.
  function showMath() { document.documentElement.classList.remove("leap-math-wait"); }
  function typesetPage() {
    needMath().then(function () {
      return window.MathJax.startup && window.MathJax.startup.promise;
    }).then(showMath, function (e) {
      showMath();
      console.error("Formulas failed to load:", e);
      window.addEventListener("online", typesetPage, { once: true });
    });
  }
  if (document.querySelector("main .math")) typesetPage();

  // ---- charts -------------------------------------------------------------
  var all = [], io = null;

  function drawn(div) { return !!div._fullLayout; }
  // load() has already tried twice: say so where the chart would be, and let
  // the reader ask again
  function say(div) {
    var lost = document.createElement("div");
    lost.className = "leap-lost";
    lost.innerHTML = '<p role="status">This graph did not load.</p><button type="button">Try again</button>';
    lost.lastChild.addEventListener("click", function (e) {
      e.stopPropagation();   // or the full-screen viewer takes the click: the button is gone by then
      ensure(div);
    });
    div.classList.add("leap-plot-lost");
    div.appendChild(lost);
  }
  function unsay(div) {
    var lost = div.querySelector(":scope > .leap-lost");
    if (lost) lost.remove();
    div.classList.remove("leap-plot-lost");
  }
  function ensure(div) {
    var p = all.find(function (x) { return x.div === div || x.div.contains(div) || div.contains(x.div); });
    if (!p) return Promise.resolve();
    if (drawn(p.div)) return Promise.resolve();
    if (jobs.has(p.div)) return jobs.get(p.div);
    unsay(p.div);
    p.div.classList.add("leap-plot-loading");
    var job = Promise.all([
      plotly(), fonts, p.script.dataset.leapPlot === "mathjax" ? needMath() : null
    ]).then(function () {
      if (!drawn(p.div)) (new Function(p.script.textContent))();
      // Plotly.newPlot is async inside that code: wait until it has drawn
      return new Promise(function (resolve, reject) {
        var t0 = Date.now();
        (function wait() {
          if (drawn(p.div)) resolve();
          else if (Date.now() - t0 > 15000) reject(new Error("the chart was not drawn"));
          else setTimeout(wait, 30);
        })();
      });
    }).then(function () {
      p.div.classList.remove("leap-plot-loading");
      p.div.dispatchEvent(new CustomEvent("leap:chart-ready", { bubbles: true }));
    }, function (e) {
      jobs.delete(p.div);
      p.div.classList.remove("leap-plot-loading");
      console.error("Chart failed to load:", e);
      say(p.div);
    });
    jobs.set(p.div, job);
    return job;
  }
  window.leapCharts = { ensure: ensure };

  // draw each chart found under root as it comes near the screen
  function watch(root) {
    var found = pairs(root).filter(function (p) {
      return !all.some(function (q) { return q.div === p.div; });
    });
    if (!found.length) return;
    all = all.concat(found);
    if (!("IntersectionObserver" in window)) { found.forEach(function (p) { ensure(p.div); }); return; }
    io = io || new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        ensure(e.target);
      });
    }, { rootMargin: "150% 0px" });
    found.forEach(function (p) { io.observe(p.div); });
  }
  watch(document);

  // an article unfolded on the home page (js/unfold-article.js): its formulas
  // and its charts, the same way
  document.addEventListener("leap:content", function (e) {
    var root = e.detail.root;
    if (root.querySelector(".math")) {
      var had = window.MathJax && window.MathJax.version;     // else it typesets the whole page on arrival
      document.documentElement.classList.add("leap-math-wait");
      needMath().then(function () {
        return window.MathJax.startup && window.MathJax.startup.promise;
      }).then(function () {
        return had ? window.MathJax.typesetPromise([root]) : null;
      }).then(showMath, function (err) {
        showMath();
        console.error("Formulas failed to load:", err);
      });
    }
    watch(root);
  });

})();
