// Sort-by / Tags controls for listing pages (Figma "Articles" screen).
// Works on the DOM the EJS row template renders; no library.
document.addEventListener("DOMContentLoaded", function () {
  var list = document.querySelector(".leap-row-list");
  var sortSel = document.getElementById("leap-sort");
  var tagSel = document.getElementById("leap-tags");
  if (!list || !sortSel || !tagSel) return;
  var cards = Array.prototype.slice.call(list.querySelectorAll(".leap-row-card"));

  // Populate the Tags dropdown from the cards' categories
  var tags = {};
  cards.forEach(function (c) {
    (c.dataset.tags || "").split("|").forEach(function (t) { if (t) tags[t] = true; });
  });
  Object.keys(tags).sort().forEach(function (t) {
    var o = document.createElement("option");
    o.value = t; o.textContent = t;
    tagSel.appendChild(o);
  });

  function apply() {
    var tag = tagSel.value;
    cards.forEach(function (c) {
      var has = !tag || (c.dataset.tags || "").split("|").indexOf(tag) !== -1;
      c.style.display = has ? "" : "none";
    });
    var sorted = cards.slice().sort(function (a, b) {
      switch (sortSel.value) {
        case "oldest": return Date.parse(a.dataset.date) - Date.parse(b.dataset.date);
        case "title":  return a.dataset.title < b.dataset.title ? -1 : 1;
        default:       return Date.parse(b.dataset.date) - Date.parse(a.dataset.date);
      }
    });
    sorted.forEach(function (c) { list.appendChild(c); });
  }
  sortSel.addEventListener("change", apply);
  tagSel.addEventListener("change", apply);
});
