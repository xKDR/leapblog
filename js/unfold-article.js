// The home page: "Continue reading" unfolds the newest article in place.
//
// The link is a plain link to the article, and stays one: without this script,
// if the page cannot be fetched, and on a click that asks for a new tab or
// window, the article's page opens. On a plain click the article's page is
// fetched (once), and its text is put where the opening was. Then the site's
// own scripts are told ("leap:content", with the new element) so that figures,
// tables, charts and formulas work as they do on the article page.
//
// The text ends after the author note and the footnotes. The citation boxes,
// the reference list and what follows an article stay on its own page.
document.addEventListener("DOMContentLoaded", function () {
  var link = document.querySelector("a.leap-continue");
  if (!link || !window.fetch || !window.DOMParser) return;
  var opening = link.closest(".leap-opening");
  var paragraphs = Array.prototype.slice.call(opening.querySelectorAll(":scope > p"));
  var label = link.querySelector(".leap-continue-label");

  var rest = document.createElement("div");
  rest.className = "leap-rest";
  rest.id = "leap-rest";
  rest.hidden = true;
  opening.insertBefore(rest, link);
  link.setAttribute("aria-expanded", "false");
  link.setAttribute("aria-controls", rest.id);

  var text = null, busy = false, isOpen = false;
  // footnotes change the address; Quarto's listing script, which hears that,
  // expects this even where (as here) no list of its own set it up
  window["quarto-listings"] = window["quarto-listings"] || {};

  link.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (isOpen) fold();
    else if (text) unfold();
    else if (!busy) get();
  });

  function get() {
    busy = true;
    var mark = document.createElement("div");
    mark.className = "leap-loading";
    mark.setAttribute("role", "status");
    mark.textContent = "Loading";
    link.insertAdjacentElement("afterend", mark);
    fetch(link.href).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.text().then(function (html) { build(html, r.url); });
    }).then(function () {
      mark.remove();
      busy = false;
      unfold();
    }).catch(function (e) {
      console.warn("The article could not be unfolded:", e);
      location.assign(link.href);
    });
  }

  // ---- the fetched page, cut down to the article's text ----------------------
  function build(html, address) {
    var doc = new DOMParser().parseFromString(html, "text/html");
    var main = doc.querySelector("main.content");
    if (!main) throw new Error("no article text");
    var base = new URL(address, location.href);
    var title = doc.querySelector("h1.title");
    var cite = doc.querySelector(".quarto-appendix-citeas");
    var canonical = doc.querySelector('link[rel="canonical"]');

    main.querySelectorAll(":scope > header").forEach(function (el) { el.remove(); });
    dropReferences(main);
    // of the appendix only the footnotes belong to the text
    var appendix = main.querySelector("#quarto-appendix");
    if (appendix) {
      var notes = appendix.querySelector("section.footnotes");
      if (notes) main.appendChild(notes);
      appendix.remove();
    }
    absolute(main, base);

    text = document.createElement("main");
    text.className = "content leap-unfolded";
    text.dataset.leapUrl = canonical ? canonical.href : base.href;
    text.dataset.leapTitle = title ? title.textContent.trim() : "";
    text.dataset.leapCite = cite ? cite.textContent.replace(/\s+/g, " ").trim() : "";
    Array.prototype.slice.call(main.childNodes).forEach(function (node) {
      text.appendChild(document.importNode(node, true));
    });
    // rules the article page carries in its head
    doc.head.querySelectorAll("style").forEach(function (style) { addStyle(style.textContent); });
  }

  // As js/article-cite.js finds them: what follows the list in the source (an
  // appendix, the note on the author) is text, and stays
  function dropReferences(main) {
    var h = Array.prototype.filter.call(main.querySelectorAll("section > h2"), function (h) {
      return !h.closest("#quarto-appendix") &&
             /^(selected )?(references?|bibliography)\s*:?$/i.test(h.textContent.trim());
    }).pop();
    main.querySelectorAll("#refs").forEach(function (el) { el.remove(); });
    if (!h) return;
    var section = h.parentElement, after = [];
    for (var el = section.nextElementSibling; el && el.id !== "quarto-appendix"; el = el.nextElementSibling) after.push(el);
    var note = section.querySelector(".leap-author-note");
    if (note) after.unshift(note);
    after.forEach(function (el) {
      var t = el.querySelector(":scope > h2");
      if (t && /^acknowledge?ments?\s*:?$/i.test(t.textContent.trim())) el.classList.add("leap-author-note");
      section.parentElement.insertBefore(el, section);
    });
    section.remove();
  }

  // every address as seen from the article's own folder
  function absolute(main, base) {
    function full(value) {
      if (!value || /^(data:|blob:|#)/.test(value)) return value;
      try {
        var u = new URL(value, base);
        return u.origin === location.origin ? u.pathname + u.search + u.hash : u.href;
      } catch (e) { return value; }
    }
    main.querySelectorAll("[src], [poster], [data-full], [data-large], [data], [href]").forEach(function (el) {
      ["src", "poster", "data-full", "data-large", "data", "href", "xlink:href"].forEach(function (name) {
        if (el.hasAttribute(name)) el.setAttribute(name, full(el.getAttribute(name)));
      });
    });
    main.querySelectorAll("[srcset]").forEach(function (el) {
      el.setAttribute("srcset", el.getAttribute("srcset").split(",").map(function (part) {
        var bits = part.trim().split(/\s+/);
        bits[0] = full(bits[0]);
        return bits.join(" ");
      }).join(", "));
    });
    // a link to a place that is not here (the reference list, a citation box)
    // goes to that place on the article's page
    main.querySelectorAll('a[href^="#"]').forEach(function (a) {
      var id = a.getAttribute("href").slice(1);
      try { id = decodeURIComponent(id); } catch (e) {}
      if (id && !main.querySelector('[id="' + id.replace(/["\\]/g, "\\$&") + '"]')) {
        a.setAttribute("href", base.pathname + a.getAttribute("href"));
      }
    });
  }

  // an article's own rules hold inside its text only (:where adds no weight)
  var added = [];
  function scoped(rules) {
    return Array.prototype.map.call(rules, function (rule) {
      if (rule.selectorText !== undefined) {
        var parts = [], depth = 0, from = 0, s = rule.selectorText;
        for (var i = 0; i <= s.length; i++) {
          if (s[i] === "(" || s[i] === "[") depth++;
          else if (s[i] === ")" || s[i] === "]") depth--;
          else if (i === s.length || (s[i] === "," && !depth)) { parts.push(s.slice(from, i).trim()); from = i + 1; }
        }
        var selector = parts.map(function (p) {
          var page = /^((?:html|body|:root)[^\s>+~]*)\s*(.*)$/.exec(p);
          if (!page) return ":where(.leap-unfolded) " + p;
          return page[2] ? page[1] + " :where(.leap-unfolded) " + page[2] : ":where(.leap-unfolded)";
        }).join(", ");
        return selector + rule.cssText.slice(rule.cssText.indexOf("{") - 1);
      }
      if (rule.media) return "@media " + rule.media.mediaText + " {" + scoped(rule.cssRules) + "}";
      return rule.cssText;
    }).join("\n");
  }
  function addStyle(css) {
    if (added.indexOf(css) >= 0) return;
    added.push(css);
    var style = document.createElement("style");
    // the rule that hides formulas until they are typeset names its own reach
    if (css.indexOf("leap-math-wait") >= 0) style.textContent = css;
    else {
      try {
        var sheet = new CSSStyleSheet();
        sheet.replaceSync(css);
        style.textContent = scoped(sheet.cssRules);
      } catch (e) { return; }
    }
    document.head.appendChild(style);
  }

  // ---- unfold and fold ---------------------------------------------------------
  var ready = false;
  function words(p) {
    var copy = p.cloneNode(true);
    copy.querySelectorAll('a.footnote-ref, a[role="doc-noteref"]').forEach(function (a) { a.remove(); });
    copy.querySelectorAll('a[href*="#"]').forEach(function (a) {
      if (/^\s*\[?\d+\]?\s*$/.test(a.textContent)) a.remove();
    });
    return copy.textContent.replace(/\s+/g, "");
  }

  function setUp() {
    ready = true;
    // the article's own styles and scripts, inside its text: the styles held
    // there, the scripts run (a script put in by script does not run by itself)
    text.querySelectorAll("style").forEach(function (style) { addStyle(style.textContent); style.remove(); });
    text.querySelectorAll("script").forEach(function (old) {
      if (old.type && !/^(text\/javascript|application\/javascript|module)$/.test(old.type)) return;
      var script = document.createElement("script");
      Array.prototype.forEach.call(old.attributes, function (a) { script.setAttribute(a.name, a.value); });
      script.async = false;
      script.textContent = old.textContent;
      old.replaceWith(script);
    });
    document.dispatchEvent(new CustomEvent("leap:content", { detail: { root: text } }));
    // the footnote pop-ups, as Quarto sets them on an article page
    if (window.tippy) text.querySelectorAll('a[role="doc-noteref"]').forEach(function (ref) {
      window.tippy(ref, {
        allowHTML: true, maxWidth: 500, delay: 100, arrow: false, interactive: true, interactiveBorder: 10,
        theme: "quarto", placement: "bottom-start",
        appendTo: function (el) { return el.parentElement; },
        content: function () {
          var note = document.getElementById(ref.getAttribute("href").slice(1));
          return note ? note.innerHTML : "";
        }
      });
    });
    var end = document.createElement("p");
    end.className = "leap-rest-end";
    var more = document.createElement("a");
    more.href = link.getAttribute("href");
    more.textContent = "Citation, references and PDF";
    end.appendChild(more);
    var again = document.createElement("button");
    again.type = "button";
    again.className = "leap-fold";
    again.textContent = "Fold the article";
    again.setAttribute("aria-controls", rest.id);
    again.setAttribute("aria-expanded", "true");
    again.addEventListener("click", fold);
    rest.appendChild(end);
    rest.appendChild(again);
  }

  function unfold() {
    var fade = paragraphs[paragraphs.length - 1];
    var was = fade.getBoundingClientRect().top;
    var focused = document.activeElement === link;
    isOpen = true;
    paragraphs.forEach(function (p) { p.hidden = true; });
    rest.hidden = false;
    if (!ready) {
      rest.appendChild(text);
      setUp();
    }
    // the control stays where the reader pressed it: under the paragraph that
    // was fading, now whole, with the rest of the article going on below
    var want = words(fade);
    var here = Array.prototype.find.call(text.querySelectorAll("p"), function (p) { return words(p) === want; });
    if (here) here.insertAdjacentElement("afterend", link);
    else rest.insertBefore(link, text);
    label.textContent = "Fold the article";
    link.setAttribute("aria-expanded", "true");
    if (focused) link.focus({ preventScroll: true });
    // and that paragraph stays where it was on the screen
    window.scrollBy({ top: (here || text).getBoundingClientRect().top - was, behavior: "instant" });
  }

  function fold() {
    isOpen = false;
    rest.hidden = true;
    paragraphs.forEach(function (p) { p.hidden = false; });
    opening.appendChild(link);
    label.textContent = "Continue reading";
    link.setAttribute("aria-expanded", "false");
    link.focus({ preventScroll: true });
    var still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    opening.scrollIntoView({ behavior: still ? "instant" : "smooth", block: "start" });
  }
});
