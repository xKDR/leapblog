// Listing pages: Articles, each author's page, Announcements, and Authors.
// Works on the rows the EJS template renders into the page; no library.

// "Public Finance (Expenditure)" -> "public-finance-expenditure": a topic's name in an address
function leapSlug(s) {
  return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

// Lists of articles (.leap-row-list): search, topics, year, sort, ten to a page.
//
//   search   words typed must each begin a word in the title, the authors, the
//            topics or the description. Title counts most, then authors,
//            topics, description; ties go to the newest.
//   topics   several at once, and each one narrows the list (AND). The picker
//            offers only topics that still leave something, with the number.
//   address  the whole view is in it, so it can be shared and Back works:
//            /articles/?q=land&topic=public-finance,cities&year=2026&sort=oldest&page=2
//
// Every control is optional: a page uses the ones its bar contains.
document.addEventListener("DOMContentLoaded", function () {
  var list = document.querySelector(".leap-row-list");
  if (!list) return;
  var PER_PAGE = 10;
  var qBox = document.getElementById("leap-q");
  var yearSel = document.getElementById("leap-year");
  var sortSel = document.getElementById("leap-sort");
  var topicsHost = document.querySelector("[data-leap-topics]");
  var stateEl = document.querySelector("[data-leap-state]");
  var words = stateEl ? stateEl.getAttribute("data-leap-state").split("|") : ["item", "items"];

  function fold(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }
  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  // ---- the index: one record per row ---------------------------------------
  var cards = Array.prototype.map.call(list.querySelectorAll(".leap-row-card"), function (el) {
    var titleEl = el.querySelector(".leap-card-title"), authorsEl = el.querySelector(".leap-card-authors");
    var topics = (el.dataset.tags || "").split("|").filter(Boolean);
    var time = Date.parse(el.dataset.date) || 0;
    var c = {
      el: el, titleEl: titleEl, authorsEl: authorsEl, topics: topics, time: time,
      year: time ? String(new Date(time).getFullYear()) : "",
      title: titleEl ? titleEl.textContent : "", authors: authorsEl ? authorsEl.textContent : "",
      desc: el.dataset.desc || ""
    };
    c.f = { title: fold(c.title), authors: fold(el.dataset.authors || c.authors),
            topics: fold(topics.join(" | ")), desc: fold(c.desc) };
    return c;
  });
  var allTopics = [], bySlug = {};
  cards.forEach(function (c) {
    c.topics.forEach(function (t) { if (allTopics.indexOf(t) === -1) { allTopics.push(t); bySlug[leapSlug(t)] = t; } });
  });
  allTopics.sort();

  // ---- the view ------------------------------------------------------------
  var S = { q: "", topics: [], year: "", sort: "latest", page: 1 };
  function tokens(q) { return fold(q).split(/[^a-z0-9]+/).filter(function (t) { return t.length >= 2; }); }
  function begins(text, t) {                      // t at the start of a word in text
    var i = text.indexOf(t);
    while (i !== -1) {
      if (i === 0 || !/[a-z0-9]/.test(text.charAt(i - 1))) return true;
      i = text.indexOf(t, i + 1);
    }
    return false;
  }
  function score(c, toks) {
    var total = 1;
    for (var i = 0; i < toks.length; i++) {
      var t = toks[i];
      var s = (begins(c.f.title, t) ? 8 : 0) + (begins(c.f.authors, t) ? 4 : 0) +
              (begins(c.f.topics, t) ? 2 : 0) + (begins(c.f.desc, t) ? 1 : 0);
      if (!s) return 0;
      total += s;
    }
    return total;
  }
  function hitsFor(v) {                           // the rows a view would show, in order
    var toks = tokens(v.q), out = [];
    cards.forEach(function (c) {
      if (v.year && c.year !== v.year) return;
      for (var i = 0; i < v.topics.length; i++) if (c.topics.indexOf(v.topics[i]) === -1) return;
      var sc = score(c, toks);
      if (sc) out.push({ c: c, score: sc });
    });
    out.sort(function (a, b) {
      switch (v.sort) {
        case "oldest": return a.c.time - b.c.time;
        case "title":  return a.c.f.title < b.c.f.title ? -1 : 1;
        case "best":   return b.score - a.score || b.c.time - a.c.time;
        default:       return b.c.time - a.c.time;
      }
    });
    return out.map(function (h) { return h.c; });
  }
  function narrowed() { return !!(tokens(S.q).length || S.topics.length || S.year); }
  function noun(n) { return n === 1 ? words[0] : words[1]; }

  // matched words wear the highlighter
  function marked(text, toks) {
    if (!toks.length) return esc(text);
    var out = "", re = /[A-Za-z0-9\u00C0-\u024F]+/g, last = 0, m;
    while ((m = re.exec(text))) {
      var w = fold(m[0]), len = 0;
      toks.forEach(function (t) { if (w.indexOf(t) === 0 && t.length > len) len = t.length; });
      out += esc(text.slice(last, m.index));
      out += len ? "<mark class=\"leap-hit\">" + esc(m[0].slice(0, len)) + "</mark>" + esc(m[0].slice(len)) : esc(m[0]);
      last = m.index + m[0].length;
    }
    return out + esc(text.slice(last));
  }

  // ---- furniture built here ------------------------------------------------
  var pager = document.createElement("nav");
  pager.className = "leap-pager"; pager.setAttribute("aria-label", "Pages");
  var empty = document.createElement("div");
  empty.className = "leap-empty"; empty.hidden = true; empty.setAttribute("role", "status");
  list.insertAdjacentElement("afterend", pager);
  list.insertAdjacentElement("afterend", empty);

  if (yearSel) {
    var years = {};
    cards.forEach(function (c) { if (c.year) years[c.year] = true; });
    Object.keys(years).sort().reverse().forEach(function (y) {
      var o = document.createElement("option"); o.value = y; o.textContent = y; yearSel.appendChild(o);
    });
  }

  // ---- Topics: a button and a panel with a "find" field ----------------------
  var topicBtn = null, topicPanel = null, topicFind = null, topicList = null, topicHot = -1;
  if (topicsHost && allTopics.length) {
    topicBtn = document.createElement("button");
    topicBtn.type = "button"; topicBtn.className = "leap-select-btn leap-topics-btn";
    topicBtn.setAttribute("aria-haspopup", "dialog"); topicBtn.setAttribute("aria-expanded", "false");
    topicPanel = document.createElement("div");
    topicPanel.className = "leap-menu leap-topics-panel"; topicPanel.hidden = true;
    topicPanel.setAttribute("role", "dialog"); topicPanel.setAttribute("aria-label", "Filter by topic");
    topicFind = document.createElement("input");
    topicFind.type = "search"; topicFind.className = "leap-topics-find"; topicFind.placeholder = "Find a topic";
    topicFind.setAttribute("aria-label", "Find a topic"); topicFind.autocomplete = "off";
    topicList = document.createElement("ul");
    topicList.className = "leap-topics-list"; topicList.setAttribute("role", "listbox");
    topicList.setAttribute("aria-multiselectable", "true");
    topicPanel.appendChild(topicFind); topicPanel.appendChild(topicList);
    topicsHost.appendChild(topicBtn); topicsHost.appendChild(topicPanel);

    topicBtn.addEventListener("click", function () { topicPanel.hidden ? openTopics() : closeTopics(true); });
    topicFind.addEventListener("input", function () { topicHot = -1; drawTopics(); });
    topicPanel.addEventListener("keydown", function (e) {
      var rows = topicList.querySelectorAll(".leap-menu-item");
      if (e.key === "Escape") { e.preventDefault(); closeTopics(true); }
      else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (!rows.length) return;
        topicHot = (topicHot + (e.key === "ArrowDown" ? 1 : -1) + rows.length) % rows.length;
        Array.prototype.forEach.call(rows, function (r, i) { r.classList.toggle("is-hot", i === topicHot); });
        rows[topicHot].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter" && topicHot > -1 && rows[topicHot]) {
        e.preventDefault(); toggleTopic(rows[topicHot].dataset.topic);
      }
    });
    topicList.addEventListener("click", function (e) {
      var li = e.target.closest(".leap-menu-item");
      if (li) toggleTopic(li.dataset.topic);
    });
    document.addEventListener("mousedown", function (e) {
      if (!topicPanel.hidden && !topicsHost.contains(e.target)) closeTopics(false);
    });
  }
  function openTopics() {
    topicPanel.hidden = false; topicBtn.setAttribute("aria-expanded", "true");
    topicPanel.classList.remove("is-left");
    if (topicPanel.getBoundingClientRect().left < 8) topicPanel.classList.add("is-left");
    topicFind.value = ""; topicHot = -1; drawTopics(); topicFind.focus();
  }
  function closeTopics(focus) {
    topicPanel.hidden = true; topicBtn.setAttribute("aria-expanded", "false");
    if (focus) topicBtn.focus();
  }
  function toggleTopic(t) {
    var i = S.topics.indexOf(t);
    if (i === -1) S.topics.push(t); else S.topics.splice(i, 1);
    S.page = 1; render(); push();
    if (topicFind) { topicFind.value = ""; topicFind.focus(); }
  }
  // chosen topics first; then every topic that would still leave something, most first
  function drawTopics() {
    if (!topicList || topicPanel.hidden) return;
    var find = fold(topicFind.value.trim()), rows = [];
    S.topics.forEach(function (t) { rows.push({ t: t, n: null, on: true }); });
    allTopics.forEach(function (t) {
      if (S.topics.indexOf(t) !== -1) return;
      var n = hitsFor({ q: S.q, topics: S.topics.concat(t), year: S.year, sort: "latest" }).length;
      if (n) rows.push({ t: t, n: n, on: false });
    });
    rows = rows.filter(function (r) { return !find || fold(r.t).indexOf(find) !== -1; });
    rows.sort(function (a, b) { return (b.on - a.on) || ((b.n || 0) - (a.n || 0)) || (a.t < b.t ? -1 : 1); });
    topicList.innerHTML = rows.length ? "" : "<li class=\"leap-topics-none\">No topic by that name here.</li>";
    rows.forEach(function (r, i) {
      var li = document.createElement("li");
      li.className = "leap-menu-item" + (i === topicHot ? " is-hot" : "");
      li.setAttribute("role", "option"); li.setAttribute("aria-selected", r.on ? "true" : "false");
      li.dataset.topic = r.t;
      li.innerHTML = "<span>" + esc(r.t) + "</span><span class=\"leap-topics-n\">" + (r.on ? "\u00d7" : r.n) + "</span>";
      topicList.appendChild(li);
    });
  }

  // ---- drawing ---------------------------------------------------------------
  function render() {
    // "Best match" exists only while there is something to match
    var toks = tokens(S.q);
    if (sortSel) {
      var best = sortSel.querySelector('option[value="best"]');
      if (toks.length && !best) {
        best = document.createElement("option"); best.value = "best"; best.textContent = "Best match";
        sortSel.insertBefore(best, sortSel.firstChild);
        if (S.sort === "latest") S.sort = "best";
      } else if (!toks.length && best) {
        best.remove();
        if (S.sort === "best") S.sort = "latest";
      }
      if (!sortSel.querySelector('option[value="' + S.sort + '"]')) S.sort = "latest";
      sortSel.value = S.sort;
      sortSel.dispatchEvent(new Event("leap:options"));
    }
    if (yearSel) { yearSel.value = S.year; yearSel.dispatchEvent(new Event("leap:options")); }
    if (qBox && qBox.value !== S.q && document.activeElement !== qBox) qBox.value = S.q;

    var hits = hitsFor(S);
    var pages = Math.max(1, Math.ceil(hits.length / PER_PAGE));
    S.page = Math.min(Math.max(1, S.page), pages);
    cards.forEach(function (c) { c.el.style.display = "none"; });
    hits.forEach(function (c, i) {
      list.appendChild(c.el);
      if (i < (S.page - 1) * PER_PAGE || i >= S.page * PER_PAGE) return;
      c.el.style.display = "";
      if (c.titleEl) c.titleEl.innerHTML = marked(c.title, toks);
      if (c.authorsEl) c.authorsEl.innerHTML = marked(c.authors, toks);
      // a match that is not in the title or the names is shown where it was found
      var extra = c.el.querySelector(".leap-row-match"), why = "";
      if (toks.length && !toks.some(function (t) { return begins(c.f.title, t) || begins(c.f.authors, t); })) {
        if (toks.some(function (t) { return begins(c.f.desc, t); })) why = marked(c.desc, toks);
        else why = "Topic: " + marked(c.topics.filter(function (t) {
          return toks.some(function (k) { return begins(fold(t), k); }); }).join(", "), toks);
      }
      if (why) {
        if (!extra) {
          extra = document.createElement("p"); extra.className = "leap-row-match";
          (c.authorsEl || c.titleEl).insertAdjacentElement("afterend", extra);
        }
        extra.innerHTML = why;
      } else if (extra) extra.remove();
    });

    if (topicBtn) topicBtn.textContent = S.topics.length ? "Topics \u00b7 " + S.topics.length : "Topics";
    drawTopics();
    drawState(hits.length);
    drawEmpty(hits.length);
    drawPager(pages);
  }

  // under the controls: what is narrowing the list, how far, and the way back
  function drawState(n) {
    if (!stateEl) return;
    stateEl.innerHTML = "";
    stateEl.hidden = !narrowed();
    if (stateEl.hidden) return;
    var count = document.createElement("span");
    count.className = "leap-state-count"; count.textContent = n + " " + noun(n);
    stateEl.appendChild(count);
    function chip(label, name, off) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "leap-pick"; b.setAttribute("aria-label", "Remove " + name);
      b.innerHTML = esc(label) + "<span aria-hidden=\"true\">\u00d7</span>";
      b.addEventListener("click", function () { off(); S.page = 1; render(); push(); });
      stateEl.appendChild(b);
    }
    S.topics.slice().forEach(function (t) { chip(t, "the topic " + t, function () { S.topics.splice(S.topics.indexOf(t), 1); }); });
    if (S.year) chip(S.year, "the year " + S.year, function () { S.year = ""; });
    if (tokens(S.q).length) chip("\u201c" + S.q.trim() + "\u201d", "the search", function () { S.q = ""; if (qBox) qBox.value = ""; });
    var clear = document.createElement("button");
    clear.type = "button"; clear.className = "leap-state-clear"; clear.textContent = "Clear all";
    clear.addEventListener("click", function () {
      S.q = ""; S.topics = []; S.year = ""; S.page = 1; if (qBox) qBox.value = ""; render(); push();
    });
    stateEl.appendChild(clear);
  }

  // nothing found: say what was asked for, and offer each way of asking for less
  function drawEmpty(n) {
    empty.hidden = n > 0;
    empty.innerHTML = "";
    if (n > 0) return;
    var asked = [];
    if (tokens(S.q).length) asked.push("\u201c" + S.q.trim() + "\u201d");
    if (S.topics.length) asked.push("in " + S.topics.join(" and "));
    if (S.year) asked.push("from " + S.year);
    var p = document.createElement("p");
    p.className = "leap-empty-say";
    p.textContent = "No " + words[1] + " match " + (asked.join(" ") || "that") + ".";
    empty.appendChild(p);
    var row = document.createElement("div");
    row.className = "leap-empty-ways";
    function way(label, v, apply) {
      var k = hitsFor(v).length;
      if (!k) return;
      var b = document.createElement("button");
      b.type = "button"; b.className = "leap-empty-way";
      b.textContent = label + ": " + k + " " + noun(k);
      b.addEventListener("click", function () { apply(); S.page = 1; if (qBox) qBox.value = S.q; render(); push(); });
      row.appendChild(b);
    }
    if (S.year) way("Any year", { q: S.q, topics: S.topics, year: "", sort: S.sort }, function () { S.year = ""; });
    S.topics.forEach(function (t) {
      var rest = S.topics.filter(function (x) { return x !== t; });
      way("Without " + t, { q: S.q, topics: rest, year: S.year, sort: S.sort }, function () { S.topics = rest; });
    });
    if (tokens(S.q).length) way("Without the search", { q: "", topics: S.topics, year: S.year, sort: S.sort }, function () { S.q = ""; });
    way("Everything", { q: "", topics: [], year: "", sort: S.sort }, function () { S.q = ""; S.topics = []; S.year = ""; });
    empty.appendChild(row);
  }

  // 1 … 4 [5] 6 … 12, with Previous and Next at the ends
  function drawPager(pages) {
    pager.innerHTML = "";
    pager.hidden = pages < 2;
    if (pages < 2) return;
    function btn(label, to, cls, name) {
      var b = document.createElement("button");
      b.type = "button"; b.className = cls; b.textContent = label;
      if (name) b.setAttribute("aria-label", name);
      if (to === null) b.disabled = true;
      else b.addEventListener("click", function () { go(to); });
      return b;
    }
    pager.appendChild(btn("\u2190 Previous", S.page > 1 ? S.page - 1 : null, "leap-pager-step", "Previous page"));
    var nums = document.createElement("div");
    nums.className = "leap-pager-pages";
    var last = 0;
    for (var n = 1; n <= pages; n++) {
      if (n !== 1 && n !== pages && Math.abs(n - S.page) > 1) continue;
      if (n - last > 1) {
        var gap = document.createElement("span");
        gap.className = "leap-pager-gap"; gap.textContent = "\u2026";
        nums.appendChild(gap);
      }
      var b = btn(String(n), n, "leap-pager-page", "Page " + n);
      if (n === S.page) b.setAttribute("aria-current", "page");
      nums.appendChild(b);
      last = n;
    }
    pager.appendChild(nums);
    pager.appendChild(btn("Next \u2192", S.page < pages ? S.page + 1 : null, "leap-pager-step", "Next page"));
  }

  // ---- the address -----------------------------------------------------------
  function address() {
    var p = [];
    if (S.q.trim()) p.push("q=" + encodeURIComponent(S.q.trim()));
    if (S.topics.length) p.push("topic=" + S.topics.map(leapSlug).join(","));
    if (S.year) p.push("year=" + S.year);
    if (S.sort !== "latest" && S.sort !== "best") p.push("sort=" + S.sort);
    if (S.page > 1) p.push("page=" + S.page);
    return location.pathname + (p.length ? "?" + p.join("&") : "") + location.hash;
  }
  function push() { try { history.pushState(null, "", address()); } catch (e) { /* no address to keep */ } }
  function replace() { try { history.replaceState(null, "", address()); } catch (e) { /* as above */ } }
  function read() {
    var u = new URLSearchParams(location.search);
    S.q = u.get("q") || "";
    S.topics = (u.get("topic") || "").split(",").map(function (s) { return bySlug[s]; }).filter(Boolean);
    S.year = u.get("year") || "";
    S.sort = u.get("sort") || "latest";
    S.page = Math.max(1, parseInt(u.get("page") || "1", 10) || 1);
    if (qBox) qBox.value = S.q;
  }
  function go(n) {
    S.page = n; render(); push();
    // back to the top of the list, under the navigation bar
    var top = document.querySelector(".leap-masthead-bar") || list;
    var nav = document.querySelector("#quarto-header");
    window.scrollTo(0, top.getBoundingClientRect().top + window.scrollY - (nav ? nav.offsetHeight : 0));
  }

  var typing = null;
  if (qBox) qBox.addEventListener("input", function () {
    clearTimeout(typing);
    typing = setTimeout(function () { S.q = qBox.value; S.page = 1; render(); replace(); }, 120);
  });
  if (sortSel) sortSel.addEventListener("change", function () { S.sort = sortSel.value; S.page = 1; render(); push(); });
  if (yearSel) yearSel.addEventListener("change", function () { S.year = yearSel.value; S.page = 1; render(); push(); });
  window.addEventListener("popstate", function () { read(); render(); });
  read();
  render();
});

// On an article, each topic under the title leads to the articles that share it.
document.addEventListener("DOMContentLoaded", function () {
  Array.prototype.forEach.call(document.querySelectorAll(".leap-article-header .leap-chip"), function (chip) {
    var a = document.createElement("a");
    a.className = chip.className; a.textContent = chip.textContent;
    a.href = "/articles/index.html?topic=" + leapSlug(chip.textContent.trim());
    chip.replaceWith(a);
  });
});

// Author search (Figma "Authors" screen): filters the card grid by name or
// designation as you type.
document.addEventListener("DOMContentLoaded", function () {
  var box = document.getElementById("leap-author-search");
  var grid = document.querySelector(".leap-author-grid");
  if (!box || !grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".leap-author-card"));
  var empty = document.querySelector(".leap-search-empty");
  var status = document.querySelector("[data-leap-count]");
  box.addEventListener("input", function () {
    var q = box.value.trim().toLowerCase(), shown = 0;
    cards.forEach(function (c) {
      var hit = !q || c.textContent.toLowerCase().indexOf(q) !== -1;
      c.style.display = hit ? "" : "none";
      if (hit) shown++;
    });
    if (empty) empty.hidden = shown > 0;
    if (status) status.textContent = shown === cards.length ? "" : shown + " of " + cards.length + " authors";
  });
});

// The bar that links the pages written for authors marks the one you are on.
document.addEventListener("DOMContentLoaded", function () {
  var here = location.pathname.replace(/index\.html$/, "");
  Array.prototype.forEach.call(document.querySelectorAll(".leap-masthead-nav a"), function (a) {
    if (a.pathname.replace(/index\.html$/, "") === here) a.setAttribute("aria-current", "page");
  });
});

// Sort and Topic (section masthead): the site's own menu in place of the
// system's. The <select> stays in the page as the source of truth, so the
// sorting and filtering code above is untouched and, without JavaScript, the
// plain select still works. Keyboard: Enter, Space or an arrow opens; arrows,
// Home and End move; a letter jumps to the next match; Enter or Space
// chooses; Escape or Tab closes.
document.addEventListener("DOMContentLoaded", function () {
  var open = null;                                   // the menu that is open, if any
  Array.prototype.forEach.call(document.querySelectorAll(".leap-masthead-tools select"), function (sel, n) {
    var wrap = document.createElement("span");
    wrap.className = "leap-select";
    var btn = document.createElement("button");
    btn.type = "button"; btn.className = "leap-select-btn";
    btn.setAttribute("aria-haspopup", "listbox"); btn.setAttribute("aria-expanded", "false");
    var list = document.createElement("ul");
    list.className = "leap-menu leap-select-list"; list.id = "leap-select-" + n;
    list.setAttribute("role", "listbox"); list.tabIndex = -1; list.hidden = true;
    list.setAttribute("aria-label", sel.getAttribute("aria-label") || "");
    btn.setAttribute("aria-controls", list.id);
    sel.parentNode.insertBefore(wrap, sel);
    wrap.appendChild(btn); wrap.appendChild(sel); wrap.appendChild(list);
    sel.classList.add("leap-select-native"); sel.tabIndex = -1; sel.setAttribute("aria-hidden", "true");

    var items = [], at = -1;
    function build() {
      list.innerHTML = ""; items = [];
      Array.prototype.forEach.call(sel.options, function (o, i) {
        var li = document.createElement("li");
        li.className = "leap-menu-item"; li.id = list.id + "-" + i;
        li.setAttribute("role", "option"); li.textContent = o.textContent;
        list.appendChild(li); items.push(li);
      });
    }
    build();
    function sync() {
      btn.textContent = sel.options[sel.selectedIndex].textContent;
      btn.setAttribute("aria-label", (sel.getAttribute("aria-label") || "") + ": " + btn.textContent);
      items.forEach(function (li, i) { li.setAttribute("aria-selected", i === sel.selectedIndex ? "true" : "false"); });
    }
    function move(i) {
      at = Math.max(0, Math.min(items.length - 1, i));
      items.forEach(function (li, k) { li.classList.toggle("is-hot", k === at); });
      list.setAttribute("aria-activedescendant", items[at].id);
      items[at].scrollIntoView({ block: "nearest" });
    }
    function show() {
      if (open && open !== api) open.hide();
      list.hidden = false; btn.setAttribute("aria-expanded", "true"); open = api;
      // open towards whichever side has room
      list.classList.remove("is-left");
      if (list.getBoundingClientRect().left < 8) list.classList.add("is-left");
      move(sel.selectedIndex); list.focus();
    }
    function hide(focus) {
      if (list.hidden) return;
      list.hidden = true; btn.setAttribute("aria-expanded", "false");
      if (open === api) open = null;
      if (focus) btn.focus();
    }
    function choose(i) {
      if (i !== sel.selectedIndex) {
        sel.selectedIndex = i;
        sel.dispatchEvent(new Event("change", { bubbles: true }));
      }
      sync(); hide(true);
    }
    var api = { hide: hide, wrap: wrap };

    btn.addEventListener("click", function () { list.hidden ? show() : hide(true); });
    btn.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); show(); }
    });
    var typed = "", typedAt = 0;
    list.addEventListener("keydown", function (e) {
      switch (e.key) {
        case "ArrowDown": e.preventDefault(); move(at + 1); break;
        case "ArrowUp":   e.preventDefault(); move(at - 1); break;
        case "Home":      e.preventDefault(); move(0); break;
        case "End":       e.preventDefault(); move(items.length - 1); break;
        case "Enter": case " ": e.preventDefault(); choose(at); break;
        case "Escape":    e.preventDefault(); hide(true); break;
        case "Tab":       hide(true); break;
        default:
          if (e.key.length === 1) {                  // type to jump
            var now = Date.now();
            typed = (now - typedAt > 700 ? "" : typed) + e.key.toLowerCase(); typedAt = now;
            for (var k = 1; k <= items.length; k++) {
              var j = (at + (typed.length > 1 ? k - 1 : k)) % items.length;
              if (items[j].textContent.toLowerCase().indexOf(typed) === 0) { move(j); break; }
            }
          }
      }
    });
    list.addEventListener("mousemove", function (e) {
      var i = items.indexOf(e.target); if (i > -1 && i !== at) move(i);
    });
    list.addEventListener("click", function (e) {
      e.preventDefault();                            // the menu sits inside a <label>
      var i = items.indexOf(e.target); if (i > -1) choose(i);
    });
    sel.addEventListener("change", sync);
    // the page changed the select's options or its value without the reader
    sel.addEventListener("leap:options", function () {
      if (items.length !== sel.options.length) build();
      sync();
    });
    sync();
  });
  document.addEventListener("mousedown", function (e) {
    if (open && !open.wrap.contains(e.target)) open.hide();
  });
});
