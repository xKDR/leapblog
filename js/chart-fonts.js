// Plotly lays out its legend and tick labels by measuring text when the
// chart is first drawn — usually before the webfonts (Public Sans) arrive,
// so labels get measured in the fallback face and then overlap or clip.
// Redraw every chart once the fonts are in.
(function () {
  if (!document.fonts || !document.fonts.ready) return;
  function redraw() {
    if (!window.Plotly) return;
    document.querySelectorAll(".js-plotly-plot").forEach(function (el) {
      try { window.Plotly.redraw(el); } catch (e) { /* never break a page */ }
    });
  }
  window.addEventListener("load", function () {
    document.fonts.load('600 12px "Public Sans"').then(function () {
      return document.fonts.ready;
    }).then(redraw, redraw);
  });
})();
