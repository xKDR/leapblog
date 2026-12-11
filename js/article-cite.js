// Citing an article — two copyable boxes on every article page.
//
//   1. The formatted citation, in a box under the author names (above the
//      abstract).
//   2. The BibTeX entry, in a code box at the end of the article.
//
// Quarto writes both (`citation:` in posts/_metadata.yml) from the article's
// own title, authors, date and URL, into a "Citation" block in the appendix.
// This script moves the formatted citation up into the header and dresses
// the BibTeX entry as the site's code card. Without JavaScript both simply
// stay at the end of the article, still readable and selectable.
document.addEventListener("DOMContentLoaded", function () {
  var header = document.querySelector(".leap-article-header-text");
  var block = document.getElementById("quarto-citation");
  if (!header || !block) return;

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {     // older browsers
      var t = document.createElement("textarea");
      t.value = text; t.setAttribute("readonly", "");
      t.style.position = "fixed"; t.style.opacity = "0";
      document.body.appendChild(t);
      t.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(t);
      ok ? resolve() : reject(new Error("copy failed"));
    });
  }

  // label on the left, Copy button on the right (the code card's head row)
  function head(label, what, getText) {
    var row = document.createElement("div");
    row.className = "leap-cite-head";
    var k = document.createElement("span");
    k.className = "leap-kicker";
    k.textContent = label;
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "leap-copy-btn";
    btn.setAttribute("aria-label", "Copy " + what);
    btn.innerHTML = '<i class="bi bi-clipboard" aria-hidden="true"></i><span>Copy</span>';
    var icon = btn.querySelector("i"), text = btn.querySelector("span");
    btn.addEventListener("click", function () {
      copyText(getText()).then(function () {
        icon.className = "bi bi-check2"; text.textContent = "Copied";
      }, function () {
        text.textContent = "Select and copy";
      }).then(function () {
        setTimeout(function () {
          icon.className = "bi bi-clipboard"; text.textContent = "Copy";
        }, 1800);
      });
    });
    row.appendChild(k); row.appendChild(btn);
    return row;
  }

  // ---- 1. the citation, under the authors ---------------------------------
  var citeAs = block.querySelector(".quarto-appendix-citeas");
  if (citeAs) {
    var box = document.createElement("div");
    box.className = "leap-cite-box";
    var p = document.createElement("p");
    p.className = "leap-cite-text";
    p.innerHTML = citeAs.innerHTML;
    box.appendChild(head("Cite this article", "citation", function () {
      return p.textContent.replace(/\s+/g, " ").trim();
    }));
    box.appendChild(p);
    var after = header.querySelector(".leap-authors") ||
                header.querySelector(".leap-subtitle") ||
                header.querySelector("h1.title");
    if (after) after.insertAdjacentElement("afterend", box);
    else header.insertBefore(box, header.firstChild);
    // it now lives in the header: drop the appendix copy and its label
    var label = citeAs.previousElementSibling;
    if (label && label.classList.contains("quarto-appendix-secondary-label")) label.remove();
    citeAs.remove();
  }

  // ---- 2. the BibTeX entry, at the end ------------------------------------
  var pre = block.querySelector("pre.quarto-appendix-bibtex");
  if (!pre) return;
  var code = pre.querySelector("code") || pre;
  // Tidy the entry: the abstract makes it unwieldy, and classic BibTeX
  // styles read `year`, not biblatex's `date`
  var entry = code.textContent
    .replace(/^\s*abstract\s*=\s*\{[\s\S]*?\}\s*,?\s*\n(?=\s*(\w+\s*=|\}))/m, "")
    .replace(/^(\s*)date\s*=\s*\{(\d{4})([^}]*)\},?\s*$/m, function (m, sp, y) {
      return sp + "year = {" + y + "},\n" + m;
    })
    .replace(/,\s*\n\}\s*$/, "\n}")
    .trim();
  code.textContent = entry;

  var card = document.createElement("section");
  card.className = "leap-bibtex";
  card.id = "cite-bibtex";
  card.setAttribute("aria-label", "BibTeX entry for this article");
  card.appendChild(head("BibTeX", "BibTeX entry", function () { return entry + "\n"; }));
  var quartoBtn = pre.querySelector(".code-copy-button");
  if (quartoBtn) quartoBtn.remove();              // one Copy button, ours
  pre.classList.remove("code-with-copy");
  card.appendChild(pre);
  block.replaceWith(card);
});
