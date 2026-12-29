// Homepage hero carousel: rotates the featured-article slides rendered by
// ejs/hero-carousel.ejs. No library; pauses on hover; dashes jump.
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
  function start() { timer = setInterval(function () { show(i + 1); }, 6000); }
  function stop() { if (timer) clearInterval(timer); }

  dashes.forEach(function (d, k) {
    d.addEventListener("click", function () { stop(); show(k); start(); });
  });
  media.addEventListener("mouseenter", stop);
  media.addEventListener("mouseleave", start);
  start();
  window.addEventListener("load", function () { prefetch(1); });
});
