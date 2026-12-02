/* Lot & Material Estimator page wiring. No network requests, no storage, no cookies. Uses window.LE from calc.js. */
(function () {
  "use strict";
  var LE = window.LE, sec = document.querySelector("[data-calc]");
  if (!LE || !sec) return;
  function $(id) { return document.getElementById(id); }
  var FIELDS = ["len", "wid", "dia", "base", "height", "area", "depth", "density", "waste", "roll", "spallet", "pl", "pw", "ppallet", "basein", "sandin"];
  var matSel = $("m-material"), shapeSel = $("m-shape");
  function mat() { return LE.MATS[matSel.value]; }
  function state() {
    var s = {shape: shapeSel.value === "map" ? "area" : shapeSel.value};
    FIELDS.forEach(function (k) { var el = $("m-" + k); if (el) s[k] = el.value; });
    var pp = sec.querySelectorAll("[data-pp]");
    for (var i = 0; i < pp.length; i++) s["pp" + pp[i].getAttribute("data-pp")] = pp[i].value;
    return s;
  }
  function clear(el) { while (el.firstChild) el.removeChild(el.firstChild); }
  function render() {
    var r = LE.compute(matSel.value, state());
    $("m-summary").textContent = r.summary;
    var tb = $("m-rows"); clear(tb);
    r.rows.forEach(function (row) {
      var tr = document.createElement("tr"), th = document.createElement("th"), td = document.createElement("td");
      th.scope = "row"; th.textContent = row[0]; td.textContent = row[1]; tr.appendChild(th); tr.appendChild(td); tb.appendChild(tr);
    });
    var ul = $("m-notes"); clear(ul);
    r.notes.forEach(function (n) { var li = document.createElement("li"); li.textContent = n; ul.appendChild(li); });
  }
  function showGroups() {
    var m = mat(), shape = shapeSel.value;
    var gs = sec.querySelectorAll("[data-shape]");
    for (var i = 0; i < gs.length; i++) gs[i].hidden = gs[i].getAttribute("data-shape").split(" ").indexOf(shape) < 0;
    var ks = sec.querySelectorAll("[data-kind]");
    for (var j = 0; j < ks.length; j++) ks[j].hidden = ks[j].getAttribute("data-kind").split(" ").indexOf(m.kind) < 0;
    if (shape === "map" && window.LE_MAP) window.LE_MAP.open();
  }
  function buildPallets() {
    var m = mat(), box = $("m-pps"); clear(box);
    m.bags.forEach(function (b, i) {
      var lab = document.createElement("label"), inp = document.createElement("input");
      lab.htmlFor = "m-pp" + i; lab.textContent = b.label.split(" (")[0] + "s per pallet";
      inp.type = "text"; inp.inputMode = "decimal"; inp.id = "m-pp" + i; inp.autocomplete = "off"; inp.value = String(b.perPallet); inp.setAttribute("data-pp", String(i));
      box.appendChild(lab); box.appendChild(inp);
    });
    $("m-ppwrap").hidden = m.bags.length === 0;
  }
  function onMaterial() {
    var m = mat(), d = LE.defaults(m);
    ["depth", "density", "roll", "spallet", "pl", "pw", "ppallet", "basein", "sandin"].forEach(function (k) { var el = $("m-" + k); if (el && d[k] !== undefined) el.value = d[k]; });
    $("m-hint").textContent = m.depthHint || "";
    $("m-dnote").textContent = m.densityNote || "";
    buildPallets(); showGroups(); render();
  }
  sec.addEventListener("input", function (ev) { if (ev.target !== matSel && ev.target !== shapeSel) render(); });
  matSel.addEventListener("change", onMaterial);
  shapeSel.addEventListener("change", function () { showGroups(); render(); });
  var pb = $("m-print");
  if (pb) pb.addEventListener("click", function () { window.print(); });
  window.LE_setArea = function (sqft) { $("m-area").value = sqft > 0 ? LE.fmt(sqft, 1).replace(/,/g, "") : ""; render(); };
  var stamp = $("m-date"); if (stamp) stamp.textContent = new Date().toLocaleDateString("en-US", {year: "numeric", month: "long", day: "numeric"});
  showGroups(); render();
  sec.setAttribute("data-ready", "1");
})();
