// Reading an article.
//
//   1. The reading bar. Reading down through the text, it stands in the top
//      bar's place; scrolling up, reaching the end, or going to the top bar
//      gives the top bar back. It lies over the page, so nothing moves.
//   2. Text settings: smaller, larger, and the page colour (white, cream,
//      night), remembered for the next visit.
//   3. How far the reader is: the 28 squares under the contents beside the
//      text, and on a phone a yellow line along the bottom edge.
//
// Runs after js/article-toc.js (the list of parts) and js/article-cite.js
// (which puts the end of the article in order). Without it the top bar and the
// article are simply as they are.
//
// For the read-aloud player: the bar is [data-reading-bar], with an empty
// [data-listen-slot] for its button; the phone's line is [data-reading-line],
// hidden while <html> has the class "is-listening".
document.addEventListener("DOMContentLoaded", function () {
  var header = document.querySelector(".leap-article-header");
  var content = document.querySelector("main.content");
  if (!header || !content) return;

  var root = document.documentElement;
  var kicker = header.querySelector("[data-read-minutes]");
  var minutes = kicker ? +kicker.getAttribute("data-read-minutes") : 0;
  var title = header.querySelector("h1.title");
  var name = title ? title.textContent.trim() : document.title;
  var parts = ((window.leapToc && window.leapToc.sections) || []).filter(function (s) { return !s.outside; });
  var narrow = window.matchMedia("(max-width: 991.98px)");

  function store(key, value) { try { localStorage.setItem(key, value); } catch (e) {} }
  function stored(key) { try { return localStorage.getItem(key); } catch (e) { return null; } }

  // ---- the bar ------------------------------------------------------------
  var bar = document.createElement("div");
  bar.className = "leap-reading";
  bar.setAttribute("data-reading-bar", "");
  bar.setAttribute("role", "region");
  bar.setAttribute("aria-label", "While you read");
  bar.innerHTML =
    '<div class="leap-reading-in">' +
    '<div class="leap-reading-left">' +
    '<a class="leap-reading-home" href="/index.html" aria-label="The Leap Journal, home">' +
    '<svg aria-hidden="true" width="22" height="24" viewBox="0 0 48.83 53.53">' +
    '<path fill="#FFCE00" d="M0 4.87h4.88v48.65H0zM0 48.66l4.88 4.87L34.17 4.87 29.29 0zM7.32 21.89l4.88 4.87-7.32 26.76L0 48.66zM29.29 38.93l4.88 4.86-29.29 9.73L0 48.66zM0 48.66l34.17-29.2 4.88 4.87L4.88 53.52zM0 48.66h48.83v4.86H0z"/>' +
    '<path fill="currentColor" d="M0 4.87h4.88v4.86H0zM29.29 0h4.88v4.87h-4.88zM7.32 21.89h4.88v4.87H7.32zM29.29 38.93h4.89v4.86h-4.89zM34.17 19.46h4.88v4.87h-4.88zM43.95 48.66h4.88v4.86h-4.88z"/></svg></a>' +
    '<span class="leap-reading-name"></span><span class="leap-reading-time"></span></div>' +
    '<div class="leap-reading-tools">' +
    '<span data-listen-slot></span>' +
    (parts.length ?
      '<button type="button" class="leap-rb leap-reading-contents" aria-expanded="false" aria-controls="leap-reading-list">' +
      '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="square"><path d="M2 4h12M2 8h12M2 12h8"/></svg>' +
      '<span class="leap-reading-word">Contents</span></button>' : '') +
    '<button type="button" class="leap-rb leap-reading-text" aria-expanded="false" aria-controls="leap-text-menu" aria-label="Text settings">' +
    '<span class="leap-reading-aa" aria-hidden="true">Aa</span><span class="leap-reading-word" aria-hidden="true">Text</span></button>' +
    '</div>' +
    '<div id="leap-text-menu" class="leap-text-menu" role="group" aria-label="Text settings" hidden>' +
    '<button type="button" class="leap-rb" data-do="smaller" aria-label="Smaller text" title="Smaller text"><span aria-hidden="true">A\u2212</span></button>' +
    '<button type="button" class="leap-rb" data-do="larger" aria-label="Larger text" title="Larger text"><span aria-hidden="true">A+</span></button>' +
    '<button type="button" class="leap-rb" data-do="page"><span class="leap-page-dot" aria-hidden="true"></span></button>' +
    '<span class="visually-hidden" aria-live="polite"></span></div>' +
    (parts.length ? '<nav id="leap-reading-list" class="leap-reading-list" aria-label="Contents" hidden><ul></ul></nav>' : '') +
    '</div>';
  bar.querySelector(".leap-reading-name").textContent = name;

  // after the site's header, so the keyboard meets it before the article
  var masthead = document.getElementById("quarto-header");
  if (masthead) masthead.insertAdjacentElement("afterend", bar);
  else document.body.insertBefore(bar, document.body.firstChild);

  var timeSay = bar.querySelector(".leap-reading-time");
  var textButton = bar.querySelector(".leap-reading-text");
  var textMenu = bar.querySelector(".leap-text-menu");
  var listButton = bar.querySelector(".leap-reading-contents");
  var list = bar.querySelector(".leap-reading-list");
  var panels = [[textButton, textMenu]];
  if (list) panels.push([listButton, list]);

  function openPanel() { return !textMenu.hidden || (list && !list.hidden); }
  function show(panel) {                 // one panel at a time; null shuts both
    panels.forEach(function (p) {
      var on = p[1] === panel;
      p[1].hidden = !on;
      p[0].setAttribute("aria-expanded", on ? "true" : "false");
    });
  }
  textButton.addEventListener("click", function () { show(textMenu.hidden ? textMenu : null); look(); });
  if (list) listButton.addEventListener("click", function () {
    if (list.hidden) fillList();
    show(list.hidden ? list : null);
    look();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape" || !openPanel()) return;
    var button = !textMenu.hidden ? textButton : listButton;
    show(null);
    button.focus({ preventScroll: true });
    look();
  });
  document.addEventListener("click", function (e) {
    if (!openPanel()) return;
    var inside = textMenu.contains(e.target) || (list && list.contains(e.target)) ||
                 textButton.contains(e.target) || (listButton && listButton.contains(e.target));
    if (!inside || (list && list.contains(e.target) && e.target.closest("a"))) { show(null); look(); }
  });
  bar.addEventListener("focusout", function (e) {
    if (e.relatedTarget && !bar.contains(e.relatedTarget) && openPanel()) show(null);
  });

  // ---- the list of parts --------------------------------------------------
  function current() {
    var at = 0, line = window.innerHeight * 0.25;
    parts.forEach(function (p, i) { if (p.el.getBoundingClientRect().top <= line) at = i; });
    return at;
  }
  function fillList() {
    var ul = list.querySelector("ul"), at = current();
    ul.textContent = "";
    function row(p, sub, here) {
      var li = document.createElement("li"), a = document.createElement("a");
      a.href = "#" + p.id;
      a.textContent = p.text;
      if (sub) a.className = "is-sub";
      if (here) a.setAttribute("aria-current", "location");
      li.appendChild(a);
      ul.appendChild(li);
    }
    parts.forEach(function (p, i) {
      row(p, false, i === at);
      if (i === at) p.subs.forEach(function (s) { row(s, true, false); });
    });
  }

  // ---- text size and page colour ------------------------------------------
  // The sizes themselves are in theme/leap-reading.scss (html[data-size]).
  var SIZES = 5;
  var saidSize = textMenu.querySelector("[aria-live]");
  var smaller = textMenu.querySelector('[data-do="smaller"]');
  var larger = textMenu.querySelector('[data-do="larger"]');
  var pageButton = textMenu.querySelector('[data-do="page"]');
  function size() {
    var z = parseInt(root.getAttribute("data-size"), 10);
    return z >= 0 && z < SIZES ? z : (narrow.matches ? 1 : 2);
  }
  function sayEnds() {
    smaller.setAttribute("aria-disabled", size() === 0 ? "true" : "false");
    larger.setAttribute("aria-disabled", size() === SIZES - 1 ? "true" : "false");
  }
  // keep the reader's place while the text changes size
  function keepingPlace(change) {
    var line = 100, all = content.querySelectorAll("p, li, h2, h3, figure, details, .leap-figure");
    var el = null;
    for (var i = 0; i < all.length && !el; i++) {
      var r = all[i].getBoundingClientRect();
      if (r.height && r.bottom > line) el = all[i];
    }
    var before = el && window.scrollY > 200 ? el.getBoundingClientRect() : null;
    root.style.overflowAnchor = "none";       // or the browser corrects it too
    held = true;
    change();
    if (before) {
      var after = el.getBoundingClientRect();
      var part = before.top < line ? (line - before.top) / before.height : 0;
      window.scrollBy({ top: part ? after.top + part * after.height - line : after.top - before.top, behavior: "instant" });
    }
    setTimeout(function () { root.style.overflowAnchor = ""; held = false; peak = window.scrollY; look(); }, 80);
  }
  function resize(step) {
    var z = Math.max(0, Math.min(SIZES - 1, size() + step));
    if (z === size()) return;
    keepingPlace(function () { root.setAttribute("data-size", z); });
    store("leap-text-size", z);
    saidSize.textContent = "Size " + (z + 1) + " of " + SIZES;
    sayEnds();
  }
  smaller.addEventListener("click", function () { resize(-1); });
  larger.addEventListener("click", function () { resize(1); });

  // Night is Quarto's own scheme, so this button and the top bar's agree; cream
  // is a colour of the day page.
  function night() { return document.body.classList.contains("quarto-dark"); }
  function paintPage() {
    var cream = !night() && stored("leap-page") === "cream";
    root.classList.toggle("leap-cream", cream);
    var say = night() ? "Night page. Change to white" : cream ? "Cream page. Change to night" : "White page. Change to cream";
    pageButton.setAttribute("aria-label", say);
    pageButton.title = say;
    pageButton.firstChild.className = "leap-page-dot is-next-" + (night() ? "white" : cream ? "night" : "cream");
  }
  pageButton.addEventListener("click", function () {
    var toggle = window.quartoToggleColorScheme;
    if (night()) { store("leap-page", "white"); if (toggle) toggle(); }
    else if (root.classList.contains("leap-cream")) { store("leap-page", "white"); if (toggle) toggle(); else store("leap-page", "cream"); }
    else store("leap-page", "cream");
    paintPage();
  });
  new MutationObserver(paintPage).observe(document.body, { attributes: true, attributeFilter: ["class"] });
  paintPage();
  sayEnds();

  // ---- how far along ------------------------------------------------------
  var line = document.createElement("div");
  line.className = "leap-reading-line";
  line.setAttribute("data-reading-line", "");
  line.innerHTML = '<div><span></span></div>';
  document.body.appendChild(line);

  var box = null, boxSay = null, squares = [];
  var rail = document.querySelector(".leap-rail");
  if (rail) {
    box = document.createElement("div");
    box.className = "leap-progress";
    box.innerHTML = '<p></p><div aria-hidden="true">' + new Array(29).join("<span></span>") + '</div>';
    boxSay = box.querySelector("p");
    squares = box.querySelectorAll("span");
    var toc = rail.querySelector(".leap-toc");
    rail.insertBefore(box, toc ? toc.nextSibling : rail.querySelector(".leap-rail-up"));
  }
  [line, box].forEach(function (el) {
    if (!el) return;
    el.setAttribute("role", "progressbar");
    el.setAttribute("aria-label", "How far you have read");
    el.setAttribute("aria-valuemin", "0");
    el.setAttribute("aria-valuemax", "100");
  });

  var start = header.nextElementSibling;
  while (start && (/^(SCRIPT|STYLE|TEMPLATE)$/.test(start.tagName) || start.classList.contains("leap-bar"))) {
    start = start.nextElementSibling;
  }
  var textEnd = content.querySelector(".leap-end") || document.getElementById("quarto-appendix");
  var cite = document.getElementById("cite-this-article") || textEnd;

  var shown = null;
  function progress() {
    var done = 0;
    if (start && window.scrollY >= 40) {
      var from = start.getBoundingClientRect().top;
      var to = textEnd ? textEnd.getBoundingClientRect().top : content.getBoundingClientRect().bottom;
      done = Math.max(0, Math.min(1, (window.innerHeight * 0.75 - from) / (to - from || 1)));
    }
    done = Math.round(done * 1000) / 10;
    if (done === shown) return;
    shown = done;
    var left = Math.max(1, Math.ceil(minutes * (1 - done / 100)));
    var say = done >= 99.5 ? "Finished" : done > 0 ? left + " min left" : minutes + " min read";
    if (!minutes) say = done >= 99.5 ? "Finished" : Math.round(done) + "% read";
    timeSay.textContent = say;
    line.firstChild.style.width = done + "%";
    [line, box].forEach(function (el) {
      if (!el) return;
      el.setAttribute("aria-valuenow", Math.round(done));
      el.setAttribute("aria-valuetext", say);
    });
    if (!box) return;
    boxSay.textContent = say;
    var n = done >= 99.5 ? 28 : Math.max(1, Math.floor(done / 100 * 28 + 0.5));
    Array.prototype.forEach.call(squares, function (s, i) {
      s.className = i === n - 1 ? "is-here" : i < n ? "is-read" : "";
    });
  }

  // ---- when the bar stands in --------------------------------------------
  // Down 24px from the highest point means reading; up 60px from the lowest
  // means looking for something, and the top bar comes back.
  var up = true, peak = window.scrollY, low = peak, held = false, on = false;   // not until a move down
  function look() {
    progress();
    if (held) return;
    var y = window.scrollY;
    if (up) { low = Math.min(low, y); if (y > low + 24) { up = false; peak = y; } }
    else { peak = Math.max(peak, y); if (y < peak - 60) { up = true; low = y; } }
    var reading = header.getBoundingClientRect().bottom < 60 && !up &&
                  (!cite || cite.getBoundingClientRect().top > window.innerHeight * 0.6) &&
                  !(masthead && masthead.querySelector(".navbar-collapse.show, .dropdown-menu.show"));
    var want = !!(openPanel() || bar.querySelector(":focus-visible") || reading);
    if (want === on) return;
    on = want;
    if (!on) show(null);
    root.classList.toggle("is-reading", on);
  }
  // the keyboard, or a pointer, in the top bar keeps it
  if (masthead) masthead.addEventListener("focusin", function () { up = true; low = window.scrollY; look(); });

  var due = false;
  function soon() {
    if (due) return;
    due = true;
    requestAnimationFrame(function () { due = false; look(); });
  }
  document.addEventListener("scroll", soon, { passive: true });
  window.addEventListener("resize", function () { shown = null; sayEnds(); soon(); });
  // some embedded browsers send no scroll events (as js/article-toc.js)
  setInterval(look, 500);
  look();
});
