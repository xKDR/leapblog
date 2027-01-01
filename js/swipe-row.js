// After an article, on a phone: "Recommended articles" is a row to swipe, with
// two buttons in its heading. Without this script it still swipes.
document.addEventListener("DOMContentLoaded", function () {
  var block = document.querySelector(".leap-after-recommended");
  if (!block) return;
  var head = block.querySelector(".leap-after-head"), row = block.querySelector(".leap-card-grid");
  if (!head || !row || row.children.length < 2) return;
  var still = window.matchMedia("(prefers-reduced-motion: reduce)");

  var box = document.createElement("div");
  box.className = "leap-swipe-buttons";
  function button(name, path, way) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = "leap-swipe-button";
    b.setAttribute("aria-label", name);
    b.innerHTML = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.3"><path d="' + path + '"/></svg>';
    b.addEventListener("click", function () {
      var step = row.children[1].offsetLeft - row.children[0].offsetLeft;
      row.scrollBy({ left: way * step, behavior: still.matches ? "instant" : "smooth" });
    });
    box.appendChild(b);
    return b;
  }
  var back = button("Previous article", "M15 9H3M8 4L3 9l5 5", -1);
  var on = button("Next article", "M3 9h12M10 4l5 5-5 5", 1);
  head.appendChild(box);

  // greyed at either end (still focusable, so the keyboard keeps its place);
  // the row itself takes the keyboard only while it scrolls
  function ends() {
    var most = row.scrollWidth - row.clientWidth;
    back.setAttribute("aria-disabled", row.scrollLeft <= 4 ? "true" : "false");
    on.setAttribute("aria-disabled", row.scrollLeft >= most - 4 ? "true" : "false");
    if (most > 4) {
      row.setAttribute("tabindex", "0");
      row.setAttribute("role", "region");
      row.setAttribute("aria-label", "Recommended articles, slides sideways");
    } else ["tabindex", "role", "aria-label"].forEach(function (a) { row.removeAttribute(a); });
  }
  row.addEventListener("scroll", ends, { passive: true });
  window.addEventListener("resize", ends);
  ends();
});
