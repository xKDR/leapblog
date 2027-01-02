// Listing pages: Articles, each author's page, Announcements, and Authors.
// Works on the rows the EJS template renders into the page; no library.

// "Public Finance (Expenditure)" -> "public-finance-expenditure": a topic's name in an address
function leapSlug(s) {
  return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

// Lists of articles (.leap-stories; announcements are .leap-row-list): search,
// topics, sort, ten to a page. An author's page (.leap-person) has no pages: six,
// then "Show all". The Articles page (.leap-browse) has its own
// controls: the topics down the side (a panel below 992px) and Latest | Oldest.
//
//   search   words typed must each begin a word in the title, the authors, the
//            topics or the description. Title counts most, then authors,
//            topics, description; ties go to the newest. Enter (or a comma)
//            keeps what was typed as a tag and clears the field, so several
//            searches narrow the list together, like topics do.
//            Exact first: only when nothing matches are near-misses shown
//            (one wrong letter in a word of 4 to 7, two in a longer one), and
//            the line under the bar says so.
//   topics   several at once, and each one narrows the list (AND). The picker
//            offers only topics that still leave something, with the number.
//   address  the whole view is in it, so it can be shared and Back works:
//            /articles/?find=land,lease&q=fin&topic=public-finance,cities&sort=oldest&page=2
//            (find: the kept tags; q: what is in the field; all=1: an author's page opened out)
//
// Every control is optional: a page uses the ones its bar contains.
document.addEventListener("DOMContentLoaded", function () {
  var list = document.querySelector(".leap-stories, .leap-row-list");
  if (!list) return;
  var browse = document.querySelector(".leap-browse");
  var PER_PAGE = 10, FIRST = 6;
  var person = document.querySelector(".leap-person");
  var qBox = document.getElementById("leap-q");
  var yearSel = document.getElementById("leap-year");
  var sortSel = document.getElementById("leap-sort");
  var topicsHost = document.querySelector("[data-leap-topics]");
  var stateEl = document.querySelector("[data-leap-state]");
  var words = stateEl ? stateEl.getAttribute("data-leap-state").split("|") : ["item", "items"];
  // said to screen readers when what is listed changes
  var said = document.createElement("p");
  said.className = "leap-sr"; said.setAttribute("role", "status");

  function fold(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }
  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  // ---- the index: one record per row ---------------------------------------
  var cards = Array.prototype.map.call(list.querySelectorAll(".leap-story, .leap-row-card"), function (el) {
    var titleEl = el.querySelector(".leap-story-title, .leap-card-title"),
        authorsEl = el.querySelector(".leap-story-who, .leap-card-authors");
    var topics = (el.dataset.tags || "").split("|").filter(Boolean);
    var time = Date.parse(el.dataset.date) || 0;
    var c = {
      el: el, titleEl: titleEl, authorsEl: authorsEl, topics: topics, time: time,
      year: time ? String(new Date(time).getFullYear()) : "",
      title: titleEl ? titleEl.textContent : "", authors: authorsEl ? authorsEl.textContent : "",
      desc: el.dataset.desc || "",
      sayEl: el.querySelector(".leap-story-say"),
      say: (el.querySelector(".leap-story-say") || el).textContent.trim(),   // as set, with its curly quotes
      tagEls: Array.prototype.slice.call(el.querySelectorAll(".leap-story-tags a"))
    };
    c.f = { title: fold(c.title), authors: fold(el.dataset.authors || c.authors),
            topics: fold(topics.join(" | ")), desc: fold(c.desc) };
    c.w = {};                                       // the same, as lists of words (for near-misses)
    Object.keys(c.f).forEach(function (k) { c.w[k] = c.f[k].split(/[^a-z0-9]+/).filter(Boolean); });
    return c;
  });
  var allTopics = [], bySlug = {};
  cards.forEach(function (c) {
    c.topics.forEach(function (t) { if (allTopics.indexOf(t) === -1) { allTopics.push(t); bySlug[leapSlug(t)] = t; } });
  });
  allTopics.sort();
  var total = {};                                 // how many articles carry each topic, in all
  cards.forEach(function (c) { c.topics.forEach(function (t) { total[t] = (total[t] || 0) + 1; }); });

  // ---- the view ------------------------------------------------------------
  var S = { q: "", terms: [], topics: [], year: "", sort: "latest", page: 1, all: false };
  var loose = false;                              // the list on screen shows near-misses
  function tokens(q) { return fold(q).split(/[^a-z0-9]+/).filter(function (t) { return t.length >= 2; }); }
  // every word being searched for: the kept tags, then what is in the field
  function wanted(v) { return tokens((v.terms || []).concat(v.q || "").join(" ")); }
  // how many letters two words differ by, given up once it passes `max`
  function apart(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var prev = [], i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      var cur = [i], low = i;
      for (j = 1; j <= b.length; j++) {
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1));
        if (cur[j] < low) low = cur[j];
      }
      if (low > max) return max + 1;
      prev = cur;
    }
    return prev[b.length];
  }
  // does `t` begin the word `w`? In near mode, with one slip (two in a long word)
  function starts(w, t, near) {
    if (w.indexOf(t) === 0) return true;
    if (!near || t.length < 4) return false;
    var max = t.length >= 8 ? 2 : 1;
    for (var d = -1; d <= 1; d++) {
      var part = w.slice(0, t.length + d);
      if (part.length >= 3 && apart(t, part, max) <= max) return true;
    }
    return false;
  }
  function begins(list, t, near) {                // t at the start of one of the words
    for (var i = 0; i < list.length; i++) if (starts(list[i], t, near)) return true;
    return false;
  }
  function score(c, toks, near) {
    var total = 1;
    for (var i = 0; i < toks.length; i++) {
      var t = toks[i];
      var s = (begins(c.w.title, t, near) ? 8 : 0) + (begins(c.w.authors, t, near) ? 4 : 0) +
              (begins(c.w.topics, t, near) ? 2 : 0) + (begins(c.w.desc, t, near) ? 1 : 0);
      if (!s) return 0;
      total += s;
    }
    return total;
  }
  function hitsFor(v, report) {                   // the rows a view would show, in order
    var toks = wanted(v), out = [], near = false;
    function gather() {
      out = [];
      cards.forEach(function (c) {
        if (v.year && c.year !== v.year) return;
        for (var i = 0; i < v.topics.length; i++) if (c.topics.indexOf(v.topics[i]) === -1) return;
        var sc = score(c, toks, near);
        if (sc) out.push({ c: c, score: sc });
      });
    }
    gather();
    if (!out.length && toks.length) { near = true; gather(); }   // nothing exact: try near-misses
    if (report) loose = near && out.length > 0;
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
  function narrowed() { return !!(wanted(S).length || S.topics.length || S.year); }
  function noun(n) { return n === 1 ? words[0] : words[1]; }

  // matched words wear the highlighter
  function marked(text, toks) {
    if (!toks.length) return esc(text);
    var out = "", re = /[A-Za-z0-9\u00C0-\u024F]+/g, last = 0, m;
    while ((m = re.exec(text))) {
      var w = fold(m[0]), len = 0;
      toks.forEach(function (t) {
        if (w.indexOf(t) === 0) { if (t.length > len) len = t.length; }
        else if (loose && starts(w, t, true)) len = m[0].length;      // a near-miss: the whole word
      });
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
  // an author's page: one button shows the rest
  var showAll = null;
  if (person) {
    showAll = document.createElement("button");
    showAll.type = "button"; showAll.className = "leap-show-all"; showAll.hidden = true;
    showAll.addEventListener("click", function () {
      S.all = true; changed();
      // the button is gone: carry on from the first article it brought in
      var next = list.querySelectorAll(".leap-story:not([style*='none']) .leap-story-link")[FIRST];
      if (next) next.focus();
    });
  }
  list.insertAdjacentElement("afterend", pager);
  list.insertAdjacentElement("afterend", empty);
  pager.insertAdjacentElement("afterend", said);
  if (showAll) list.insertAdjacentElement("afterend", showAll);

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
    S.page = 1; changed();
    if (topicFind) { topicFind.value = ""; topicFind.focus(); }
  }
  // draw what the reader has just asked for, keep it in the address, and say how much there is
  function changed(quiet) {
    render();
    if (!quiet) push();
    var n = hitsFor(S).length;
    said.textContent = n ? n + " " + noun(n) + (loose ? ", no exact match: showing the closest" : "") : "No " + words[1] + " match";
  }
  // chosen topics first; then every topic that would still leave something, most first
  function drawTopics() {
    if (!topicList || topicPanel.hidden) return;
    var find = fold(topicFind.value.trim()), rows = [];
    S.topics.forEach(function (t) { rows.push({ t: t, n: null, on: true }); });
    allTopics.forEach(function (t) {
      if (S.topics.indexOf(t) !== -1) return;
      var n = hitsFor({ q: S.q, terms: S.terms, topics: S.topics.concat(t), year: S.year, sort: "latest" }).length;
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

  // ---- the Articles page: topics down the side, or in a panel below 992px -------
  var side = browse && browse.querySelector(".leap-side-list"),
      sideFind = browse && browse.querySelector("#leap-topic-find"),
      sideMore = browse && browse.querySelector(".leap-side-more"),
      openBtn = browse && browse.querySelector(".leap-find-topics"),
      panel = browse && browse.querySelector(".leap-find-panel"),
      panelFind = panel && panel.querySelector("input"),
      panelName = panel && panel.querySelector(".leap-panel-name"),
      panelTags = panel && panel.querySelector(".leap-panel-tags"),
      orderBtns = browse ? Array.prototype.slice.call(browse.querySelectorAll(".leap-find-order button")) : [],
      allOpen = false, hadBest = false;

  function az(l) { return l.slice().sort(function (a, b) { return a.localeCompare(b); }); }
  function topicButton(t, n, cls) {
    var b = document.createElement("button"), on = S.topics.indexOf(t) !== -1;
    b.type = "button"; b.className = cls; b.dataset.topic = t;
    b.setAttribute("aria-pressed", on ? "true" : "false");
    var name = document.createElement("span"), num = document.createElement("span");
    name.textContent = t; num.className = "leap-n"; num.textContent = n;
    b.appendChild(name); b.appendChild(document.createTextNode(" ")); b.appendChild(num);
    return b;
  }
  // redraw a set of buttons without losing the reader's place among them
  function fill(host, names, n, cls, none) {
    var held = host.contains(document.activeElement) ? document.activeElement.dataset.topic : null;
    var top = host.scrollTop;
    host.textContent = "";
    names.forEach(function (t) { host.appendChild(topicButton(t, n[t] || 0, cls)); });
    if (!names.length) {
      var p = document.createElement("p"); p.className = "leap-topics-none";
      p.textContent = none; host.appendChild(p);
    }
    host.scrollTop = top;
    if (held === null) return;
    Array.prototype.forEach.call(host.children, function (b) {
      if (b.dataset.topic === held) b.focus({ preventScroll: true });
    });
  }
  function drawBrowse(hits) {
    if (!browse) return;
    var n = {};                                   // what is listed now, counted by topic
    hits.forEach(function (c) { c.topics.forEach(function (t) { n[t] = (n[t] || 0) + 1; }); });
    var byCount = Object.keys(n).sort(function (a, b) { return n[b] - n[a] || total[b] - total[a] || a.localeCompare(b); });
    // a chosen topic stays in view even when it is not among the most used
    function keepTop(k) {
      if (!byCount.length) return S.topics.slice();   // nothing listed: the chosen ones, to take off
      var top = byCount.slice(0, k);
      S.topics.forEach(function (t) { if (top.indexOf(t) === -1 && byCount.indexOf(t) !== -1) top.push(t); });
      return top;
    }
    function found(text) { return byCount.filter(function (t) { return fold(t).indexOf(text) !== -1; }); }
    var a = fold(sideFind.value.trim());
    fill(side, a || allOpen ? az(found(a)) : keepTop(12), n, "leap-side-topic", a ? "No topic by that name here." : "No topics here.");
    side.classList.toggle("is-open", allOpen);
    sideMore.setAttribute("aria-expanded", allOpen ? "true" : "false");
    sideMore.querySelector("span").textContent = allOpen ? "Fewer topics" : "All topics";
    var b = fold(panelFind.value.trim());
    panelName.textContent = b ? "Matching topics" : S.topics.length || wanted(S).length ? "Topics in these articles" : "Most written about";
    fill(panelTags, b ? found(b) : keepTop(12), n, "leap-panel-topic", b ? "No topic by that name here." : "No topics here.");
  }
  function showPanel(on) {
    panel.hidden = !on; openBtn.setAttribute("aria-expanded", on ? "true" : "false");
    panelFind.value = ""; drawBrowse(hitsFor(S));
  }
  function toResults() {
    var top = (browse && browse.querySelector(".leap-results")) || document.querySelector(".leap-masthead-bar") || list;
    var nav = document.querySelector("#quarto-header");
    window.scrollTo(0, top.getBoundingClientRect().top + window.scrollY - (nav ? nav.offsetHeight : 0) - (browse ? 16 : 0));
  }
  if (browse) {
    var pick = function (e) {
      var b = e.target.closest("button[data-topic]");
      if (!b) return;
      sideFind.value = ""; panelFind.value = "";
      toggleTopic(b.dataset.topic);
    };
    side.addEventListener("click", pick);
    panelTags.addEventListener("click", pick);
    sideFind.addEventListener("input", function () { drawBrowse(hitsFor(S)); });
    panelFind.addEventListener("input", function () { drawBrowse(hitsFor(S)); });
    sideMore.addEventListener("click", function () { allOpen = !allOpen; sideFind.value = ""; side.scrollTop = 0; drawBrowse(hitsFor(S)); });
    browse.querySelector(".leap-side").addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      if (sideFind.value) { e.preventDefault(); sideFind.value = ""; drawBrowse(hitsFor(S)); }
      else if (allOpen) { e.preventDefault(); allOpen = false; drawBrowse(hitsFor(S)); sideMore.focus(); }
    });
    openBtn.addEventListener("click", function () { showPanel(panel.hidden); });
    browse.querySelector(".leap-find").addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !panel.hidden) { e.preventDefault(); showPanel(false); openBtn.focus(); }
    });
    orderBtns.forEach(function (b) {
      b.addEventListener("click", function () { S.sort = b.dataset.sort; S.page = 1; changed(); });
    });
    // a topic under an article is a link to it; here it narrows the list in place
    list.addEventListener("click", function (e) {
      var a = e.target.closest(".leap-story-tags a");
      if (!a || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      toggleTopic(a.dataset.topic);
      if (!a.offsetParent) {                      // its article is no longer on this page
        var first = stateEl.querySelector("button");
        if (first) first.focus({ preventScroll: true });
      }
      if (browse.querySelector(".leap-results").getBoundingClientRect().top < 0) toResults();
    });
  }

  // ---- drawing ---------------------------------------------------------------
  function render() {
    // "Best match" exists only while there is something to match
    var toks = wanted(S);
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
    if (orderBtns.length) {                       // "Best match" while there is something to match
      if (toks.length && !hadBest && S.sort === "latest") S.sort = "best";
      if (!toks.length && S.sort === "best") S.sort = "latest";
      hadBest = !!toks.length;
      if (!orderBtns.some(function (b) { return b.dataset.sort === S.sort; })) S.sort = "latest";
      orderBtns.forEach(function (b) {
        if (b.dataset.sort === "best") b.hidden = !toks.length;
        b.setAttribute("aria-pressed", b.dataset.sort === S.sort ? "true" : "false");
      });
      browse.querySelector(".leap-find").classList.toggle("has-best", !!toks.length);
    }
    if (yearSel) { yearSel.value = S.year; yearSel.dispatchEvent(new Event("leap:options")); }
    if (qBox && qBox.value !== S.q && document.activeElement !== qBox) qBox.value = S.q;

    var held = list.contains(document.activeElement) ? document.activeElement : null;   // moving a row drops the focus
    var hits = hitsFor(S, true);
    var per = person ? (S.all ? hits.length : FIRST) : PER_PAGE;
    var pages = person ? 1 : Math.max(1, Math.ceil(hits.length / per));
    S.page = Math.min(Math.max(1, S.page), pages);
    if (showAll) {
      showAll.hidden = S.all || hits.length <= FIRST;
      showAll.textContent = "Show all " + hits.length + " " + noun(hits.length);
    }
    cards.forEach(function (c) { c.el.style.display = "none"; });
    hits.forEach(function (c, i) {
      list.appendChild(c.el);
      if (i < (S.page - 1) * per || i >= S.page * per) return;
      c.el.style.display = "";
      if (c.titleEl) c.titleEl.innerHTML = marked(c.title, toks);
      if (c.authorsEl) c.authorsEl.innerHTML = marked(c.authors, toks);
      if (c.el.classList.contains("leap-story")) {  // the summary and topics are in view: mark them there
        if (c.sayEl) c.sayEl.innerHTML = marked(c.say, toks);
        c.tagEls.forEach(function (a) {
          a.innerHTML = marked(a.dataset.topic, toks);
          if (S.topics.indexOf(a.dataset.topic) !== -1) a.setAttribute("aria-current", "true");
          else a.removeAttribute("aria-current");
        });
        return;
      }
      // a match that is not in the title or the names is shown where it was found
      var extra = c.el.querySelector(".leap-row-match"), why = "";
      if (toks.length && !toks.some(function (t) { return begins(c.w.title, t, loose) || begins(c.w.authors, t, loose); })) {
        if (toks.some(function (t) { return begins(c.w.desc, t, loose); })) why = marked(c.desc, toks);
        else why = "Topic: " + marked(c.topics.filter(function (t) {
          return toks.some(function (k) { return begins(fold(t).split(/[^a-z0-9]+/), k, loose); }); }).join(", "), toks);
      }
      if (why) {
        if (!extra) {
          extra = document.createElement("p"); extra.className = "leap-row-match";
          (c.authorsEl || c.titleEl).insertAdjacentElement("afterend", extra);
        }
        extra.innerHTML = why;
      } else if (extra) extra.remove();
    });

    if (held && held.offsetParent) held.focus({ preventScroll: true });
    drawBrowse(hits);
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
      b.addEventListener("click", function () {
        var at = Array.prototype.indexOf.call(stateEl.querySelectorAll(".leap-pick"), b);
        off(); S.page = 1; changed();
        var left = stateEl.querySelectorAll(".leap-pick");
        if (left.length) left[Math.min(at, left.length - 1)].focus(); else if (qBox) qBox.focus(); else if (topicBtn) topicBtn.focus();
      });
      stateEl.appendChild(b);
    }
    S.topics.slice().forEach(function (t) { chip(t, "the topic " + t, function () { S.topics.splice(S.topics.indexOf(t), 1); }); });
    if (S.year) chip(S.year, "the year " + S.year, function () { S.year = ""; });
    S.terms.slice().forEach(function (t) {
      chip("\u201c" + t + "\u201d", "the search for " + t, function () { S.terms.splice(S.terms.indexOf(t), 1); });
    });
    // what is in the field can be kept as a tag: say so, and let a click do it
    if (qBox && tokens(S.q).length) {
      var k = document.createElement("button");
      k.type = "button"; k.className = "leap-pick leap-pick-keep";
      k.setAttribute("aria-label", "Keep " + S.q.trim() + " as a tag");
      k.innerHTML = "\u201c" + esc(S.q.trim()) + "\u201d<span aria-hidden=\"true\">\u21b5 keep</span>";
      k.addEventListener("click", function () { keep(); qBox.focus(); });
      stateEl.appendChild(k);
    }
    if (loose) {
      var note = document.createElement("span");
      note.className = "leap-state-note"; note.textContent = "No exact match: showing the closest";
      stateEl.appendChild(note);
    }
    var clear = document.createElement("button");
    clear.type = "button"; clear.className = "leap-state-clear"; clear.textContent = "Clear";
    clear.addEventListener("click", function () {
      S.q = ""; S.terms = []; S.topics = []; S.year = ""; S.page = 1; if (qBox) qBox.value = "";
      if (sideFind) { sideFind.value = ""; panelFind.value = ""; }
      changed();
      if (qBox) qBox.focus(); else if (topicBtn) topicBtn.focus();
    });
    stateEl.appendChild(clear);
  }

  // nothing found: say what was asked for, and offer each way of asking for less
  function drawEmpty(n) {
    empty.hidden = n > 0;
    empty.innerHTML = "";
    if (n > 0) return;
    var asked = [];
    var said = S.terms.concat(tokens(S.q).length ? [S.q.trim()] : []);
    if (said.length) asked.push(said.map(function (t) { return "\u201c" + t + "\u201d"; }).join(" and "));
    if (S.topics.length) asked.push("in " + S.topics.join(" and "));
    if (S.year) asked.push("from " + S.year);
    var p = document.createElement("p");
    p.className = "leap-empty-say";
    p.textContent = browse ? "Nothing matches all of that. Take one away and try again."
      : "No " + words[1] + " match " + (asked.join(" ") || "that") + ".";
    empty.appendChild(p);
    var row = document.createElement("div");
    row.className = "leap-empty-ways";
    function way(label, v, apply) {
      var k = hitsFor(v).length;
      if (!k) return;
      var b = document.createElement("button");
      b.type = "button"; b.className = "leap-empty-way";
      b.textContent = label + ": " + k + " " + noun(k);
      b.addEventListener("click", function () {
        apply(); S.page = 1; if (qBox) qBox.value = S.q; changed();
        if (qBox) qBox.focus(); else if (topicBtn) topicBtn.focus();
      });
      row.appendChild(b);
    }
    if (S.year) way("Any year", { q: S.q, terms: S.terms, topics: S.topics, year: "", sort: S.sort }, function () { S.year = ""; });
    S.topics.forEach(function (t) {
      var rest = S.topics.filter(function (x) { return x !== t; });
      way("Without " + t, { q: S.q, terms: S.terms, topics: rest, year: S.year, sort: S.sort }, function () { S.topics = rest; });
    });
    S.terms.forEach(function (t) {
      var rest = S.terms.filter(function (x) { return x !== t; });
      way("Without \u201c" + t + "\u201d", { q: S.q, terms: rest, topics: S.topics, year: S.year, sort: S.sort }, function () { S.terms = rest; });
    });
    if (said.length) way("Without the search", { q: "", terms: [], topics: S.topics, year: S.year, sort: S.sort }, function () { S.q = ""; S.terms = []; });
    way("Everything", { q: "", terms: [], topics: [], year: "", sort: S.sort }, function () { S.q = ""; S.terms = []; S.topics = []; S.year = ""; });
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
    if (S.terms.length) p.push("find=" + S.terms.map(encodeURIComponent).join(","));
    if (S.q.trim()) p.push("q=" + encodeURIComponent(S.q.trim()));
    if (S.topics.length) p.push("topic=" + S.topics.map(leapSlug).join(","));
    if (S.year) p.push("year=" + S.year);
    if (S.sort !== "latest" && S.sort !== "best") p.push("sort=" + S.sort);
    if (S.page > 1) p.push("page=" + S.page);
    if (S.all) p.push("all=1");
    return location.pathname + (p.length ? "?" + p.join("&") : "") + location.hash;
  }
  function push() { try { history.pushState(null, "", address()); } catch (e) { /* no address to keep */ } }
  function replace() { try { history.replaceState(null, "", address()); } catch (e) { /* as above */ } }
  function read() {
    var u = new URLSearchParams(location.search);
    S.q = u.get("q") || "";
    S.terms = (u.get("find") || "").split(",").map(function (t) { return t.trim(); }).filter(function (t) { return tokens(t).length; });
    S.topics = (u.get("topic") || "").split(",").map(function (s) { return bySlug[s]; }).filter(Boolean);
    S.year = u.get("year") || "";
    S.sort = u.get("sort") || "latest";
    S.page = Math.max(1, parseInt(u.get("page") || "1", 10) || 1);
    S.all = u.get("all") === "1";
    if (qBox) qBox.value = S.q;
  }
  function go(n) {
    var inPager = pager.contains(document.activeElement);
    S.page = n; changed();
    // the pager has been redrawn: stay on it, and go back to the top of the list
    if (inPager) { var on = pager.querySelector("[aria-current]"); if (on) on.focus({ preventScroll: true }); }
    toResults();
  }

  var typing = null;
  if (qBox) qBox.addEventListener("input", function () {
    clearTimeout(typing);
    typing = setTimeout(function () { S.q = qBox.value; S.page = 1; changed(true); replace(); }, 120);
  });
  // Enter or a comma keeps what is typed as a tag; Backspace in the empty field takes the last one back
  function keep() {
    clearTimeout(typing);
    var t = qBox.value.replace(/,/g, " ").replace(/\s+/g, " ").trim();
    qBox.value = ""; S.q = "";
    if (tokens(t).length && S.terms.map(fold).indexOf(fold(t)) === -1) S.terms.push(t);
    S.page = 1; changed();
  }
  if (qBox) qBox.addEventListener("keydown", function (e) {
    if (e.key === "Enter" || e.key === ",") { e.preventDefault(); keep(); }
    else if (e.key === "Backspace" && !qBox.value && S.terms.length) { S.terms.pop(); S.page = 1; changed(); }
  });
  if (sortSel) sortSel.addEventListener("change", function () { S.sort = sortSel.value; S.page = 1; changed(); });
  if (yearSel) yearSel.addEventListener("change", function () { S.year = yearSel.value; S.page = 1; changed(); });
  window.addEventListener("popstate", function () { read(); hadBest = false; render(); });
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

// Authors: the cards narrow as you type, by name or by the line under it
// (words typed must each begin a word), twenty-four to a page.
document.addEventListener("DOMContentLoaded", function () {
  var box = document.getElementById("leap-author-search");
  var grid = document.querySelector(".leap-writers");
  if (!box || !grid) return;
  var SIZE = 24, page = 1;
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".leap-writer"));
  function words(t) {
    return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").split(/[^a-z0-9]+/).filter(Boolean);
  }
  var index = cards.map(function (c) { return words(c.dataset.name + " " + c.dataset.say); });
  var empty = document.querySelector(".leap-writers-none");
  var status = document.querySelector("[data-leap-said]");
  var pager = document.createElement("nav");
  pager.className = "leap-pager"; pager.setAttribute("aria-label", "Pages");
  grid.insertAdjacentElement("afterend", pager);

  function draw(say) {
    var q = words(box.value);
    var hits = cards.filter(function (c, i) {
      return q.every(function (w) { return index[i].some(function (x) { return x.indexOf(w) === 0; }); });
    });
    var pages = Math.max(1, Math.ceil(hits.length / SIZE));
    page = Math.min(page, pages);
    cards.forEach(function (c) { c.hidden = true; });
    hits.slice((page - 1) * SIZE, page * SIZE).forEach(function (c) { c.hidden = false; });
    empty.hidden = hits.length > 0;
    if (say && status) status.textContent = hits.length === 1 ? "1 author" : hits.length + " authors";
    pager.textContent = ""; pager.hidden = pages < 2;
    if (pages < 2) return;
    function btn(label, to, cls, host) {
      var b = document.createElement("button");
      b.type = "button"; b.className = cls; b.textContent = label;
      if (to < 1 || to > pages) b.disabled = true;
      else b.addEventListener("click", function () {
        page = to; draw();
        var on = pager.querySelector("[aria-current]"); if (on) on.focus({ preventScroll: true });
        grid.scrollIntoView();
      });
      host.appendChild(b);
      return b;
    }
    btn("\u2190 Previous", page - 1, "leap-pager-step", pager);
    var nums = document.createElement("div"); nums.className = "leap-pager-pages"; pager.appendChild(nums);
    for (var n = 1; n <= pages; n++) {
      var b = btn(String(n), n, "leap-pager-page", nums);
      b.setAttribute("aria-label", "Page " + n);
      if (n === page) b.setAttribute("aria-current", "page");
    }
    btn("Next \u2192", page + 1, "leap-pager-step", pager);
  }
  box.addEventListener("input", function () { page = 1; draw(true); });
  box.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && box.value) { e.preventDefault(); box.value = ""; page = 1; draw(true); }
  });
  draw();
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
