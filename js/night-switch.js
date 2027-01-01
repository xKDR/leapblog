// The light / night switch in the header.
//
// Quarto draws the switch and remembers the reader's choice; its look (a square
// box, the sun or the moon on yellow) is in theme/leap.scss, sections 15h and 18e. This
// file only tells a screen reader what it is: a switch called "Night mode"
// that is on or off. Quarto marks the dark state with the class "alternate".
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll(".quarto-color-scheme-toggle").forEach(function (a) {
    function say() { a.setAttribute("aria-checked", a.classList.contains("alternate") ? "true" : "false"); }
    a.setAttribute("role", "switch");
    a.setAttribute("aria-label", "Night mode");
    a.setAttribute("title", "Switch between light and night mode");
    say();
    new MutationObserver(say).observe(a, { attributes: true, attributeFilter: ["class"] });
    // a switch answers the space bar as well as Enter
    a.addEventListener("keydown", function (e) {
      if (e.key === " " || e.key === "Spacebar") { e.preventDefault(); a.click(); }
    });
  });
});
