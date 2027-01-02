// What the cards share, on the home page, the Authors page, an author's page and
// after an article. Without this script every card shows and nothing is cut.
//
// 1. A picture on its way: its box keeps its size and shows the loading mark;
//    one more try if it fails, then the mark stands still.
// 2. A long title ends at a whole word with "…"; the whole title stays for
//    screen readers and on hover.
// 3. Rows that turn with arrows: the home page's authors and latest articles,
//    an author's page's recommended authors.
// 4. "Email the author": one button that turns into the address and copies it.
// 5. Every page: a jump within it stops just short of the bar.
(function () {
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  // ---- pictures ---------------------------------------------------------------
  var PICTURES = ".leap-thumb > img, .leap-pic > img";
  function picture(img) {
    var box = img.parentElement, tried = false;
    function done(ok) { box.classList.remove("is-waiting"); box.classList.toggle("is-lost", !ok); }
    function failed() {
      if (tried) { done(false); return; }
      tried = true;
      setTimeout(function () {                     // ask again: set the addresses afresh
        var set = img.getAttribute("srcset"), src = img.getAttribute("src");
        if (set) img.setAttribute("srcset", set);
        img.setAttribute("src", src);
      }, 1500);
    }
    if (img.complete && img.naturalWidth) { done(true); return; }
    box.classList.add("is-waiting");
    box.classList.remove("is-lost");
    img.onload = function () { done(true); };
    img.onerror = failed;
    if (img.complete && img.getAttribute("src") && img.loading !== "lazy") failed();
  }

  // ---- long titles ------------------------------------------------------------
  // [data-fit] is a box held to a number of lines by the style sheet
  function fit(box) {
    var link = box.querySelector("a") || box.closest("a") || box;
    var words = box.querySelector("a") || box;
    var text = words.firstChild;
    if (!text || text.nodeType !== 3 || !box.clientWidth) return;
    var full = words.getAttribute("data-full");
    if (full === null) { full = text.nodeValue; words.setAttribute("data-full", full); }
    text.nodeValue = full;
    link.removeAttribute("aria-label");
    link.removeAttribute("title");
    var half = 0.5 * parseFloat(getComputedStyle(box).lineHeight);
    function over() { return box.scrollHeight > box.clientHeight + half; }
    if (!over()) return;
    var parts = full.split(" ");
    while (parts.length > 1 && over()) {
      parts.pop();
      text.nodeValue = parts.join(" ").replace(/[\s,:;(“–-]+$/, "") + "…";
    }
    link.setAttribute("aria-label", full);
    link.setAttribute("title", full);
  }
  var widths = new WeakMap();
  var sizes = window.ResizeObserver && new ResizeObserver(function (entries) {
    entries.forEach(function (e) {                 // only a new width changes where the lines break
      var w = Math.round(e.contentRect.width);
      if (widths.get(e.target) === w) return;
      widths.set(e.target, w);
      fit(e.target);
    });
  });

  // pictures and titles under `root`: at load, and again when a card is redrawn
  function dress(root) {
    each(root.querySelectorAll(PICTURES), picture);
    each(root.querySelectorAll("[data-fit]"), function (box) {
      fit(box);
      if (sizes) sizes.observe(box);
    });
  }
  window.leapCards = { dress: dress, fit: fit, picture: picture };

  // ---- rows that turn ---------------------------------------------------------
  // data-turn="wrap": a few cards at a time, going round at both ends.
  // data-turn="ends": a row that scrolls by a card, the arrows faint at its ends.
  var phone = window.matchMedia("(max-width: 575.98px)");
  var tablet = window.matchMedia("(max-width: 991.98px)");
  function changed(query, then) {
    if (query.addEventListener) query.addEventListener("change", then);
    else query.addListener(then);
  }
  function turner(row) {
    var section = row.closest("section"), nav = section && section.querySelector(".leap-turn-nav");
    if (!nav) return;
    var cards = row.children, n = cards.length;
    var where = nav.querySelector(".leap-turn-where");
    var buttons = nav.querySelectorAll("button");
    var wrap = row.getAttribute("data-turn") === "wrap", at = 0;

    function say(from, to) {
      var text = (from < to ? from + " to " : "") + to + " of " + n;
      if (where.textContent !== text) where.textContent = text;
    }
    function per() { return phone.matches ? 1 : tablet.matches ? 2 : 3; }
    function show() {
      var step = per();
      at -= at % step;
      var last = Math.min(at + step, n);
      each(cards, function (card, i) { card.hidden = i < at || i >= last; });
      say(at + 1, last);
      each(row.querySelectorAll("[data-fit]"), fit);
    }
    function step() { return n > 1 ? cards[1].offsetLeft - cards[0].offsetLeft : 0; }
    function shown() { return step() ? Math.max(1, Math.round(row.clientWidth / step())) : n; }
    function now() {                               // the card the row stands at
      var end = row.scrollWidth - row.clientWidth;
      if (!step()) return 0;
      if (row.scrollLeft >= end - 4) return n - shown();
      return Math.round(row.scrollLeft / step());
    }
    function mark() {
      var i = now(), s = shown(), scrolls = row.scrollWidth > row.clientWidth + 4;
      nav.hidden = !scrolls;
      // a region of its own, reached by keyboard, only while it is a row to swipe
      if (scrolls) { row.setAttribute("tabindex", "0"); row.setAttribute("role", "region"); row.setAttribute("aria-label", "Slides sideways"); }
      else ["tabindex", "role", "aria-label"].forEach(function (a) { row.removeAttribute(a); });
      say(i + 1, Math.min(n, i + s));
      buttons[0].setAttribute("aria-disabled", String(i <= 0));
      buttons[1].setAttribute("aria-disabled", String(i >= n - s));
    }
    function turn(way) {
      if (wrap) {
        var by = per(), end = Math.floor((n - 1) / by) * by;
        at = way > 0 ? (at >= end ? 0 : at + by) : (at <= 0 ? end : at - by);
        show();
        return;
      }
      var i = Math.max(0, Math.min(n - 1, now() + way * shown()));
      row.scrollTo({ left: cards[i].offsetLeft - cards[0].offsetLeft, behavior: still.matches ? "auto" : "smooth" });
    }
    buttons[0].addEventListener("click", function () { turn(-1); });
    buttons[1].addEventListener("click", function () { turn(1); });
    if (wrap) {
      row.classList.add("is-turned");              // the style sheet showed the first three till now
      changed(phone, show);
      changed(tablet, show);
      show();
      nav.hidden = n <= 1;
    } else {
      row.addEventListener("scroll", mark, { passive: true });
      if (window.ResizeObserver) new ResizeObserver(mark).observe(row);
      mark();
    }
  }

  // ---- the author's address ---------------------------------------------------
  function mail(link) {
    var address = link.getAttribute("data-mail"), said = link.parentElement.querySelector("[role=status]");
    var button = document.createElement("button"), words = link.querySelector("span"), back = null;
    button.type = "button"; button.className = link.className;
    while (link.firstChild) button.appendChild(link.firstChild);
    link.replaceWith(button);
    function select() {                            // copying blocked: leave it selected, to copy by hand
      var range = document.createRange(), sel = window.getSelection();
      range.selectNodeContents(words);
      sel.removeAllRanges(); sel.addRange(range);
    }
    button.addEventListener("click", function () {
      clearTimeout(back);
      words.textContent = address;
      if (!navigator.clipboard) { select(); return; }
      navigator.clipboard.writeText(address).then(function () {
        words.textContent = "Copied";
        said.textContent = "Address copied: " + address;
        back = setTimeout(function () { words.textContent = address; said.textContent = ""; }, 2500);
      }, select);
    });
  }

  // The style sheet's scroll-padding already keeps a target clear of the bar,
  // and Quarto then steps back by the bar's height again: put it right after.
  window.addEventListener("hashchange", function () {
    var target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (target) setTimeout(function () { target.scrollIntoView(); }, 0);
  });

  document.addEventListener("DOMContentLoaded", function () {
    dress(document);
    if (document.fonts) document.fonts.ready.then(function () { each(document.querySelectorAll("[data-fit]"), fit); });
    each(document.querySelectorAll("[data-turn]"), turner);
    each(document.querySelectorAll("[data-mail]"), mail);
  });
})();
