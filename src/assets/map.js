/* Map drawing for the Lot & Material Estimator. Loads nothing until you choose "Draw on a map".
   Map tiles come from OpenStreetMap's tile servers (attribution shown on the map; usage policy: https://operations.osmfoundation.org/policies/tiles/).
   Address search sends only the text you type, on button press, to OpenStreetMap's Nominatim service (max one request per click,
   no autocomplete; policy: https://operations.osmfoundation.org/policies/nominatim/). Nothing is sent to us. No storage, no cookies. */
(function () {
  "use strict";
  var map = null, pts = [], shape = null, dots = null;
  var NOMINATIM = "https://nominatim.openstreetmap.org/search";
  function $(id) { return document.getElementById(id); }
  function stat(t) { var s = $("m-mapstat"); if (s) s.textContent = t; }
  function redraw() {
    if (!map) return;
    if (shape) { map.removeLayer(shape); shape = null; }
    dots.clearLayers();
    pts.forEach(function (p) { window.L.circleMarker(p, {radius: 5, weight: 2, color: "#7a4a12", fillColor: "#f3c27a", fillOpacity: 1}).addTo(dots); });
    if (pts.length >= 3) shape = window.L.polygon(pts, {color: "#7a4a12", weight: 3, fillOpacity: 0.25}).addTo(map);
    else if (pts.length === 2) shape = window.L.polyline(pts, {color: "#7a4a12", weight: 3}).addTo(map);
    var sqft = 0, per = 0;
    if (pts.length >= 3) {
      sqft = window.LE.ringAreaM2(pts.map(function (p) { return [p.lat, p.lng]; })) * window.LE.SQFT_PER_M2;
      for (var i = 0; i < pts.length; i++) per += map.distance(pts[i], pts[(i + 1) % pts.length]);
    }
    if (window.LE_setArea) window.LE_setArea(sqft);
    if (pts.length < 3) stat(pts.length ? "Keep clicking corners. At least 3 points make an area." : "Click the corners of your area on the map, in order. Zoom in for accuracy.");
    else stat("Drawn area: about " + window.LE.fmt(sqft, 0) + " sq ft, perimeter about " + window.LE.fmt(per * 3.280839895, 0) + " ft (" + pts.length + " points). Estimate only.");
  }
  function open() {
    if (map || !window.L) { if (map) map.invalidateSize(); return; }
    var el = $("m-map"); if (!el) return;
    map = window.L.map(el, {center: [39.5, -98.35], zoom: 4, maxZoom: 19});
    window.L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    map.attributionControl.setPrefix('<a href="https://leafletjs.com">Leaflet</a>');
    dots = window.L.layerGroup().addTo(map);
    map.on("click", function (ev) { pts.push(ev.latlng); redraw(); });
    redraw();
  }
  function go() {
    var q = ($("m-q").value || "").trim(), btn = $("m-go");
    if (!q || !map) return;
    btn.disabled = true; stat("Searching OpenStreetMap...");
    var url = NOMINATIM + "?format=jsonv2&limit=1&countrycodes=us&q=" + encodeURIComponent(q);
    fetch(url, {headers: {"Accept": "application/json"}, credentials: "omit", referrerPolicy: "strict-origin-when-cross-origin"})
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (j) {
        if (j && j.length) { map.setView([parseFloat(j[0].lat), parseFloat(j[0].lon)], 19); stat("Found. Now click the corners of your area."); }
        else stat("No match. Try a fuller address, or pan and zoom the map by hand.");
      })
      .catch(function () { stat("Search isn't available right now. Pan and zoom the map by hand."); })
      .then(function () { setTimeout(function () { btn.disabled = false; }, 1500); });
  }
  function locate() {
    if (!map || !navigator.geolocation) return;
    stat("Asking your browser for your location...");
    navigator.geolocation.getCurrentPosition(function (p) { map.setView([p.coords.latitude, p.coords.longitude], 19); stat("Centered on your location. Click the corners of your area."); },
      function () { stat("Location not available. Search or pan the map instead."); }, {enableHighAccuracy: false, timeout: 10000, maximumAge: 60000});
  }
  function wire() {
    var b;
    if ((b = $("m-go"))) b.addEventListener("click", go);
    if ((b = $("m-q"))) b.addEventListener("keydown", function (ev) { if (ev.key === "Enter") { ev.preventDefault(); go(); } });
    if ((b = $("m-locate"))) b.addEventListener("click", locate);
    if ((b = $("m-undo"))) b.addEventListener("click", function () { pts.pop(); redraw(); });
    if ((b = $("m-clear"))) b.addEventListener("click", function () { pts = []; redraw(); });
  }
  window.LE_MAP = {open: open};
  wire();
  var shapeSel = $("m-shape"); if (shapeSel && shapeSel.value === "map") open();
})();
