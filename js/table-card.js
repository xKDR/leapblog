// Table cards — Figma "Leap Website", Desktop, "Table" (2184:276; in the
// article frame: 2187:321).
//
// Quarto renders a captioned table as
//
//   <div id="tbl-x" class="quarto-float">
//     <figure class="quarto-float-tbl">
//       <figcaption>Table 1: The caption</figcaption>
//       <div aria-describedby="…"><table>…</table></div>
//     </figure>
//   </div>
//   <p>Sources: …</p>                      (optional, written under the table)
//
// The design is one card in three bands: a title band ("TABLE 1" above the
// caption), the table, and a sources band. This script marks up those
// bands; theme/leap.scss (section 6g) styles them. Without it the table
// still reads: caption, table, sources line.
//
// A table too wide for its place has its type and cell padding stepped down
// until it fits, to a floor of 12px. If it still does not fit it scrolls
// sideways, shows a fade on the side that has more, and takes the keyboard's
// focus so the arrow keys can scroll it. Tables with no caption have no card
// and get the same treatment. A word is never broken to make a table fit, a
// short figure or year range is not wrapped, and the caption of a table that
// scrolls stands still above it.
// Set up at load, and again for an article unfolded on the home page
// (js/unfold-article.js): inside the element given, nothing else.
(function (setUp) {
  document.addEventListener("DOMContentLoaded", function () { setUp(document.querySelector("main.content")); });
  document.addEventListener("leap:content", function (e) { setUp(e.detail.root); });
})(function (main) {
  if (!main) return;

  var cards = [];
  main.querySelectorAll("figure.quarto-float-tbl").forEach(function (fig) {
    // the figure itself carries .quarto-float too: the card is the wrapper
    // div (it holds the #tbl- id that cross-references point at)
    var card = (fig.parentElement && fig.parentElement.closest(".quarto-float")) || fig;
    if (card.classList.contains("leap-table-card") || !fig.querySelector("table")) return;
    card.classList.add("leap-table-card");

    // ---- title band: "Table 1" label + the caption ------------------------
    var cap = fig.querySelector("figcaption");
    if (cap) {
      cap.classList.add("leap-table-head");
      var title = document.createElement("span");
      title.className = "leap-table-title";
      while (cap.firstChild) title.appendChild(cap.firstChild);
      // Quarto writes the number as leading text: "Table 1: " (nbsp inside)
      var first = title.firstChild;
      var m = first && first.nodeType === 3 &&
        /^\s*(Table\s+[\w.\-]+)\s*[:.]\s*/.exec(first.nodeValue);
      if (m) {
        first.nodeValue = first.nodeValue.slice(m[0].length);
        var label = document.createElement("span");
        label.className = "leap-table-label";
        label.textContent = m[1].replace(/\s+/g, " ");
        cap.appendChild(label);
      }
      cap.appendChild(title);
      if (fig.firstElementChild !== cap) fig.insertBefore(cap, fig.firstChild);
    }

    // ---- the table --------------------------------------------------------
    var body = Array.prototype.find.call(fig.children, function (el) {
      return el !== cap && el.querySelector && (el.matches("table") || el.querySelector("table"));
    });
    if (body && body.matches("table")) {          // bare table: give it a band
      var wrap = document.createElement("div");
      fig.insertBefore(wrap, body);
      wrap.appendChild(body);
      body = wrap;
    }
    if (body) body.classList.add("leap-table-body");

    // ---- sources band: the "Sources: …" / "Note: …" line under the table ---
    var next = card.nextElementSibling;
    if (next && next.tagName === "P" &&
        /^\s*(sources?|notes?)\s*:/i.test(next.textContent)) {
      var notes = document.createElement("div");
      notes.className = "leap-table-notes";
      // authors often wrap the line in [ … ]{.small}: the band sets the size
      var only = next.children.length === 1 && next.firstElementChild;
      var from = only && only.matches("span.small") &&
        only.textContent.trim() === next.textContent.trim() ? only : next;
      while (from.firstChild) notes.appendChild(from.firstChild);
      fig.appendChild(notes);
      next.remove();
      card.classList.add("has-notes");
    }
    cards.push({ card: card, body: body });
  });

  // ---- every table gets a box that can say it scrolls --------------------
  // The fades sit on the outer box, which stays still; the inner one scrolls.
  // A card's scroller is its table band.
  var boxes = [];
  function wrapUp(view, table, name) {
    var box = document.createElement("div");
    box.className = "leap-scroll";
    view.parentNode.insertBefore(box, view);
    box.appendChild(view);
    var item = { box: box, view: view, table: table, name: name, width: -1 };
    view.addEventListener("scroll", function () { edges(item); }, { passive: true });
    boxes.push(item);
    return item;
  }
  cards.forEach(function (c) {
    var table = c.body && c.body.querySelector("table");
    if (!table) return;
    // the label and the title, with a space between them
    var parts = c.card.querySelectorAll(".leap-table-label, .leap-table-title");
    var name = Array.prototype.map.call(parts, function (el) { return el.textContent; }).join(": ");
    c.item = wrapUp(c.body, table, name);
  });
  // tables with no card (no caption, or one written by hand). Chart cards, code line numbers and
  // tables within tables look after themselves.
  main.querySelectorAll("table").forEach(function (table) {
    if (table.closest(".leap-table-card, .leap-figure, div.sourceCode, pre, .dataTables_wrapper") ||
        table.parentElement.closest("table")) return;
    var view = document.createElement("div");
    view.className = "leap-scroll-view";
    table.parentNode.insertBefore(view, table);
    view.appendChild(table);
    var cap = table.querySelector(":scope > caption");
    var item = wrapUp(view, table, cap ? cap.textContent : "");
    item.box.classList.add("is-plain");       // set in the cards' type
    item.cap = cap;
  });

  // ---- what may wrap in a cell ----------------------------------------------
  // a cell that is one short token ("2015-16", "12.5%") stays on one line; a
  // long web address is the one thing that may break anywhere
  boxes.forEach(function (item) {
    item.table.querySelectorAll("th, td").forEach(function (cell) {
      if (/^\S{1,12}$/.test(cell.textContent.trim())) cell.classList.add("leap-token");
    });
    item.table.querySelectorAll("a").forEach(function (a) {
      if (/^\s*(https?:\/\/|www\.)\S+\s*$/.test(a.textContent)) a.classList.add("leap-address");
    });
  });
  // up to four columns, some of them sentences: on a phone such a table wraps
  // to the screen rather than keep every cell on one line
  function isProse(table) {
    var columns = Math.max.apply(null, Array.prototype.map.call(table.rows, function (row) {
      return Array.prototype.reduce.call(row.cells, function (n, c) { return n + c.colSpan; }, 0);
    }));
    return columns <= 4 && Array.prototype.some.call(table.querySelectorAll("tbody td"), function (td) {
      return td.textContent.trim().length > 25;
    });
  }
  var narrow = window.matchMedia("(max-width: 991.98px)");


  // ---- column widths --------------------------------------------------------
  // In the design the short columns hug their text and the first column
  // takes what is left. That only works when every cell fits on one line:
  // try it, and fall back to wrapped cells when the table would overflow.
  function fit() {
    boxes.forEach(shrink.reset);
    cards.forEach(function (c) {
      var table = c.body && c.body.querySelector("table");
      if (!table) return;
      c.card.classList.toggle("leap-wrap", narrow.matches && isProse(table));
      c.card.classList.add("is-hug");
      var cs = getComputedStyle(c.body);
      var room = c.body.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      if (table.scrollWidth > Math.ceil(room) + 1) c.card.classList.remove("is-hug");
    });
    boxes.forEach(shrink);
  }

  // ---- fit first ------------------------------------------------------------
  var FLOOR = 12;
  function over(item) { return item.view.scrollWidth - item.view.clientWidth > 1; }
  function room(item) {
    var cs = getComputedStyle(item.view);
    return item.view.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
  }
  // real measurement at each half pixel of type; the side padding of the
  // cells narrows with it, from the design's 10px towards 6px
  function shrink(item) {
    if (!item.view.clientWidth) return;           // hidden: measured when shown
    var table = item.table;
    if (over(item)) {
      // on phones a card's cells never wrap, so one long sentence can make a
      // table many screens wide: hold it to two screens and let cells wrap
      if (table.getBoundingClientRect().width > 2 * room(item)) table.style.width = 2 * room(item) + "px";
      var from = parseFloat(getComputedStyle(table).fontSize);
      for (var size = from; over(item) && size > FLOOR; ) {
        size = Math.max(FLOOR, size - 0.5);
        var k = from > FLOOR ? (size - FLOOR) / (from - FLOOR) : 0;
        table.classList.add("leap-fit");
        table.style.fontSize = size + "px";
        table.style.lineHeight = "1.25";
        table.style.setProperty("--fit-pad", (6 + 4 * k).toFixed(1) + "px");
      }
      // a few pixels short at the floor: take the last of them from the padding
      if (over(item)) table.style.setProperty("--fit-pad", "4px");
    }
    var scrolls = over(item);
    if (scrolls) {
      item.view.tabIndex = 0;
      item.view.setAttribute("role", "region");
      var name = item.name.replace(/\s+/g, " ").trim();
      item.view.setAttribute("aria-label", (name || "Table") + " (scrolls sideways)");
    } else {
      ["tabindex", "role", "aria-label"].forEach(function (a) { item.view.removeAttribute(a); });
    }
    if (scrolls && item.cap) lift(item);
    edges(item);
  }
  // A caption inside a scrolling table is as wide as the table and scrolls
  // away with it: its words move to a line of their own above the box.
  var captions = 0;
  function lift(item) {
    var line = document.createElement("div");
    line.className = "leap-caption";
    line.id = "leap-caption-" + (++captions);
    while (item.cap.firstChild) line.appendChild(item.cap.firstChild);
    item.cap.hidden = true;
    item.box.parentNode.insertBefore(line, item.box);
    item.table.setAttribute("aria-labelledby", line.id);
    item.line = line;
  }
  shrink.reset = function (item) {
    item.table.classList.remove("leap-fit");
    item.table.style.fontSize = item.table.style.lineHeight = item.table.style.width = "";
    item.table.style.removeProperty("--fit-pad");
    if (item.line) {                           // the caption goes back first
      while (item.line.firstChild) item.cap.appendChild(item.line.firstChild);
      item.cap.hidden = false;
      item.table.removeAttribute("aria-labelledby");
      item.line.remove();
      item.line = null;
    }
  };
  // which sides have more to see
  function edges(item) {
    var v = item.view, more = v.scrollWidth - v.clientWidth;
    item.box.classList.toggle("can-left", more > 1 && v.scrollLeft > 1);
    item.box.classList.toggle("can-right", more > 1 && v.scrollLeft < more - 1);
  }

  fit();
  var timer;
  function later() {
    clearTimeout(timer);
    timer = setTimeout(fit, 150);
  }
  window.addEventListener("resize", later);
  // a weight or face can arrive after the first measurement
  if (document.fonts) {
    if (document.fonts.ready) document.fonts.ready.then(fit);
    if (document.fonts.addEventListener) document.fonts.addEventListener("loadingdone", later);
  }
  // a table's place can change without the window: a fold opening, the
  // contents column arriving. Only a change of width counts.
  if (window.ResizeObserver) {
    var seen = new ResizeObserver(function (list) {
      list.forEach(function (e) {
        var item = boxes.filter(function (b) { return b.box === e.target; })[0];
        var w = Math.round(e.contentRect.width);
        if (item && item.width !== w) {
          if (item.width !== -1) later();
          item.width = w;
        }
      });
    });
    boxes.forEach(function (b) { seen.observe(b.box); });
  }
});
