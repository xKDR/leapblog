// The end of an article: how to cite it, then its references.
//
// In this order:
//   1. The journal's small mark and the note on the author, closing the text.
//   2. The reference list, folded away until the reader clicks its heading.
//   3. Two copyable boxes: the formatted citation and the BibTeX entry.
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
  var notes = [];                      // on the author, and acknowledgments
  var MARK = '<svg class="leap-end-mark" aria-hidden="true" width="26" height="28.5" viewBox="0 0 48.83 53.53">' +
    '<path fill="#FFCE00" d="M0 4.87h4.88v48.65H0zM0 48.66l4.88 4.87L34.17 4.87 29.29 0zM7.32 21.89l4.88 4.87-7.32 26.76L0 48.66zM29.29 38.93l4.88 4.86-29.29 9.73L0 48.66zM0 48.66l34.17-29.2 4.88 4.87L4.88 53.52zM0 48.66h48.83v4.86H0z"/>' +
    '<path fill="currentColor" d="M0 4.87h4.88v4.86H0zM29.29 0h4.88v4.87h-4.88zM7.32 21.89h4.88v4.87H7.32zM29.29 38.93h4.89v4.86h-4.89zM34.17 19.46h4.88v4.87h-4.88zM43.95 48.66h4.88v4.86h-4.88z"/></svg>';
  var refs = foldReferences();
  var block = document.getElementById("quarto-citation");
  if (!block) return;

  // a note on the author, or a section of acknowledgments (set the same way)
  function isNote(el) {
    var title = el.querySelector(":scope > h2");
    if (title && /^acknowledge?ments?\s*:?$/i.test(title.textContent.trim())) el.classList.add("leap-author-note");
    return el.classList.contains("leap-author-note");
  }

  // ---- the reference list -------------------------------------------------
  // Its section keeps its id (the contents box links to it); the heading
  // becomes the button that opens it.
  function foldReferences() {
    var h = Array.prototype.filter.call(content.querySelectorAll("section > h2"), function (h) {
      return !h.closest("#quarto-appendix") &&
             /^(selected )?(references?|bibliography|sources)\s*:?$/i.test(h.textContent.trim());
    }).pop();
    if (!h) return null;
    var section = h.parentElement;
    // Whatever the article has after its references (an appendix, say) belongs
    // to the text: it goes above the list, in the article's own order. A note
    // on the author, or acknowledgments, is left for endOfArticle to place
    // under the list.
    var rest = [];
    for (var el = section.nextElementSibling; el && el.id !== "quarto-appendix"; el = el.nextElementSibling) {
      if (!/^(SCRIPT|STYLE|TEMPLATE)$/.test(el.tagName)) rest.push(el);
    }
    rest.forEach(function (el) {
      if (isNote(el)) notes.push(el);
      else section.insertAdjacentElement("beforebegin", el);
    });
    // the author note is written after the references in some articles
    var inside = section.querySelector(".leap-author-note");
    if (inside) notes.unshift(inside);
    notes.forEach(function (el) { el.remove(); });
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
    function openFor(hash, clicked) {
      var id = "";
      try { id = decodeURIComponent((hash || "").slice(1)); } catch (e) { return; }
      var target = id && document.getElementById(id);
      if (!target || !section.contains(target)) return;
      fold.open = true;
      // a contents link has scrolled there itself (js/article-toc.js)
      if (!clicked) target.scrollIntoView();
    }
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest('a[href^="#"]');
      if (a) openFor(a.getAttribute("href"), e.defaultPrevented);
    });
    window.addEventListener("hashchange", function () { openFor(location.hash); });
    openFor(location.hash);
    // printed pages carry the whole list
    var wasOpen = false;
    window.addEventListener("beforeprint", function () { wasOpen = fold.open; fold.open = true; });
    window.addEventListener("afterprint", function () { fold.open = wasOpen; });
    return section;
  }

  // The end of the article, in this order: the text and its footnotes, the
  // mark with the note on the author, the references, then the citation boxes
  var cite = document.createElement("div");
  cite.className = "leap-cite";
  cite.id = "cite-this-article";        // the contents box links here (js/article-toc.js)
  function place() {
    var appendix = document.getElementById("quarto-appendix");
    // a note written before the references, at the very end of the text
    var end = refs ? refs.previousElementSibling : content.lastElementChild;
    while (end && (end === appendix || /^(SCRIPT|STYLE|TEMPLATE)$/.test(end.tagName))) end = end.previousElementSibling;
    while (end) {
      var before = end.previousElementSibling;
      if (isNote(end)) { end.remove(); notes.unshift(end); }
      else {
        // ... or closing the last section
        var last = end.tagName === "SECTION" && end.lastElementChild;
        if (last && isNote(last)) { last.remove(); notes.unshift(last); }
        break;
      }
      end = before;
    }
    // nothing else in the appendix (no footnotes): drop the empty block
    if (appendix && !appendix.children.length) appendix.remove();
    else if (appendix) content.appendChild(appendix);
    // acknowledgments, which have a heading, stay a section of the text
    var end = document.createElement("div");
    end.className = "leap-end";
    end.innerHTML = MARK + "<div></div>";
    notes.forEach(function (el) {
      if (el.tagName === "SECTION") content.appendChild(el);
      else end.lastChild.appendChild(el);
    });
    content.appendChild(end);
    if (refs) content.appendChild(refs);
    content.appendChild(cite);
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
    // "Cite this Article" beside "Download PDF" copies the same citation.
    // Without this script it is a plain link to the citation.
    var link = document.querySelector(".leap-article-header .leap-cite-btn");
    if (link) {
      var quick = document.createElement("button");
      quick.type = "button";
      quick.className = link.className;
      quick.title = "Copy the citation";
      quick.innerHTML = link.innerHTML;
      // both words stand in one place, so the button keeps its width
      var words = quick.querySelector(".leap-cite-words");
      words.insertAdjacentHTML("beforeend", '<span class="leap-cite-done" aria-hidden="true">Copied</span>');
      var status = document.createElement("span");
      status.className = "visually-hidden";
      status.setAttribute("role", "status");
      link.replaceWith(quick);
      quick.insertAdjacentElement("afterend", status);
      var quickTimer = null;
      quick.addEventListener("click", function () {
        copyText(citation()).then(function () {
          quick.classList.add("is-copied");
          status.textContent = "Copied";
        }, function () {                          // could not copy: show it instead
          cite.scrollIntoView();
        }).then(function () {
          clearTimeout(quickTimer);
          quickTimer = setTimeout(function () {
            quick.classList.remove("is-copied");
            status.textContent = "";
          }, 1800);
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
  var row = head("BibTeX", "BibTeX entry", function () { return entry + "\n"; });
  card.appendChild(row);
  // On a phone the entry is folded, and its name opens it (the stylesheet
  // shows the button there and the plain label on a computer)
  var open = document.createElement("button");
  open.type = "button";
  open.className = "leap-bib-open";
  open.setAttribute("aria-expanded", "false");
  open.setAttribute("aria-controls", "leap-bib-entry");
  open.innerHTML = 'BibTeX<svg aria-hidden="true" width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M1 1l5 5 5-5"/></svg>';
  open.addEventListener("click", function () {
    open.setAttribute("aria-expanded", card.classList.toggle("is-open") ? "true" : "false");
  });
  row.insertBefore(open, row.firstChild);
  pre.id = "leap-bib-entry";
  var quartoBtn = pre.querySelector(".code-copy-button");
  if (quartoBtn) quartoBtn.remove();              // one Copy button, ours
  pre.classList.remove("code-with-copy");
  card.appendChild(pre);
  cite.appendChild(card);
  block.remove();
  place();
});
