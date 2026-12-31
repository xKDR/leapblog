// Homepage hero carousel: rotates the featured-article slides rendered by
// ejs/hero-carousel.ejs. No library. A new slide every 3 seconds; it waits
// while the pointer is over it; a dash jumps to its slide; on a touch screen
// a sideways swipe goes to the next or the previous one.
document.addEventListener("DOMContentLoaded", function () {
  var media = document.querySelector(".leap-hero-media");
  if (!media) return;
  var slides = media.querySelectorAll(".leap-hero-slide");
  var dashes = media.querySelectorAll(".leap-hero-dash");
  if (slides.length < 2) return;
  var i = 0, timer = null;

  function show(n) {
    i = (n + slides.length) % slides.length;
    slides.forEach(function (s, k) { s.classList.toggle("is-on", k === i); });
    dashes.forEach(function (d, k) { d.classList.toggle("is-active", k === i); });
    prefetch(i + 1);
  }
  // slide images are lazy (scripts/optimize-site.py) and a hidden slide's
  // never starts on its own: fetch the next one before it's due
  function prefetch(n) {
    // each slide holds its picture in up to three shapes: only the one in use
    slides[n % slides.length].querySelectorAll("img").forEach(function (im) {
      if (getComputedStyle(im).display !== "none") im.loading = "eager";
    });
  }
  function start() { stop(); timer = setInterval(function () { show(i + 1); }, 3000); }
  function stop() { if (timer) clearInterval(timer); timer = null; }

  dashes.forEach(function (d, k) {
    d.addEventListener("click", function () { stop(); show(k); start(); });
  });
  media.addEventListener("mouseenter", stop);
  media.addEventListener("mouseleave", start);

  // Swipe. The page still scrolls up and down under the finger (touch-action:
  // pan-y in theme/leap.scss); a mostly sideways drag of 40px or more turns
  // the slide, and the tap that a browser may send after it opens nothing.
  var x0 = null, y0 = null, swiped = 0;
  media.addEventListener("touchstart", function (e) {
    if (e.touches.length !== 1) { x0 = null; return; }
    x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; stop();
  }, { passive: true });
  media.addEventListener("touchend", function (e) {
    if (x0 !== null) {
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
      if (Math.abs(dx) >= 40 && Math.abs(dx) > 1.5 * Math.abs(dy)) {
        show(dx < 0 ? i + 1 : i - 1); swiped = Date.now();
      }
    }
    x0 = null; start();
  }, { passive: true });
  media.addEventListener("touchcancel", function () { x0 = null; start(); }, { passive: true });
  media.addEventListener("click", function (e) {
    if (Date.now() - swiped < 500) { e.preventDefault(); e.stopPropagation(); }
  }, true);
  start();
  window.addEventListener("load", function () { prefetch(1); });
});
