// Sort-by / Tags controls for listing pages (Figma "Articles" screen).
// Works on the DOM the EJS row template renders; no library.
document.addEventListener("DOMContentLoaded", function () {
  var list = document.querySelector(".leap-row-list");
  var sortSel = document.getElementById("leap-sort");
  var tagSel = document.getElementById("leap-tags");
  if (!list || !sortSel || !tagSel) return;
  var cards = Array.prototype.slice.call(list.querySelectorAll(".leap-row-card"));

  // Populate the Tags dropdown from the cards' categories
  var tags = {};
  cards.forEach(function (c) {
    (c.dataset.tags || "").split("|").forEach(function (t) { if (t) tags[t] = true; });
  });
  Object.keys(tags).sort().forEach(function (t) {
    var o = document.createElement("option");
    o.value = t; o.textContent = t;
    tagSel.appendChild(o);
  });

  function apply() {
    var tag = tagSel.value;
    cards.forEach(function (c) {
      var has = !tag || (c.dataset.tags || "").split("|").indexOf(tag) !== -1;
      c.style.display = has ? "" : "none";
    });
    var sorted = cards.slice().sort(function (a, b) {
      switch (sortSel.value) {
        case "oldest": return Date.parse(a.dataset.date) - Date.parse(b.dataset.date);
        case "title":  return a.dataset.title < b.dataset.title ? -1 : 1;
        default:       return Date.parse(b.dataset.date) - Date.parse(a.dataset.date);
      }
    });
    sorted.forEach(function (c) { list.appendChild(c); });
    leapCount();
  }
  sortSel.addEventListener("change", apply);
  tagSel.addEventListener("change", apply);
});

// Author search (Figma "Authors" screen): filters the card grid by name or
// designation as you type.
document.addEventListener("DOMContentLoaded", function () {
  var box = document.getElementById("leap-author-search");
  var grid = document.querySelector(".leap-author-grid");
  if (!box || !grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll(".leap-author-card"));
  var empty = document.querySelector(".leap-search-empty");
  box.addEventListener("input", function () {
    var q = box.value.trim().toLowerCase(), shown = 0;
    cards.forEach(function (c) {
      var hit = !q || c.textContent.toLowerCase().indexOf(q) !== -1;
      c.style.display = hit ? "" : "none";
      if (hit) shown++;
    });
    if (empty) empty.hidden = shown > 0;
    leapCount();
  });
});

// Section masthead (theme/partials/title-block.html and the section pages).
// The bar under the band says how many things the page lists: "11 articles",
// or "3 of 11 articles" while a topic filter or a search is narrowing it.
function leapCount() {
  var el = document.querySelector("[data-leap-count]");
  if (!el) return;
  var words = el.getAttribute("data-leap-count").split("|");
  var cards = document.querySelectorAll(".leap-row-card, .leap-author-card");
  var total = cards.length, shown = 0;
  Array.prototype.forEach.call(cards, function (c) { if (c.style.display !== "none") shown++; });
  var noun = total === 1 ? words[0] : words[1];
  el.textContent = (shown === total ? total : shown + " of " + total) + " " + noun;
}
document.addEventListener("DOMContentLoaded", function () {
  leapCount();
  // the bar that links the pages written for authors marks the one you are on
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
    Array.prototype.forEach.call(sel.options, function (o, i) {
      var li = document.createElement("li");
      li.className = "leap-menu-item"; li.id = list.id + "-" + i;
      li.setAttribute("role", "option"); li.textContent = o.textContent;
      list.appendChild(li); items.push(li);
    });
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
    sync();
  });
  document.addEventListener("mousedown", function (e) {
    if (open && !open.wrap.contains(e.target)) open.hide();
  });
});
