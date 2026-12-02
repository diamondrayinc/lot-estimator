/* Lot & Material Estimator math. Runs only in your browser: no network requests, no storage, no cookies.
   Mirrors src/calc.py. Data comes from window.LE_DATA (built from src/materials.json). Estimates only. */
(function () {
  "use strict";
  var D = window.LE_DATA; if (!D) return;
  var MATS = {}; D.materials.forEach(function (m) { MATS[m.id] = m; });
  var EPS = 1e-9;
  function num(x) {
    var t = String(x == null ? "" : x).replace(/,/g, "").trim();
    if (!/^[+-]?(\d+\.?\d*|\.\d+)$/.test(t)) return null;
    var v = parseFloat(t); return v >= 0 ? v : null;
  }
  function clamp(v, lo, hi, d) { if (v === null || v === undefined) return d; return Math.max(lo, Math.min(hi, v)); }
  function r2(x) { return Math.floor(x * 100 + EPS + 0.5) / 100; }
  function r1(x) { return Math.floor(x * 10 + EPS + 0.5) / 10; }
  function fmt(x, dp) {
    if (dp === undefined) dp = 2;
    var p = Math.pow(10, dp), v = Math.floor(Math.abs(x) * p + EPS + 0.5) / p;
    var whole = Math.floor(v + EPS), frac = Math.round((v - whole) * p);
    if (frac >= p) { whole += 1; frac = 0; }
    var t = String(whole).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    if (frac) { var f = String(frac); while (f.length < dp) f = "0" + f; t += "." + f.replace(/0+$/, ""); }
    return (x < 0 && (whole || frac) ? "-" : "") + t;
  }
  function plural(n, one, many) { return n === 1 ? one : many; }
  function up(x) { return x > 0 ? Math.ceil(x - EPS) : 0; }
  function areaFrom(s) {
    var shape = s.shape || "rect";
    if (shape === "rect") return (num(s.len) || 0) * (num(s.wid) || 0);
    if (shape === "circle") { var d = num(s.dia) || 0; return Math.PI * d * d / 4; }
    if (shape === "tri") return (num(s.base) || 0) * (num(s.height) || 0) / 2;
    return num(s.area) || 0;
  }
  function defaults(m) {
    var d = {shape: "rect", len: "20", wid: "10", dia: "", base: "", height: "", area: "", waste: "10"};
    if (m.kind === "bulk" || m.kind === "concrete") {
      d.depth = String(m.depth); d.density = String(m.density);
      m.bags.forEach(function (b, i) { d["pp" + i] = String(b.perPallet); });
    }
    if (m.kind === "concrete") { d.len = "10"; d.wid = "10"; d.waste = "5"; }
    if (m.kind === "sod") { d.len = "50"; d.wid = "20"; d.roll = String(m.rollSqFt); d.spallet = String(m.palletSqFt); }
    if (m.kind === "pavers") { d.len = "12"; d.wid = "12"; d.pl = String(m.paverL); d.pw = String(m.paverW); d.ppallet = String(m.palletSqFt); d.basein = String(m.baseIn); d.sandin = String(m.sandIn); }
    return d;
  }
  function wholePallets(x) { var n = up(x); return n + " whole " + plural(n, "pallet", "pallets"); }
  function compute(mid, s) {
    var m = MATS[mid]; if (!m) return {error: "unknown material"};
    var notes = [];
    var area = clamp(areaFrom(s), 0, 10000000, 0);
    var waste = clamp(num(s.waste), 0, 50, 10), f = 1 + waste / 100;
    var out = {material: mid, kind: m.kind, area: r1(area), waste: r2(waste), areaW: r1(area * f), rows: []}, rows = out.rows;
    if (area <= 0) notes.push("Enter the size of the area, or draw it on the map.");
    var depth = 0;
    if (m.kind === "bulk" || m.kind === "concrete") {
      depth = clamp(num(s.depth), 0, 120, m.depth);
      var dens = clamp(num(s.density), 0.05, 5, m.density);
      var cuft = area * depth / 12 * f, yd3 = cuft / 27;
      rows.push(["Volume", fmt(cuft, 1) + " cu ft"]);
      rows.push(["Cubic yards", fmt(yd3) + " cu yd"]);
      rows.push(["Whole cubic yards to order (rounded up)", fmt(up(yd3), 0) + " cu yd"]);
      rows.push(["Weight (tons)", fmt(yd3 * dens) + " tons at " + fmt(dens) + " tons per cu yd"]);
      m.bags.forEach(function (b, i) {
        var pp = clamp(num(s["pp" + i]), 1, 500, b.perPallet), n = up(cuft / b.cuft);
        rows.push([b.label, fmt(n, 0) + " " + plural(n, "bag", "bags")]);
        rows.push(["Pallets of " + b.label.split(" (")[0] + "s (" + fmt(pp, 0) + " per pallet)", fmt(n / pp) + " pallets (" + wholePallets(n / pp) + ")"]);
      });
      if (depth <= 0) notes.push("Enter a depth greater than zero.");
      out.depth = r2(depth); out.density = r2(dens); out.cuft = r1(cuft); out.yd3 = r2(yd3); out.tons = r2(yd3 * dens);
    } else if (m.kind === "sod") {
      var roll = clamp(num(s.roll), 1, 1000, m.rollSqFt), pal = clamp(num(s.spallet), 10, 5000, m.palletSqFt), sq = area * f;
      rows.push(["Sod to order", fmt(sq, 1) + " sq ft"]);
      rows.push(["Sod rolls (" + fmt(roll, 1) + " sq ft each)", fmt(up(sq / roll), 0) + " " + plural(up(sq / roll), "roll", "rolls")]);
      rows.push(["Pallets (" + fmt(pal, 1) + " sq ft each)", fmt(sq / pal) + " pallets (" + wholePallets(sq / pal) + ")"]);
      out.sqft = r1(sq); out.rolls = up(sq / roll); out.pallets = up(sq / pal);
    } else if (m.kind === "pavers") {
      var pl = clamp(num(s.pl), 1, 60, m.paverL), pw = clamp(num(s.pw), 1, 60, m.paverW), ppal = clamp(num(s.ppallet), 1, 1000, m.palletSqFt);
      var bi = clamp(num(s.basein), 0, 24, m.baseIn), si = clamp(num(s.sandin), 0, 6, m.sandIn), sq2 = area * f;
      var per = 144 / (pl * pw), cnt = up(sq2 * per), byd = sq2 * bi / 12 / 27, syd = sq2 * si / 12 / 27;
      rows.push(["Paver area to order", fmt(sq2, 1) + " sq ft"]);
      rows.push(["Pavers (" + fmt(pl) + " x " + fmt(pw) + " in, about " + fmt(per) + " per sq ft)", fmt(cnt, 0) + " pavers"]);
      rows.push(["Pallets (" + fmt(ppal, 1) + " sq ft each)", fmt(sq2 / ppal) + " pallets (" + wholePallets(sq2 / ppal) + ")"]);
      rows.push(["Crushed stone base (" + fmt(bi) + " in)", fmt(byd) + " cu yd, about " + fmt(byd * m.baseDensity) + " tons"]);
      rows.push(["Bedding sand (" + fmt(si) + " in)", fmt(syd) + " cu yd, about " + fmt(syd * m.sandDensity) + " tons"]);
      out.sqft = r1(sq2); out.pavers = cnt; out.pallets = up(sq2 / ppal); out.baseYd3 = r2(byd); out.sandYd3 = r2(syd);
    }
    out.notes = notes.concat(["Estimate only. Waste of " + fmt(waste) + "% is included. Confirm quantities with your supplier before you order."]);
    out.summary = m.name + ": " + fmt(area, 1) + " sq ft" + ((m.kind === "bulk" || m.kind === "concrete") ? " at " + fmt(depth) + " in deep" : "") + ", plus " + fmt(waste) + "% waste.";
    return out;
  }
  /* Geodesic area of a lat/lng ring in square meters (same spherical formula Leaflet.draw uses). */
  function ringAreaM2(pts) {
    var R = 6378137, d2r = Math.PI / 180, a = 0, n = pts.length;
    if (n < 3) return 0;
    for (var i = 0; i < n; i++) {
      var p1 = pts[i], p2 = pts[(i + 1) % n];
      a += ((p2[1] - p1[1]) * d2r) * (2 + Math.sin(p1[0] * d2r) + Math.sin(p2[0] * d2r));
    }
    return Math.abs(a * R * R / 2);
  }
  window.LE = {compute: compute, defaults: defaults, fmt: fmt, num: num, ringAreaM2: ringAreaM2, SQFT_PER_M2: 10.763910416709722, MATS: MATS};
})();
