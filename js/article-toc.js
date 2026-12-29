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
// Wide screens (>= 1280px, see .leap-toc in theme/leap.scss): the box sits
// beside the body, starts level with it, follows the reader down the page
// and stops at the end of the article.
// Narrower screens: the same box, collapsed into a disclosure above the body.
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
    if (!id) return;
    var entry = { id: id, text: h.textContent.trim(), el: h, subs: [] };
    if (h.tagName === "H2") sections.push(entry);
    else if (sections.length) sections[sections.length - 1].subs.push(entry);
  });
  if (sections.length < 2) return;

  // Text before the first heading gets the design's "Introduction" row
  var lead = null;
  for (var n = header.nextElementSibling; n; n = n.nextElementSibling) {
    if (n.tagName === "SECTION" || /^H[23]$/.test(n.tagName)) break;
    if (n.tagName === "P" && n.textContent.trim()) { lead = n; break; }
  }
  if (lead) {
    if (!lead.id) lead.id = "introduction";
    sections.unshift({ id: lead.id, text: "Introduction", el: lead, subs: [] });
  }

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

  // Wide screens: the box beside the body
  var rail = document.createElement("nav");
  rail.className = "leap-toc";
  rail.setAttribute("aria-label", "On this page");
  rail.innerHTML = '<p class="leap-toc-title">On this page</p>';
  rail.appendChild(buildList());
  document.body.appendChild(rail);
  document.body.classList.add("leap-has-toc");

  // Narrower screens: the same box as a disclosure above the body, behind
  // a CONTENTS button (Figma mobile 2096:748)
  var disc = document.createElement("details");
  disc.className = "leap-toc-mobile";
  disc.innerHTML = '<summary class="leap-toc-title">Contents</summary>';
  disc.appendChild(buildList());
  header.insertAdjacentElement("afterend", disc);
  disc.addEventListener("click", function (e) {
    if (e.target.closest("a")) disc.open = false;   // jump, then fold away
  });

  // ---- place the box (wide screens) ---------------------------------------
  // It is position:fixed and steered from here, which behaves like `sticky`
  // without needing a wrapper element inside Quarto's page grid: level with
  // the body while the header is on screen, then pinned under the navbar,
  // and never running past the end of the article.
  var navbar = document.querySelector("#quarto-header") || document.querySelector(".navbar");
  var GAP = 24;
  function place() {
    if (getComputedStyle(rail).display === "none") return;
    var navH = navbar ? navbar.getBoundingClientRect().bottom : 0;
    var pinned = navH + GAP;
    var top = Math.max(pinned, header.getBoundingClientRect().bottom + 48);   // Figma 2206:2157: 48px under the header
    rail.style.maxHeight = Math.max(160, window.innerHeight - pinned - GAP) + "px";
    var end = content.getBoundingClientRect().bottom - GAP;
    top = Math.min(top, end - rail.offsetHeight);
    rail.style.top = Math.round(top) + "px";
  }

  // ---- highlight where the reader is --------------------------------------
  var LINE = 200;   // a heading counts as "reached" once it passes this line
  var lastKey = null;
  function spy() {
    place();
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
    [rail, disc].forEach(function (root) {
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
  }
  document.addEventListener("scroll", spy, { passive: true });
  window.addEventListener("resize", function () { lastKey = null; spy(); });
  // heartbeat fallback: scroll events are suppressed in some embedded /
  // virtualised contexts; a twice-a-second geometry check costs nothing
  setInterval(spy, 500);
  spy();
});
