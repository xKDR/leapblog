// The home page's two sets of arrows. Without this script the first three
// authors show, Latest Articles scrolls by hand, and no arrow buttons appear.
//
// Authors: three cards at a time, two on a tablet, one on a phone, going round
// at both ends. Latest Articles (phone only): the arrows move the row by one
// card, and fade at its two ends.
document.addEventListener("DOMContentLoaded", function () {
  var phone = window.matchMedia("(max-width: 575.98px)");
  var tablet = window.matchMedia("(max-width: 991.98px)");
  function changed(query, then) {
    if (query.addEventListener) query.addEventListener("change", then);
    else query.addListener(then);
  }

  function authors() {
    var section = document.querySelector(".leap-home-authors");
    var nav = section && section.querySelector(".leap-slide-nav");
    if (!nav) return;
    var cards = section.querySelectorAll(".leap-writer");
    var where = nav.querySelector(".leap-slide-where");
    var buttons = nav.querySelectorAll("button");
    var at = 0;

    function per() { return phone.matches ? 1 : tablet.matches ? 2 : 3; }
    function show() {
      var n = cards.length, step = per();
      at -= at % step;
      var last = Math.min(at + step, n);
      Array.prototype.forEach.call(cards, function (card, i) { card.hidden = i < at || i >= last; });
      var text = (at + 1 < last ? at + 1 + " to " : "") + last + " of " + n;
      if (where.textContent !== text) where.textContent = text;
    }
    function turn(way) {
      var step = per(), end = Math.floor((cards.length - 1) / step) * step;
      at = way > 0 ? (at >= end ? 0 : at + step) : (at <= 0 ? end : at - step);
      show();
    }
    buttons[0].addEventListener("click", function () { turn(-1); });
    buttons[1].addEventListener("click", function () { turn(1); });
    changed(phone, show);
    changed(tablet, show);
    show();
    nav.hidden = false;
  }

  function latest() {
    var nav = document.querySelector(".leap-slide-latest");
    var row = document.querySelector("#listing-latest-articles .leap-card-grid");
    if (!nav || !row) return;
    var buttons = nav.querySelectorAll("button");
    var still = window.matchMedia("(prefers-reduced-motion: reduce)");

    function cards() {
      return Array.prototype.filter.call(row.children, function (c) { return c.offsetParent !== null; });
    }
    // which card the row stands at; the last one once the row is at its end
    function now() {
      var list = cards();
      if (list.length < 2) return 0;
      var step = list[1].offsetLeft - list[0].offsetLeft;
      var end = row.scrollWidth - row.clientWidth;
      if (row.scrollLeft >= end - 4) return list.length - 1;
      return Math.min(list.length - 2, Math.round(row.scrollLeft / step));
    }
    function mark() {
      var i = now();
      buttons[0].setAttribute("aria-disabled", String(i === 0));
      buttons[1].setAttribute("aria-disabled", String(i === cards().length - 1));
    }
    function go(way) {
      var list = cards();
      var i = Math.max(0, Math.min(list.length - 1, now() + way));
      row.scrollTo({ left: list[i].offsetLeft - list[0].offsetLeft, behavior: still.matches ? "auto" : "smooth" });
    }
    function set() {
      // a region of its own, reached by keyboard, only while it is a row to swipe
      if (phone.matches) {
        row.setAttribute("role", "region");
        row.setAttribute("aria-label", "Latest articles, slides sideways");
        row.setAttribute("tabindex", "0");
        mark();
      } else {
        ["role", "aria-label", "tabindex"].forEach(function (a) { row.removeAttribute(a); });
      }
    }
    buttons[0].addEventListener("click", function () { go(-1); });
    buttons[1].addEventListener("click", function () { go(1); });
    row.addEventListener("scroll", function () { if (phone.matches) mark(); }, { passive: true });
    window.addEventListener("resize", function () { if (phone.matches) mark(); });
    changed(phone, set);
    nav.hidden = false;
    set();
  }

  authors();
  latest();
});
