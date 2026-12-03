// Article table of contents — our own component, since Quarto's margin TOC
// auto-collapses whenever a column-screen element (our full-bleed article
// header) occupies the margin column.
// Desktop (>=1440px): fixed right rail with scrollspy.
// Smaller screens: an "On this page" disclosure box above the body.
document.addEventListener("DOMContentLoaded", function () {
  var content = document.querySelector("main.content");
  if (!content || !document.querySelector(".leap-article-header")) return;
  // Quarto puts the anchor id on the wrapping <section>, not the heading
  var heads = Array.prototype.slice.call(content.querySelectorAll("h2, h3"))
    .map(function (h) {
      var sec = h.closest("section");
      return { el: h, id: h.id || (sec ? sec.id : ""),
               level: h.tagName.toLowerCase() };
    })
    .filter(function (h) { return h.id && !h.el.closest(".leap-figure"); });
  if (heads.length < 2) return;

  function buildList() {
    var ul = document.createElement("ul");
    heads.forEach(function (h) {
      var li = document.createElement("li");
      li.className = "leap-toc-" + h.level;
      var a = document.createElement("a");
      a.href = "#" + h.id;
      a.textContent = h.el.textContent;
      li.appendChild(a);
      ul.appendChild(li);
    });
    return ul;
  }

  // Desktop rail
  var rail = document.createElement("nav");
  rail.className = "leap-toc";
  rail.setAttribute("aria-label", "Table of contents");
  rail.innerHTML = '<p class="leap-toc-title">On this page</p>';
  rail.appendChild(buildList());
  document.body.appendChild(rail);

  // Mobile / medium disclosure
  var disc = document.createElement("details");
  disc.className = "leap-toc-mobile";
  disc.innerHTML = "<summary>On this page</summary>";
  disc.appendChild(buildList());
  // after the split article header, before the body
  var header = document.querySelector(".leap-article-header");
  header.insertAdjacentElement("afterend", disc);

  // The rail stays hidden while the title/abstract header is in view and
  // fades in once the reader reaches the article body. IntersectionObserver
  // (not a scroll handler) so it also fires on #fragment jumps and reloads.
  new IntersectionObserver(function (entries) {
    rail.classList.toggle("is-visible", !entries[0].isIntersecting);
  }, { rootMargin: "-110px 0px 0px 0px" }).observe(header);

  // Scrollspy (also re-checks rail visibility as a fallback for
  // environments where IntersectionObserver delivery lags)
  var links = rail.querySelectorAll("a");
  function spy() {
    rail.classList.toggle("is-visible",
      header.getBoundingClientRect().bottom < 110);
    var current = heads[0];
    for (var i = 0; i < heads.length; i++) {
      if (heads[i].el.getBoundingClientRect().top < 140) current = heads[i];
    }
    links.forEach(function (a) {
      a.classList.toggle("is-active",
        a.getAttribute("href") === "#" + current.id);
    });
  }
  document.addEventListener("scroll", spy, { passive: true });
  window.addEventListener("scroll", spy, { passive: true });
  // heartbeat fallback: scroll events are suppressed in some embedded /
  // virtualised contexts; a twice-a-second geometry check costs nothing
  setInterval(spy, 500);
  spy();
});
