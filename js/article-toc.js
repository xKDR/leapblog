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
// contents starts level
// with the text, follows the reader down the page, comes to rest a fixed
// distance below the top of the window, and stops at the end of the
// article. The card appears once the article's own header has scrolled
// away, so the picture stays with the reader. Every article has the
// contents: "Abstract" and "Cite this article" are always in it.
// Narrower screens: the contents box, collapsed into a disclosure above the body.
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
  // Whatever an article has after its references is moved above them on the
  // page (js/article-cite.js): list the sections in the order the reader
  // meets them, the references last
  var refsAt = -1;
  sections.forEach(function (s, i) {
    if (/^(selected )?(references?|bibliography)\s*:?$/i.test(s.text)) refsAt = i;
  });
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
  // first, and "Cite this article" where its box stands, before the references
  var gist = header.querySelector(".leap-gist");
  if (gist) {
    if (!gist.id) gist.id = document.getElementById("abstract") ? "article-abstract" : "abstract";
    sections.unshift({ id: gist.id, text: "Abstract", el: gist, subs: [] });
  }
  if (document.getElementById("quarto-citation") || document.getElementById("cite-this-article")) {
    sections.push({ id: "cite-this-article", text: "Cite this article", subs: [], el: {
      // js/article-cite.js makes the box, and may not have run yet
      getBoundingClientRect: function () {
        var box = document.getElementById("cite-this-article");
        return box ? box.getBoundingClientRect() : { top: Infinity };
      } } });
  }
  if (refs) sections.push(refs);
  var hasToc = sections.length > 0;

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

  var toc = null, disc = null, view = null, list = null;
  if (hasToc) {
    toc = document.createElement("nav");
    toc.className = "leap-toc";
    toc.setAttribute("aria-label", "On this page");
    toc.innerHTML = '<p class="leap-toc-title">On this page</p>';
    // the heading stays; the list under it scrolls, between two fades
    view = document.createElement("div");
    view.className = "leap-toc-view";
    list = document.createElement("div");
    list.className = "leap-toc-scroll";
    list.appendChild(buildList());
    view.appendChild(list);
    toc.appendChild(view);
    rail.appendChild(toc);
    list.addEventListener("scroll", function () { turned(); }, { passive: true });
    document.body.classList.add("leap-has-toc");

    // Narrower screens: the same box as a disclosure above the body, behind
    // a CONTENTS button (Figma mobile 2096:748)
    disc = document.createElement("details");
    disc.className = "leap-toc-mobile";
    disc.innerHTML = '<summary class="leap-toc-title">Contents</summary>';
    disc.appendChild(buildList());
    header.insertAdjacentElement("afterend", disc);
    disc.addEventListener("click", function (e) {
      if (e.target.closest("a")) disc.open = false;   // jump, then fold away
    });
  }
  rail.appendChild(up);          // plain words under the contents, outside both boxes
  document.body.appendChild(rail);

  // ---- place the rail (wide screens) --------------------------------------
  // It is position:fixed and steered from here, which behaves like `sticky`
  // without needing a wrapper element inside Quarto's page grid.
  //   PIN   where the rail rests: clear of the top bar when it slides back
  //         in (64px), so the rail never moves when the bar comes and goes
  //   LEAD  the contents starts this far under the header, level with the text
  var PIN = 96, LEAD = 48, GAP = 24, STRIP = 17;    // STRIP: theme's "more below" line
  var lastRoom = 0;
  function place() {
    if (getComputedStyle(rail).display === "none") return;
    var headBottom = header.getBoundingClientRect().bottom;
    // the card's place is above the contents; until the header has gone it
    // is empty, and lies over the foot of the header
    var top = toc ? Math.max(PIN, headBottom + LEAD - toc.offsetTop) : PIN;
    // the room is from where the rail stands now: lower than PIN while the
    // header is still in the window
    // header is still in the window; the contents always keeps a few rows
    var room = Math.max(toc ? toc.offsetTop + 170 : 200, window.innerHeight - Math.max(PIN, top) - GAP);
    rail.style.maxHeight = room + "px";
    if (toc) size(lastRoom = room);
    var end = content.getBoundingClientRect().bottom - GAP;
    top = Math.min(top, end - rail.offsetHeight);
    rail.style.top = Math.round(top) + "px";
    // the card shows once the header is above it, and goes when the article ends
    var on = headBottom < top && end - top > card.offsetHeight + GAP;
    card.classList.toggle("is-on", on);
    up.classList.toggle("is-on", on);
  }

  // ---- a contents box too tall for the window -----------------------------
  // where each shown row of the list starts and ends, from the top of the list
  function rows() {
    var zero = list.getBoundingClientRect().top - list.scrollTop, out = [];
    list.querySelectorAll(".leap-toc-link, .leap-toc-sub li").forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.height) out.push({ el: el, top: r.top - zero, end: r.bottom - zero });
    });
    if (out.length) out[0].top = 0;
    return out;
  }
  // how much of the list shows when it starts at `top`: down to the foot of
  // the last row that fits whole
  function cutAt(all, top, most) {
    var end = 0;
    all.forEach(function (r) { if (r.end - top <= most + 0.5) end = r.end; });
    return end > top ? end - top : most;
  }
  // the first row to start from that already reaches the end of the list
  function lastStart(all, most) {
    var foot = all[all.length - 1].end;
    for (var i = 0; i < all.length; i++) if (foot - all[i].top <= most + 0.5) return all[i].top;
    return all[all.length - 1].top;
  }
  function nearest(all, y) {
    return all.reduce(function (best, r) {
      return Math.abs(r.top - y) < Math.abs(best - y) ? r.top : best;
    }, 0);
  }

  // The list scrolls, and always rests with a whole row at its head and a
  // whole row at its foot: whatever changes (a section opening, the window,
  // the reader's own scrolling), both are worked out again from the row it
  // starts at. A list that scrolls has a strip under it for the chevron, so
  // that nothing is drawn over a row.
  var from = 0;            // where the row at the head of the list starts
  var most = 0;            // the room the list has
  var turning = null;      // set while the reader is scrolling the list
  function size(room) {
    if (turning) return;                // not under the reader's fingers
    // everything in the rail that is not the list: the card, the gap, the heading
    var gap = parseFloat(getComputedStyle(rail).rowGap) || 0;
    var rest = card.offsetHeight + gap + toc.offsetHeight - view.offsetHeight +
               gap + up.offsetHeight;
    var long = list.scrollHeight > room - rest + 0.5, cut = "";
    view.classList.toggle("is-long", long);
    var all = rows();
    if (long && all.length) {
      most = room - rest - (view.offsetHeight - list.offsetHeight);          // the strip
      from = Math.min(nearest(all, from), lastStart(all, most));
      cut = cutAt(all, from, most) + "px";
    } else from = 0;
    if (list.style.maxHeight !== cut) list.style.maxHeight = cut;
    if (Math.abs(list.scrollTop - from) > 0.5) list.scrollTop = from;
    fades();
  }
  function fades() {
    var more = list.scrollHeight - list.clientHeight;
    view.classList.toggle("can-up", more > 1 && list.scrollTop > 1);
    view.classList.toggle("can-down", more > 1 && list.scrollTop < more - 1);
  }
  // the reader's own scrolling comes to rest on the next row the way it went
  function turned() {
    fades();
    if (!turning && Math.abs(list.scrollTop - from) <= 1) return;    // ours
    clearTimeout(turning);
    turning = setTimeout(function () {
      turning = null;
      var y = list.scrollTop, all = rows();
      var tops = all.map(function (r) { return r.top; });
      var next = y > from
        ? tops.filter(function (t) { return t >= y - 2; })[0]
        : tops.filter(function (t) { return t <= y + 2; }).pop();
      from = next === undefined ? nearest(all, y) : next;
      size(lastRoom);
    }, 160);
  }

  // Keep the row being read in sight. Only the list moves, never the page.
  function keepInView() {
    var row = toc.querySelector(".leap-toc-sublink.is-active") ||
              toc.querySelector(".leap-toc-item.is-active > .leap-toc-link");
    if (!row || !view.classList.contains("is-long")) return;
    if (row.classList.contains("leap-toc-sublink")) row = row.parentElement;
    var all = rows();
    var me = all.filter(function (r) { return r.el === row; })[0];
    if (!me) return;
    // a row's worth of neighbours stays in view on either side, if there is room
    var spare = Math.min(40, Math.max(0, (most - (me.end - me.top)) / 2));
    var tops = all.map(function (r) { return r.top; });
    if (me.top < from + spare) {
      from = tops.filter(function (t) { return t <= me.top - spare; }).pop() || 0;
    } else if (me.end > from + cutAt(all, from, most) - spare) {
      var foot = Math.min(me.end + spare, all[all.length - 1].end);
      from = tops.filter(function (t) { return t <= me.top && foot - t <= most; })[0];
      if (from === undefined) from = me.top;
    } else return;
    size(lastRoom);
  }

  // ---- the tall card or the small one -------------------------------------
  // The card stands tall, on every article alike. Only a window too short to
  // hold it and a line or two of the contents gets the small one. Set on
  // loading and when the window changes, never while scrolling.
  var SHORT = 680;
  function chooseCard() {
    if (toc) rail.classList.toggle("is-compact", window.innerHeight < SHORT);
  }

  // ---- highlight where the reader is --------------------------------------
  var LINE = 200;   // a heading counts as "reached" once it passes this line
  var lastKey = null;
  function spy() {
    place();
    if (!toc) return;
    var sec = sections[0], sub = null;
    sections.forEach(function (s) {
      if (s.el.getBoundingClientRect().top < LINE) sec = s;
    });
    sec.subs.forEach(function (p) {
      if (p.el.getBoundingClientRect().top < LINE) sub = p;
    });
    var key = sec.id + "|" + (sub ? sub.id : "");
    if (key === lastKey) return;
    lastKey = key;
    [toc, disc].forEach(function (root) {
      Array.prototype.forEach.call(root.querySelectorAll(".leap-toc-item"), function (li) {
        var on = li.dataset.target === sec.id;
        li.classList.toggle("is-open", on);
        // the section title itself is highlighted only until one of its
        // sub-points takes over
        li.classList.toggle("is-active", on && !sub);
        var marker = null;
        Array.prototype.forEach.call(li.querySelectorAll(".leap-toc-sublink"), function (a) {
          var hit = on && sub && a.dataset.target === sub.id;
          a.classList.toggle("is-active", !!hit);
          if (hit) a.setAttribute("aria-current", "location");
          else a.removeAttribute("aria-current");
          if (hit) marker = a;
        });
        var list = li.querySelector(".leap-toc-sub");
        if (list) {
          // the peach marker rides the grey rule, level with the active point
          list.style.setProperty("--marker-y", marker ? marker.parentElement.offsetTop + "px" : "0px");
          list.style.setProperty("--marker-h", marker ? marker.parentElement.offsetHeight + 6 + "px" : "0px");
        }
      });
    });
    place();          // the box changes height when a section opens
    keepInView();
  }
  document.addEventListener("scroll", spy, { passive: true });
  window.addEventListener("resize", function () { chooseCard(); lastKey = null; spy(); });
  // heartbeat fallback: scroll events are suppressed in some embedded /
  // virtualised contexts; a twice-a-second geometry check costs nothing
  setInterval(spy, 500);
  chooseCard();
  spy();
  // a title can take a line more or less once its face has arrived
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () {
    chooseCard(); lastKey = null; spy();
  });
});
