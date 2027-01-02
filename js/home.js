// The home page: the lead that moves by itself, and "Shuffle". Without this
// script the newest article shows (the others are a swipe away) and there is no
// Shuffle button. Cards, titles and arrows are js/cards.js.
document.addEventListener("DOMContentLoaded", function () {
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  // ---- the lead ---------------------------------------------------------------
  // On every ten seconds, but only while it is seen, not pointed at and not
  // being used from the keyboard. A reader who moves it takes it over.
  (function () {
    var lead = document.querySelector(".leap-lead");
    var row = lead && lead.querySelector(".leap-slides");
    var pause = lead && lead.querySelector(".leap-pause");
    if (!pause) return;
    var slides = row.children, n = slides.length;
    if (n < 2) return;
    var path = pause.querySelector("path");
    var off = still.matches, over = false, inside = false, byHand = false, waited = 0, at = 0;

    function mark() {
      path.setAttribute("d", off ? "M6 3.5v11l8.5-5.5z" : "M6.5 4v10M11.5 4v10");
      pause.setAttribute("aria-label", off ? "Start moving by itself" : "Pause");
    }
    // the slides out of view are not to be tabbed into or read
    function only(i) {
      at = i;
      each(slides, function (s, k) {
        if (k === i) s.removeAttribute("aria-hidden"); else s.setAttribute("aria-hidden", "true");
        each(s.querySelectorAll("a"), function (a) { if (k === i) a.removeAttribute("tabindex"); else a.tabIndex = -1; });
      });
    }
    function to(i) {
      var next = (i + n) % n;
      byHand = false; waited = 0;
      row.scrollTo({ left: next * row.clientWidth, behavior: next === 0 || still.matches ? "auto" : "smooth" });
    }
    row.addEventListener("scroll", function () {
      var i = Math.max(0, Math.min(n - 1, Math.round(row.scrollLeft / row.clientWidth)));
      if (i === at) return;
      only(i);
      waited = 0;
      if (byHand) { off = true; mark(); }
    }, { passive: true });
    // a swipe, a sideways wheel or a drag takes it over; our own scrolling does not
    row.addEventListener("pointerdown", function () { byHand = true; });
    row.addEventListener("touchstart", function () { byHand = true; }, { passive: true });
    row.addEventListener("wheel", function (e) { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) byHand = true; }, { passive: true });
    row.addEventListener("keydown", function (e) {
      if (e.target !== row || (e.key !== "ArrowLeft" && e.key !== "ArrowRight")) return;
      e.preventDefault();
      off = true; mark();
      to(at + (e.key === "ArrowRight" ? 1 : -1));
    });
    lead.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") over = true; });
    lead.addEventListener("pointerleave", function () { over = false; });
    lead.addEventListener("focusin", function (e) { inside = e.target !== pause && e.target.matches(":focus-visible"); });
    lead.addEventListener("focusout", function () { inside = false; });
    pause.addEventListener("click", function () { off = !off; waited = 0; mark(); });
    window.addEventListener("resize", function () { row.scrollLeft = at * row.clientWidth; });
    still.addEventListener && still.addEventListener("change", function () { if (still.matches) { off = true; mark(); } });
    setInterval(function () {
      var r = lead.getBoundingClientRect();
      var seen = r.bottom > 200 && r.top < window.innerHeight - 200;
      if (off || over || inside || document.hidden || !seen) return;
      if (++waited >= 10) to(at + 1);
    }, 1000);
    only(0);
    mark();
    pause.hidden = false;
  })();

  // ---- Shuffle ----------------------------------------------------------------
  // Deals from a pile written when the site was built, fetched only when the
  // section comes near. Nothing comes round again until the pile has been seen.
  (function () {
    var section = document.querySelector(".leap-more");
    var button = section && section.querySelector(".leap-shuffle");
    var grid = section && section.querySelector(".leap-mix");
    if (!button) return;
    var status = section.querySelector("[data-mix-say]");
    var all = null, piles = {}, upNext = null, busy = false, height = 0;

    // the large card takes its picture, the other four do not
    function deal(name, from, n, skip) {
      var pile = (piles[name] || []).filter(function (d) { return skip.indexOf(d) === -1; });
      if (pile.length < n) {
        pile = from.filter(function (d) { return skip.indexOf(d) === -1; });
        for (var i = pile.length - 1; i > 0; i--) {
          var j = Math.floor(Math.random() * (i + 1)), t = pile[i];
          pile[i] = pile[j]; pile[j] = t;
        }
      }
      return (piles[name] = pile);
    }
    function showing() {
      return Array.prototype.map.call(grid.querySelectorAll("h3 a"), function (a) { return a.getAttribute("href"); });
    }
    function pickNext() {                          // fetched ahead of the press
      if (upNext) return;
      var on = showing();
      var with_ = all.filter(function (d) { return d.image && on.indexOf(d.url) === -1; });
      upNext = deal("big", with_, 1, [])[0];
      if (upNext) new Image().src = upNext.image;
    }
    function links(host, list, between) {
      host.textContent = "";
      list.forEach(function (x, i) {
        var a = document.createElement("a");
        a.textContent = x[0];
        if (x[1]) a.href = x[1];
        if (i && between) host.appendChild(document.createTextNode(i === list.length - 1 ? " and " : ", "));
        host.appendChild(x[1] ? a : document.createTextNode(x[0]));
      });
    }
    function fill(card, d) {
      var title = card.querySelector("h3 a");
      title.textContent = d.title;
      title.href = d.url;
      title.removeAttribute("data-full");
      card.querySelector(".leap-date").textContent = d.date;
      var who = card.querySelector(".leap-who"), strip = card.querySelector(".leap-strip"), say = card.querySelector(".leap-say");
      if (who) links(who, d.by, true);
      if (strip) {                                 // a card dealt no topics has no strip
        links(strip, d.topics, false); strip.scrollLeft = 0;
        (strip.parentElement.classList.contains("leap-tile-foot") ? strip.parentElement : strip).hidden = !d.topics.length;
      }
      if (say) say.textContent = d.say;
    }
    function picture(card, d) {
      var link = card.querySelector(".leap-tile-pic");
      if (!link) return;
      var box = link.firstElementChild, img = box.querySelector ? box.querySelector("img") || box : box;
      link.href = d.url;
      if (box !== img) box.style.removeProperty("--paper");
      img.removeAttribute("srcset");
      img.removeAttribute("sizes");
      img.loading = "eager";
      img.setAttribute("src", d.image);
      window.leapCards.picture(img);
    }
    function put() {
      var on = showing();
      var big = upNext; upNext = null;
      // neither the large card's own article nor one already showing
      var pile = deal("small", all, 24, all.filter(function (d) { return d === big || on.indexOf(d.url) !== -1; }));
      var cards = grid.children, best = null, k, hand, tall;
      function lay(list) {
        list.forEach(function (d, i) { fill(cards[i], d); });
        each(grid.querySelectorAll("[data-fit]"), window.leapCards.fit);
      }
      // try a few hands and keep the first that fits, so the page below stays put
      for (k = 0; k < 6; k++) {
        hand = pile.slice(k * 4, k * 4 + 4);
        if (hand.length < cards.length - 1) break;
        lay([big].concat(hand));
        tall = grid.scrollHeight;
        if (!best || tall < best.tall) best = { tall: tall, hand: hand };
        if (tall <= height + 1) break;
      }
      var now = [big].concat(best ? best.hand : pile.slice(0, cards.length - 1));
      lay(now);
      for (k in piles) piles[k] = piles[k].filter(function (d) { return now.indexOf(d) === -1; });
      // none fitted: keep the taller height, so the page does not jump back later
      if (grid.scrollHeight > height) { height = grid.scrollHeight; grid.style.minHeight = height + "px"; }
      picture(cards[0], big);
      pickNext();
      grid.classList.remove("is-turning");
      busy = false;
      status.textContent = "Five new articles: " + now.map(function (d) { return d.title; }).join(". ");
    }
    function shuffle() {
      if (busy || !all) return;
      busy = true;
      if (!height) { height = grid.offsetHeight; grid.style.minHeight = height + "px"; }
      pickNext();
      if (!upNext) { busy = false; return; }
      if (still.matches) { put(); return; }
      grid.classList.add("is-turning");
      setTimeout(put, 150);
    }
    function load() {
      fetch(grid.getAttribute("data-pile"))
        .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (list) {
          if (list.length < 10) return;
          all = list;
          pickNext();
          button.hidden = false;
        })
        .catch(function () { /* no pile, no button: the five stay */ });
    }
    button.addEventListener("click", shuffle);
    window.addEventListener("resize", function () { height = 0; grid.style.minHeight = ""; });
    if (!window.IntersectionObserver) { load(); return; }
    var near = new IntersectionObserver(function (seen) {
      if (seen.some(function (x) { return x.isIntersecting; })) { near.disconnect(); load(); }
    }, { rootMargin: "600px" });
    near.observe(section);
  })();
});
