// Article table of contents — Figma "Leap Website", node 2096:316.
//
// A bordered "ON THIS PAGE" box in a 333px column to the left of the article
// body. Each section (h2) is a row; the section being read opens to show its
// sub-points (h3), and the point being read is highlighted in peach with a
// short peach marker on the rule beside it.
//
// It is our own component because Quarto's margin TOC collapses whenever a
// full-bleed element (our split article header) occupies the margin column.
//
// Wide screens (>= 1280px, see .leap-rail in theme/leap.scss): a rail in the
// left column. It holds a tall card (the article's square picture, its title,
// share boxes) over the contents box, with "Back to top" under both. The
// contents starts level with the text. The rail moves with the reader: going
// down it travels up until its foot is in view, going up it comes back until
// its head is, and it never goes past the end of the article.
//
// Narrower screens: a "Contents" bar above the text that stays at the top of
// the window, with a yellow line for how far along; tapped, the list of parts
// drops down over the text. While js/reading-bar.js has the top of the window
// it offers the same list, and this bar is hidden.
document.addEventListener("DOMContentLoaded", function () {
  var content = document.querySelector("main.content");
  var header = document.querySelector(".leap-article-header");
  if (!content || !header) return;

  // ---- collect the outline ------------------------------------------------
  // Quarto puts the anchor id on the wrapping <section>, not the heading
  var sections = [];          // [{ id, text, el, subs: [{ id, text, el }] }]
  Array.prototype.forEach.call(content.querySelectorAll("h2, h3"), function (h) {
    if (h.closest(".leap-figure, #quarto-appendix, .leap-toc, .leap-toc-mobile")) return;
    var sec = h.closest("section");
    var id = h.id || (sec ? sec.id : "");
    if (!id || !h.textContent.trim()) return;    // an empty heading gets no row
    var entry = { id: id, text: h.textContent.trim(), el: h, subs: [] };
    if (h.tagName === "H2") sections.push(entry);
    else if (sections.length) sections[sections.length - 1].subs.push(entry);
  });
  // The references are the last thing in the text (js/article-cite.js moves
  // whatever follows them): list them last
  var REFS = /^(selected )?(references?|bibliography|sources)\s*:?$/i;
  var refsAt = -1;
  sections.forEach(function (s, i) { if (REFS.test(s.text)) refsAt = i; });
  var refs = refsAt > -1 ? sections.splice(refsAt, 1)[0] : null;

  // Text before the first heading gets the design's "Introduction" row
  var lead = null;
  for (var n = header.nextElementSibling; n; n = n.nextElementSibling) {
    if (n.tagName === "SECTION" || /^H[23]$/.test(n.tagName)) break;
    if (n.tagName === "P" && n.textContent.trim()) { lead = n; break; }
  }
  // ...unless the first heading says "Introduction" itself: one row of that
  // name is enough, and the card's "Back to top" still reaches the lead
  var named = sections.length && /^([\divx]+[.)]\s*)?introduction\b/i.test(sections[0].text);
  if (lead && !named) {
    if (!lead.id) lead.id = "introduction";
    // an article with no headings of its own is one row
    sections.unshift({ id: lead.id, text: sections.length ? "Introduction" : "Article", el: lead, subs: [] });
  }

  // Two rows are the same on every article, whatever else it has: "Abstract"
  // first, and "Citation" last, where the citation boxes stand
  var gist = header.querySelector(".leap-gist");
  if (gist) {
    if (!gist.id) gist.id = document.getElementById("abstract") ? "article-abstract" : "abstract";
    sections.unshift({ id: gist.id, text: "Abstract", el: gist, subs: [], outside: true });
  }
  if (refs) sections.push(refs);
  if (document.getElementById("quarto-citation") || document.getElementById("cite-this-article")) {
    // js/article-cite.js makes the box, and may not have run yet
    var citeBox = function () { return document.getElementById("cite-this-article"); };
    sections.push({ id: "cite-this-article", text: "Citation", subs: [], outside: true, el: {
      getBoundingClientRect: function () {
        var box = citeBox();
        return box ? box.getBoundingClientRect() : { top: Infinity };
      } } });
  }
  var hasToc = sections.length > 0;
  window.leapToc = { sections: sections };     // for js/reading-bar.js

  // ---- build --------------------------------------------------------------
  function buildList() {
    var ul = document.createElement("ul");
    ul.className = "leap-toc-list";
    sections.forEach(function (s) {
      var li = document.createElement("li");
      li.className = "leap-toc-item";
      li.dataset.target = s.id;
      var a = document.createElement("a");
      a.className = "leap-toc-link";
      a.href = "#" + s.id;
      a.textContent = s.text;
      li.appendChild(a);
      if (s.subs.length) {
        li.classList.add("has-sub");
        var sub = document.createElement("ul");
        sub.className = "leap-toc-sub";
        s.subs.forEach(function (p) {
          var sli = document.createElement("li");
          var sa = document.createElement("a");
          sa.className = "leap-toc-sublink";
          sa.href = "#" + p.id;
          sa.dataset.target = p.id;
          sa.textContent = p.text;
          sli.appendChild(sa);
          sub.appendChild(sli);
        });
        li.appendChild(sub);
      }
      ul.appendChild(li);
    });
    return ul;
  }

  // Wide screens: the rail beside the body
  var rail = document.createElement("aside");
  rail.className = "leap-rail";

  // the card: picture and title over a row of share boxes; "Back to top"
  // stands by itself under the contents.
  // It is not one link any more, because links cannot sit inside a link: the
  // picture with the title, and the words "Back to top", each go to the top.
  var card = document.createElement("div");
  card.className = "leap-rail-card";
  var pic = header.querySelector(".leap-article-header-media img");
  var box = header.querySelector(".leap-thumb");
  var title = header.querySelector("h1.title");
  var name = title ? title.textContent.trim() : document.title;

  function toTop(link) {
    link.href = "#title-block-header";
    link.addEventListener("click", function (e) {
      e.preventDefault();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
  var head = document.createElement("a");
  head.className = "leap-rail-head";
  head.setAttribute("aria-label", "Back to the top of: " + name);
  toTop(head);
  var thumb = document.createElement("span");
  thumb.className = "leap-rail-thumb";
  if (box) {
    thumb.classList.add("leap-thumb");      // square, under the same linen as elsewhere
    thumb.style.setProperty("--paper", box.style.getPropertyValue("--paper"));
  }
  if (pic) {
    var im = document.createElement("img");
    im.alt = ""; im.decoding = "async";
    var use = function () { im.src = pic.currentSrc || pic.src; };
    if (pic.complete) use(); else pic.addEventListener("load", use);
    thumb.appendChild(im);
  }
  var t = document.createElement("span"); t.className = "leap-rail-title"; t.textContent = name;
  head.appendChild(thumb); head.appendChild(t);

  // the page's published address, as js/highlight-share.js finds it
  var canon = document.querySelector('link[rel="canonical"]');
  var url = (canon && canon.href) || location.href.split(/[?#]/)[0];
  function icon(name) { return '<i class="bi bi-' + name + '" aria-hidden="true"></i>'; }
  var shares = document.createElement("div");
  shares.className = "leap-rail-shares";
  [["twitter-x", "Share on X", "https://x.com/intent/post?text=" + encodeURIComponent(name) +
                               "&url=" + encodeURIComponent(url)],
   ["linkedin", "Share on LinkedIn", "https://www.linkedin.com/sharing/share-offsite/?url=" + encodeURIComponent(url)],
   ["whatsapp", "Share on WhatsApp", "https://wa.me/?text=" + encodeURIComponent(name + " " + url)]
  ].forEach(function (s) {
    var a = document.createElement("a");
    a.className = "leap-rail-share";
    a.href = s[2];
    a.target = "_blank"; a.rel = "noopener noreferrer";   // opens beside the article
    a.setAttribute("aria-label", s[1]);
    a.title = s[1];
    a.innerHTML = icon(s[0]);
    shares.appendChild(a);
  });

  var copyBtn = document.createElement("button");
  copyBtn.type = "button";
  copyBtn.className = "leap-rail-share";
  copyBtn.setAttribute("aria-label", "Copy link");
  copyBtn.title = "Copy link";
  copyBtn.innerHTML = icon("link-45deg");
  var said = document.createElement("span");
  said.className = "visually-hidden";
  said.setAttribute("aria-live", "polite");
  function copy(text) {
    function old() {                       // no clipboard API, or it refused
      var box = document.createElement("textarea");
      box.value = text; box.setAttribute("readonly", "");
      box.style.position = "fixed"; box.style.opacity = "0";
      document.body.appendChild(box);
      box.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      box.remove();
      copyBtn.focus({ preventScroll: true });
      return ok ? Promise.resolve() : Promise.reject(new Error("copy failed"));
    }
    return navigator.clipboard && navigator.clipboard.writeText
      ? navigator.clipboard.writeText(text).catch(old) : old();
  }
  var copyTimer = null;
  copyBtn.addEventListener("click", function () {
    copy(url).then(function () {
      copyBtn.innerHTML = icon("check2");
      said.textContent = "Link copied";
      clearTimeout(copyTimer);
      copyTimer = setTimeout(function () {
        copyBtn.innerHTML = icon("link-45deg");
        said.textContent = "";
      }, 1600);
    }, function () { window.prompt("Copy this link", url); });
  });
  shares.appendChild(copyBtn);

  var up = document.createElement("a");
  up.className = "leap-rail-up";
  up.textContent = "Back to top";
  toTop(up);
  var row = document.createElement("div");
  row.className = "leap-rail-row";
  row.appendChild(shares);
  card.appendChild(head); card.appendChild(row); card.appendChild(said);
  rail.appendChild(card);

  var toc = null;
  if (hasToc) {
    toc = document.createElement("nav");
    toc.className = "leap-toc";
    toc.setAttribute("aria-label", "On this page");
    toc.innerHTML = '<p class="leap-toc-title">On this page</p>';
    toc.appendChild(buildList());
    rail.appendChild(toc);
    document.body.classList.add("leap-has-toc");
  }
  rail.appendChild(up);          // plain words under the contents, outside both boxes
  // before the text, so that the keyboard meets the contents before the article
  content.parentElement.insertBefore(rail, content);

  // ---- the bar (narrower screens) -----------------------------------------
  var bar = null, barButton, barDone, barList;
  if (hasToc) {
    bar = document.createElement("nav");
    bar.className = "leap-bar";
    bar.setAttribute("aria-label", "Contents");
    bar.innerHTML =
      '<div class="leap-bar-box">' +
      '<button type="button" class="leap-bar-button" aria-expanded="false" aria-controls="leap-bar-list">' +
      '<span class="leap-bar-name">Contents</span>' +
      '<svg aria-hidden="true" width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M1 1l5 5 5-5"/></svg>' +
      '</button><div class="leap-bar-track" aria-hidden="true"><div class="leap-bar-done"></div></div></div>';
    barButton = bar.querySelector("button");
    barDone = bar.querySelector(".leap-bar-done");
    barList = buildList();
    barList.id = "leap-bar-list";
    barList.hidden = true;
    bar.firstChild.appendChild(barList);
    header.insertAdjacentElement("afterend", bar);

    barButton.addEventListener("click", function () { shut(!barList.hidden); });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || barList.hidden) return;
      shut(true);
      barButton.focus({ preventScroll: true });
    });
    // a tap or a click anywhere else, or the keyboard moving on, closes it
    document.addEventListener("click", function (e) {
      if (!barList.hidden && !bar.contains(e.target)) shut(true);
    });
    bar.addEventListener("focusout", function (e) {
      if (e.relatedTarget && !bar.contains(e.relatedTarget)) shut(true);
    });
  }
  function shut(yes) {
    barList.hidden = yes;
    barButton.setAttribute("aria-expanded", yes ? "false" : "true");
    if (!yes) fit();
  }
  // the list is never taller than the room under the bar
  function fit() {
    var top = barList.getBoundingClientRect().top;
    barList.style.maxHeight = Math.max(176, window.innerHeight - top - 12) + "px";
  }

  // ---- the site's own header ----------------------------------------------
  // Quarto slides it away on the way down and back on the way up (headroom);
  // the bar keeps just under it
  var masthead = document.getElementById("quarto-header");
  function mastheadHeight() { return masthead ? masthead.offsetHeight : 0; }
  function underMasthead() {
    if (bar) bar.style.top = (masthead && !masthead.classList.contains("headroom--unpinned") ? mastheadHeight() : 0) + "px";
  }
  if (masthead && window.MutationObserver) {
    new MutationObserver(underMasthead).observe(masthead, { attributes: true, attributeFilter: ["class"] });
  }

  // ---- going to a part ----------------------------------------------------
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");
  function go(id, fromReading) {
    var target = document.getElementById(id);
    if (!target) return false;
    var at = target.getBoundingClientRect().top;
    // the top bar (or the reading bar in its place) stands over the top
    var clear = mastheadHeight();
    if (bar && getComputedStyle(bar).display !== "none" && !fromReading) {
      // below the bar's own place in the page, the bar will be standing over it
      if (target.compareDocumentPosition(bar) & Node.DOCUMENT_POSITION_PRECEDING)
        clear += barButton.parentElement.offsetHeight + 8 + 24;
      else clear += 16;
    } else clear = fromReading && window.innerWidth < 1280 ? clear + 24 : 96;
    if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
    target.classList.add("leap-arrived");
    target.focus({ preventScroll: true });       // the keyboard goes on from there
    window.scrollTo({ top: Math.max(0, at + window.scrollY - clear),
                      behavior: still.matches ? "instant" : "smooth" });
    return true;
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".leap-toc-list a, .leap-reading-list a");
    if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var id = a.getAttribute("href").slice(1);
    if (bar && bar.contains(a)) shut(true);
    // js/article-cite.js has by now opened a folded list that was asked for
    if (!go(id, !!a.closest(".leap-reading-list"))) return;
    e.preventDefault();
    history.pushState(null, "", "#" + id);
  });

  // ---- place the rail (wide screens) --------------------------------------
  // It is position:fixed and steered from here. It moves with the page until
  // the end of it that the reader is moving towards is in view, and then rests.
  //   PIN   where its head rests: clear of the header when that slides back
  //   LEAD  the contents starts this far under the article header
  var PIN = 96, LEAD = 46, GAP = 24;
  var held = PIN, lastY = window.scrollY;
  function shown(el) { return getComputedStyle(el).display !== "none"; }
  function startTop() {
    var headBottom = header.getBoundingClientRect().bottom;
    return toc ? headBottom + LEAD - toc.offsetTop : PIN;
  }
  function place() {
    var y = window.scrollY, moved = y - lastY;
    lastY = y;
    if (!shown(rail)) return;
    var high = rail.offsetHeight;
    var floor = Math.min(PIN, window.innerHeight - GAP - high);   // its foot in view
    if (moved > 0) held = held > floor ? Math.max(floor, held - moved) : Math.min(floor, held + moved);
    else if (moved < 0) held = Math.min(PIN, held - moved);
    var end = content.getBoundingClientRect().bottom - GAP;
    // never above its first place, level with the text; never past the article
    var top = Math.min(Math.max(held, startTop()), end - high);
    rail.style.top = Math.round(top) + "px";
    // the card shows once the header is above it
    var on = header.getBoundingClientRect().bottom <= Math.max(top, 0);
    card.classList.toggle("is-on", on);
    up.classList.toggle("is-on", on);
  }
  // A fixed rail is not scrolled into view by the browser: bring a row the
  // keyboard has reached into the window
  rail.addEventListener("focusin", function (e) {
    var r = e.target.getBoundingClientRect(), top = rail.getBoundingClientRect().top;
    var over = r.bottom - (window.innerHeight - GAP), under = 72 - r.top;
    if (over > 0) {
      var want = top - over, start = startTop();
      if (want < start) window.scrollBy({ top: start - want, behavior: "instant" });
      held = want;
    } else if (under > 0) held = top + under;
    place();
  });

  // ---- highlight where the reader is --------------------------------------
  var LINE = 200;   // a heading counts as "reached" once it passes this line
  var lastKey = null;
  function spy() {
    place();
    if (!toc) return;
    var line = LINE, onBar = bar && shown(bar);
    if (onBar) line = Math.min(180, bar.firstChild.getBoundingClientRect().bottom + 32);
    var sec = sections[0], sub = null;
    sections.forEach(function (s) {
      if (s.el.getBoundingClientRect().top < line) sec = s;
    });
    sec.subs.forEach(function (p) {
      if (p.el.getBoundingClientRect().top < line) sub = p;
    });
    if (onBar) progress(line);
    var key = sec.id + "|" + (sub ? sub.id : "");
    if (key === lastKey) return;
    lastKey = key;
    [toc, bar].forEach(function (root) {
      if (!root) return;
      Array.prototype.forEach.call(root.querySelectorAll(".leap-toc-item"), function (li) {
        var on = li.dataset.target === sec.id;
        li.classList.toggle("is-open", on);
        // the section title itself is highlighted only until one of its
        // sub-points takes over
        li.classList.toggle("is-active", on && !sub);
        var link = li.querySelector(".leap-toc-link");
        if (on && !sub) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
        Array.prototype.forEach.call(li.querySelectorAll(".leap-toc-sublink"), function (a) {
          var hit = on && sub && a.dataset.target === sub.id;
          a.classList.toggle("is-active", !!hit);
          if (hit) a.setAttribute("aria-current", "location");
          else a.removeAttribute("aria-current");
        });
      });
    });
    place();          // the box changes height when a section opens
  }
  // how far through the text, as a share of the bar's width
  function progress(line) {
    var first = bar.nextElementSibling || content;
    var from = first.getBoundingClientRect().top, end = content.getBoundingClientRect().bottom;
    var all = end - from - (window.innerHeight - line);
    var done = all > 0 ? (line - from) / all : 0;
    barDone.style.width = Math.round(Math.max(0.01, Math.min(1, done)) * 100) + "%";
  }
  document.addEventListener("scroll", spy, { passive: true });
  window.addEventListener("resize", function () {
    lastKey = null; underMasthead(); spy();
    if (bar && !barList.hidden) fit();
  });
  // heartbeat fallback: scroll events are suppressed in some embedded /
  // virtualised contexts; a twice-a-second geometry check costs nothing
  setInterval(spy, 500);
  underMasthead();
  spy();
  // a title can take a line more or less once its face has arrived
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () {
    lastKey = null; spy();
  });
});
