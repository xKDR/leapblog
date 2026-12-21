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
document.addEventListener("DOMContentLoaded", function () {
  var main = document.querySelector("main.content");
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

  // ---- column widths --------------------------------------------------------
  // In the design the short columns hug their text and the first column
  // takes what is left. That only works when every cell fits on one line:
  // try it, and fall back to wrapped cells when the table would overflow.
  function fit() {
    cards.forEach(function (c) {
      var table = c.body && c.body.querySelector("table");
      if (!table) return;
      c.card.classList.add("is-hug");
      var cs = getComputedStyle(c.body);
      var room = c.body.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
      if (table.scrollWidth > Math.ceil(room) + 1) c.card.classList.remove("is-hug");
    });
  }
  fit();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  var timer;
  window.addEventListener("resize", function () {
    clearTimeout(timer);
    timer = setTimeout(fit, 150);
  });
});
