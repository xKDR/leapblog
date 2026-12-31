// Chart tooltip — Figma "Leap Website", Desktop "Highlighted" (2187:489) and
// Mobile "Data" (2191:1472).
//
// Line charts use Plotly's unified hover: one box listing every series at
// the hovered x, with a vertical rule through the plot. Plotly draws that
// box in SVG, which cannot take the design (square swatches, hard 2px
// shadow, fixed padding). So Plotly's own box is hidden and this script
// draws an HTML one from it: same title, same "name : value" lines (so
// Plotly's number formatting is kept), each with its series colour.
// theme/leap.scss (section 6h) styles it and the rule.
//
// Charts without a unified hover (bars, scatter, heatmaps) keep Plotly's
// own hover label.
// Set up at load, and again for an article unfolded on the home page
// (js/unfold-article.js): inside the element given, nothing else.
(function (setUp) {
  document.addEventListener("DOMContentLoaded", function () { setUp(document.querySelector("main.content")); });
  document.addEventListener("leap:content", function (e) { setUp(e.detail.root); });
})(function (main) {
  var plots = main ? main.querySelectorAll(".plotly-graph-div") : [];
  if (!plots.length) return;

  function colourOf(row) {
    // the legend-style sample Plotly draws beside each line of the box
    var marks = row.querySelectorAll(".legendlines path, .legendpoints path, .legendsymbols path, .layers path");
    for (var i = 0; i < marks.length; i++) {
      var cs = getComputedStyle(marks[i]);
      if (cs.stroke && cs.stroke !== "none" && parseFloat(cs.strokeWidth) > 0 &&
          parseFloat(cs.strokeOpacity) !== 0) return cs.stroke;
      if (cs.fill && cs.fill !== "none" && parseFloat(cs.fillOpacity) !== 0) return cs.fill;
    }
    return "currentColor";
  }

  function attach(div) {
    if (div._leapTip || typeof div.on !== "function") return;
    var tip = document.createElement("div");
    tip.className = "leap-chart-tip";
    tip.hidden = true;
    tip.setAttribute("aria-hidden", "true");   // the chart's data is in the article and the CSV
    div.appendChild(tip);
    div._leapTip = tip;
    var last = { x: 0, y: 0 };
    div.addEventListener("pointermove", function (e) {
      var r = div.getBoundingClientRect();
      last = { x: e.clientX - r.left, y: e.clientY - r.top };
    });

    div.on("plotly_hover", function (ev) {
      var box = div.querySelector(".hoverlayer g.legend");
      if (!box) { tip.hidden = true; div.classList.remove("leap-tip-on"); return; }
      var title = box.querySelector(".legendtitletext");
      var html = title ? '<div class="leap-chart-tip-title"></div>' : "";
      var rows = box.querySelectorAll("g.traces");
      tip.innerHTML = html + Array.prototype.map.call(rows, function () {
        return '<div class="leap-chart-tip-row"><span class="leap-chart-tip-key"></span><span class="leap-chart-tip-text"></span></div>';
      }).join("");
      if (title) tip.firstChild.textContent = title.textContent;
      Array.prototype.forEach.call(rows, function (row, i) {
        var el = tip.querySelectorAll(".leap-chart-tip-row")[i];
        var txt = row.querySelector(".legendtext");
        el.querySelector(".leap-chart-tip-key").style.background = colourOf(row);
        // a hover template with line breaks arrives as one <tspan> per line
        var lines = txt ? txt.querySelectorAll("tspan.line") : [];
        var out = el.querySelector(".leap-chart-tip-text");
        if (lines.length > 1) {
          Array.prototype.forEach.call(lines, function (l) {
            var d = document.createElement("span");
            d.textContent = l.textContent;
            out.appendChild(d);
          });
        } else out.textContent = txt ? txt.textContent : "";
      });
      div.classList.add("leap-tip-on");
      tip.hidden = false;

      // beside the rule: 20px to its right (Figma), or to its left when
      // there is no room; level with the pointer, kept inside the chart
      var pt = ev.points && ev.points[0], x = last.x;
      if (pt && pt.xaxis && typeof pt.xaxis.d2p === "function") {
        var px = pt.xaxis.d2p(pt.x);
        if (isFinite(px)) x = pt.xaxis._offset + px;
      }
      var w = tip.offsetWidth, h = tip.offsetHeight;
      var left = x + 20;
      if (left + w > div.clientWidth - 4) left = x - 20 - w;
      if (left < 4) left = Math.max(4, Math.min(div.clientWidth - w - 4, x + 8));
      var top = Math.max(4, Math.min(div.clientHeight - h - 4, last.y - h / 2));
      tip.style.left = Math.round(left) + "px";
      tip.style.top = Math.round(top) + "px";
    });
    div.on("plotly_unhover", function () {
      tip.hidden = true;
      div.classList.remove("leap-tip-on");
    });
  }

  // charts are drawn as they scroll into view (js/lazy-load.js): attach when
  // Plotly has taken a chart over
  Array.prototype.forEach.call(plots, function (div) {
    attach(div);
    if (div._leapTip) return;
    var mo = new MutationObserver(function () {
      if (typeof div.on === "function") { attach(div); mo.disconnect(); }
    });
    mo.observe(div, { attributes: true, attributeFilter: ["class"], childList: true });
  });
});
