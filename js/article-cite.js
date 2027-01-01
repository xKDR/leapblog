// The end of an article: how to cite it, then its references.
//
//   1. Two copyable boxes after the last paragraph of text, before the
//      references: the formatted citation and the BibTeX entry.
//   2. The reference list, folded away until the reader clicks its heading.
//
// Quarto writes both citations (`citation:` in posts/_metadata.yml) from the
// article's own title, authors, date and URL, into a "Citation" block in the
// appendix. Without JavaScript they stay at the end of the article and the
// references stay open.
//
// Author notes that follow the references in the source are marked
// `::: {.leap-author-note}` so they stay visible when the list is folded.
// Sections that follow the references are moved above the list in the same way.
document.addEventListener("DOMContentLoaded", function () {
  var content = document.querySelector("main.content");
  if (!content || !document.querySelector(".leap-article-header")) return;
  var refs = foldReferences();
  var block = document.getElementById("quarto-citation");
  if (!block) return;

  // ---- the reference list -------------------------------------------------
  // Its section keeps its id (the contents box links to it); the heading
  // becomes the button that opens it.
  function foldReferences() {
    var h = Array.prototype.filter.call(content.querySelectorAll("section > h2"), function (h) {
      return !h.closest("#quarto-appendix") &&
             /^(selected )?(references?|bibliography)\s*:?$/i.test(h.textContent.trim());
    }).pop();
    if (!h) return null;
    var section = h.parentElement;
    // Whatever the article has after its references (an appendix, a note on
    // the authors, acknowledgments) belongs to the text too: it goes above the
    // list, in the article's own order. Acknowledgments and the like are set
    // as the closing author note is.
    var rest = [];
    for (var el = section.nextElementSibling; el && el.id !== "quarto-appendix"; el = el.nextElementSibling) {
      if (!/^(SCRIPT|STYLE|TEMPLATE)$/.test(el.tagName)) rest.push(el);
    }
    rest.forEach(function (el) {
      var title = el.querySelector(":scope > h2");
      if (title && /^acknowledge?ments?\s*:?$/i.test(title.textContent.trim())) el.classList.add("leap-author-note");
      section.insertAdjacentElement("beforebegin", el);
    });
    // The author note is written after the references in some articles. It
    // belongs to the text: it goes above the list (and so above the citation
    // boxes, which are placed just before the list), never after or inside it.
    var note = section.querySelector(".leap-author-note");
    if (note) section.insertAdjacentElement("beforebegin", note);
    var fold = document.createElement("details");
    fold.className = "leap-refs";
    var summary = document.createElement("summary");
    var list = document.createElement("div");
    list.className = "leap-refs-list";
    summary.appendChild(h);
    while (section.firstChild) list.appendChild(section.firstChild);
    fold.appendChild(summary); fold.appendChild(list);
    section.appendChild(fold);

    // a link to the list, or to an entry in it, opens it
    function openFor(hash) {
      var id = "";
      try { id = decodeURIComponent((hash || "").slice(1)); } catch (e) { return; }
      var target = id && document.getElementById(id);
      if (!target || !section.contains(target)) return;
      fold.open = true;
      target.scrollIntoView();
    }
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest('a[href^="#"]');
      if (a) openFor(a.getAttribute("href"));
    });
    window.addEventListener("hashchange", function () { openFor(location.hash); });
    openFor(location.hash);
    // printed pages carry the whole list
    var wasOpen = false;
    window.addEventListener("beforeprint", function () { wasOpen = fold.open; fold.open = true; });
    window.addEventListener("afterprint", function () { fold.open = wasOpen; });
    return section;
  }

  // the boxes go before the references, or at the end of the text
  var cite = document.createElement("div");
  cite.className = "leap-cite";
  cite.id = "cite-this-article";        // the contents box links here (js/article-toc.js)
  function place() {
    var end = refs || document.getElementById("quarto-appendix");
    if (end) end.insertAdjacentElement("beforebegin", cite);
    else content.appendChild(cite);
    // nothing else in the appendix (no footnotes): drop the empty block
    var appendix = document.getElementById("quarto-appendix");
    if (appendix && !appendix.children.length) appendix.remove();
  }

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
    btn.innerHTML = '<span role="status"></span><img src="/assets/icons/copy.svg" width="24" height="24" alt="">';
    var text = btn.querySelector("span");
    btn.addEventListener("click", function () {
      copyText(getText()).then(function () {
        text.textContent = "Copied";
      }, function () {
        text.textContent = "Select and copy";
      }).then(function () {
        setTimeout(function () {
          text.textContent = "";
        }, 1800);
      });
    });
    row.appendChild(k); row.appendChild(btn);
    return row;
  }

  // ---- the citation --------------------------------------------------------
  var citeAs = block.querySelector(".quarto-appendix-citeas");
  if (citeAs) {
    var box = document.createElement("div");
    box.className = "leap-cite-box";
    var p = document.createElement("p");
    p.className = "leap-cite-text";
    p.innerHTML = citeAs.innerHTML;
    var citation = function () { return p.textContent.replace(/\s+/g, " ").trim(); };
    box.appendChild(head("Cite this article", "citation", citation));
    // the "Cite" button beside "Download PDF" copies the same citation
    var quick = document.querySelector(".leap-article-header .leap-cite-btn");
    if (quick) {
      var quickTimer = null;
      quick.hidden = false;
      quick.title = "Copy the citation";
      quick.innerHTML = '<span role="status">Cite</span>';
      quick.addEventListener("click", function () {
        copyText(citation()).then(function () {
          quick.firstChild.textContent = "Copied";
        }, function () {                          // could not copy: show it instead
          cite.scrollIntoView();
        }).then(function () {
          clearTimeout(quickTimer);
          quickTimer = setTimeout(function () { quick.firstChild.textContent = "Cite"; }, 1800);
        });
      });
    }
    box.appendChild(p);
    cite.appendChild(box);
    // it has moved: drop the appendix copy and its label
    var label = citeAs.previousElementSibling;
    if (label && label.classList.contains("quarto-appendix-secondary-label")) label.remove();
    citeAs.remove();
  }

  // ---- the BibTeX entry ----------------------------------------------------
  var pre = block.querySelector("pre.quarto-appendix-bibtex");
  if (!pre) {
    if (cite.firstChild) place();
    return;
  }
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
  cite.appendChild(card);
  block.remove();
  place();
});
