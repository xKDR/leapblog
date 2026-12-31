// Highlight-to-share — Figma "Leap Website", node 2096:678.
//
// Select any passage in an article's abstract or body: it is highlighted in
// yellow and a
// black toolbar appears directly above it, flush with where the selection
// starts:  Copy | X | LinkedIn | Share.
//
//   Copy      the passage, followed by a line crediting the article
//   X         opens a post with the passage in quotes and the link
//   LinkedIn  opens LinkedIn's share dialog for the link
//   Share     the device's own share sheet; where there is none, copies the link
//
// The link carries a text fragment (#:~:text=...), so browsers that support
// it open the article scrolled to the passage, highlighted.
// Set up at load, and again for an article unfolded on the home page
// (js/unfold-article.js): inside the element given, nothing else.
(function (setUp) {
  document.addEventListener("DOMContentLoaded", function () { setUp(document.querySelector("main.content")); });
  document.addEventListener("leap:content", function (e) { setUp(e.detail.root); });
})(function (main) {
  var content = main;
  var header = document.querySelector(".leap-article-header");
  if (!content || !(header || content.dataset.leapUrl) || !window.getSelection) return;
  document.body.classList.add("leap-can-highlight");

  var bar = document.createElement("div");
  bar.className = "leap-highlight-bar";
  bar.setAttribute("role", "toolbar");
  bar.setAttribute("aria-label", "Share this passage");
  bar.hidden = true;
  var ACTIONS = [["copy", "Copy"], ["x", "X"], ["linkedin", "LinkedIn"], ["share", "Share"]];
  ACTIONS.forEach(function (a) {
    var b = document.createElement("button");
    b.type = "button";
    b.dataset.action = a[0];
    b.dataset.label = a[1];
    b.textContent = a[1];
    if (a[0] === "x") b.setAttribute("aria-label", "Share on X");
    if (a[0] === "linkedin") b.setAttribute("aria-label", "Share on LinkedIn");
    bar.appendChild(b);
  });
  document.body.appendChild(bar);

  var quote = "";

  // ---- what counts as a passage -------------------------------------------
  function passage() {
    var sel = window.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    var range = sel.getRangeAt(0);
    var node = range.commonAncestorContainer;
    var el = node.nodeType === 1 ? node : node.parentElement;
    // article prose only: not the contents box, code, charts or form fields,
    // and in the title block only the abstract (not the title, date, names)
    if (!el || !content.contains(el)) return null;
    if (el.closest(".leap-toc-mobile, pre, .js-plotly-plot, input, textarea, select, button")) return null;
    if (el.closest(".leap-article-header") && !el.closest(".leap-gist-body")) return null;
    var text = sel.toString().replace(/\s+/g, " ").trim();
    if (text.length < 3) return null;
    return { text: text, range: range };
  }

  // ---- the link back to the passage ---------------------------------------
  function pageUrl() {
    if (content.dataset.leapUrl) return content.dataset.leapUrl;
    var c = document.querySelector('link[rel="canonical"]');
    return (c && c.href) || location.href.split("#")[0];
  }
  function enc(s) { return encodeURIComponent(s).replace(/-/g, "%2D"); }
  function passageUrl(text) {
    var words = text.split(" ");
    // long passages are addressed by their first and last few words
    var frag = words.length > 12
      ? enc(words.slice(0, 5).join(" ")) + "," + enc(words.slice(-5).join(" "))
      : enc(text);
    return pageUrl() + "#:~:text=" + frag;
  }
  function articleTitle() {
    if (content.dataset.leapTitle) return content.dataset.leapTitle;
    var h = header.querySelector("h1");
    return h ? h.textContent.trim() : document.title;
  }

  // ---- show / hide --------------------------------------------------------
  function show() {
    var p = passage();
    if (!p) { hide(); return; }
    quote = p.text;
    var rects = p.range.getClientRects();
    var first = null, last = null;
    for (var i = 0; i < rects.length; i++) {
      if (rects[i].width < 1 || rects[i].height < 1) continue;
      if (!first) first = rects[i];
      last = rects[i];
    }
    if (!first) { hide(); return; }
    bar.hidden = false;
    var w = bar.offsetWidth, h = bar.offsetHeight;
    var nav = document.querySelector("#quarto-header");
    var navBottom = nav ? nav.getBoundingClientRect().bottom : 0;
    // design: sitting on top of the highlight, left edges aligned
    var left = Math.min(Math.max(8, first.left), window.innerWidth - w - 8);
    var top = first.top - h;
    // no room above (or a touch screen, where the system's own selection
    // menu lives above): go underneath the end of the selection instead
    var touch = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
    if (touch || top < navBottom + 4) top = last.bottom + (touch ? 12 : 0);
    bar.style.left = Math.round(left + window.scrollX) + "px";
    bar.style.top = Math.round(top + window.scrollY) + "px";
  }
  function hide() {
    if (bar.hidden) return;
    bar.hidden = true;
    Array.prototype.forEach.call(bar.children, function (b) { b.textContent = b.dataset.label; });
  }

  // Wait until the selection gesture ends, so the bar does not chase the cursor
  var selecting = false, timer = null;
  function later() { clearTimeout(timer); timer = setTimeout(show, 10); }
  document.addEventListener("mousedown", function (e) {
    if (bar.contains(e.target)) return;
    selecting = true; hide();
  });
  document.addEventListener("mouseup", function (e) {
    if (bar.contains(e.target)) return;
    selecting = false; later();
  });
  document.addEventListener("touchend", later, { passive: true });
  document.addEventListener("keyup", function (e) {
    if (e.key === "Escape") { hide(); return; }
    if (e.shiftKey || /^(Arrow|Home|End|Page)/.test(e.key) || e.key === "Shift") later();
  });
  document.addEventListener("selectionchange", function () {
    if (selecting) return;
    if (!passage()) hide(); else later();     // covers touch handles and Select All
  });
  window.addEventListener("resize", hide);

  // Clicking the bar must not clear the selection it belongs to
  bar.addEventListener("mousedown", function (e) { e.preventDefault(); });

  // ---- actions ------------------------------------------------------------
  function copy(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {     // older browsers
      var t = document.createElement("textarea");
      t.value = text; t.setAttribute("readonly", "");
      t.style.position = "fixed"; t.style.opacity = "0";
      document.body.appendChild(t);
      var sel = window.getSelection(), saved = sel.rangeCount ? sel.getRangeAt(0) : null;
      t.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      document.body.removeChild(t);
      if (saved) { sel.removeAllRanges(); sel.addRange(saved); }
      ok ? resolve() : reject(new Error("copy failed"));
    });
  }
  function flash(btn, msg) {
    btn.textContent = msg;
    setTimeout(function () { btn.textContent = btn.dataset.label; }, 1600);
  }
  // an ordinary new tab, as share links open elsewhere (no sized window)
  function popup(url) {
    window.open(url, "_blank", "noopener,noreferrer");
  }

  bar.addEventListener("click", function (e) {
    var btn = e.target.closest("button");
    if (!btn || !quote) return;
    var url = passageUrl(quote), title = articleTitle();
    switch (btn.dataset.action) {
      case "copy":
        copy("“" + quote + "”\n— " + title + ", The Leap Journal\n" + url)
          .then(function () { flash(btn, "Copied"); },
                function () { flash(btn, "Press ⌘C"); });
        break;
      case "x": {
        // leave room for the link (always counted as 23 characters) + quotes
        var max = 280 - 23 - 4;
        var q = quote.length > max ? quote.slice(0, max - 1).replace(/\s+\S*$/, "") + "…" : quote;
        popup("https://x.com/intent/post?text=" + encodeURIComponent("“" + q + "”") +
              "&url=" + encodeURIComponent(url));
        break;
      }
      case "linkedin":
        popup("https://www.linkedin.com/sharing/share-offsite/?url=" + encodeURIComponent(url));
        break;
      case "share":
        if (navigator.share) {
          navigator.share({ title: title, text: "“" + quote + "”", url: url })
            .catch(function () { /* dismissed */ });
        } else {
          copy(url).then(function () { flash(btn, "Link copied"); },
                         function () { flash(btn, "Press ⌘C"); });
        }
        break;
    }
  });
});
