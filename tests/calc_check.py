#!/usr/bin/env python3
"""Headless Chrome check of the estimator: window.LE.compute must equal src/calc.py for every material across many scenarios;
the server-rendered default table on every calculator page must equal what the JS renders; UI flows (material, shape, inputs)
update the table to the Python result; the map area formula matches a flat-earth check on a small lot; no console errors (CSP);
no requests to other hosts until the map is opened; no cookies or storage written.
Usage: python3 tests/calc_check.py [base_url]  (default http://127.0.0.1:8811)"""
import itertools, json, math, os, sys
from urllib.parse import urlparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import calc as C
from playwright.sync_api import sync_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8811").rstrip("/")
host = urlparse(BASE).netloc
fails = []

def scenarios(m):
    out = []
    base = C.defaults(m)
    shapes = [dict(shape="rect", len="20", wid="10"), dict(shape="rect", len="13.5", wid="7.25"), dict(shape="circle", dia="12"), dict(shape="tri", base="30", height="11"),
              dict(shape="area", area="1,250"), dict(shape="area", area="0"), dict(shape="area", area="abc"), dict(shape="rect", len="-5", wid="10")]
    for sh, waste in itertools.product(shapes, ["0", "5", "10", "15.5", "99", ""]):
        s = dict(base, **sh, waste=waste)
        if m["kind"] in ("bulk", "concrete"):
            for depth, dens in [("3", ""), ("4", "1.4"), ("0", "x"), ("2.5", "0.01"), ("200", "9")]:
                out.append(dict(s, depth=depth, density=dens))
            out.append(dict(s, **{f"pp{i}": "7" for i in range(len(m["bags"]))}))
        elif m["kind"] == "sod":
            for roll, pal in [("10", "500"), ("16", "540"), ("0", "x"), ("450", "450")]:
                out.append(dict(s, roll=roll, spallet=pal))
        else:
            for pl, pw, pp, bi, si in [("8", "4", "100", "4", "1"), ("12", "12", "120", "6", "1"), ("6", "9", "x", "0", "0"), ("100", "0", "5000", "30", "9")]:
                out.append(dict(s, pl=pl, pw=pw, ppallet=pp, basein=bi, sandin=si))
    return out
def norm(x): return json.loads(json.dumps(x))

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = b.new_context(); pg = ctx.new_page()
    errs, foreign = [], []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda ex: errs.append(str(ex)))
    pg.on("request", lambda r: foreign.append(r.url) if urlparse(r.url).netloc != host else None)
    def table(): return pg.eval_on_selector_all("#m-rows tr", "rs => rs.map(r => Array.from(r.children).map(c => c.textContent))")
    def notes(): return pg.eval_on_selector_all("#m-notes li", "ls => ls.map(l => l.textContent)")

    paths = ["/", "/measure-on-a-map/"] + [f"/{m['slug']}/" for m in C.DATA["materials"]]
    for path in paths:
        pg.goto(BASE + path, wait_until="domcontentloaded")
        server, ssum, snotes = table(), pg.text_content("#m-summary"), notes()
        pg.wait_for_selector("[data-calc][data-ready='1']")
        if (table(), pg.text_content("#m-summary"), notes()) != (server, ssum, snotes): fails.append(f"server render differs from JS render on {path}")
        if path != "/measure-on-a-map/" and foreign: fails.append(f"requests to other hosts before the map was opened on {path}: {foreign[:3]}")
        foreign.clear()
    n = 0
    for m in C.DATA["materials"]:
        for s in scenarios(m):
            js = pg.evaluate("([k, s]) => window.LE.compute(k, s)", [m["id"], s])
            py = norm(C.compute(m["id"], s)); n += 1
            if js != py: fails.append(f"JS != Python for {m['id']} {s}: {js} vs {py}"); break
    # cross-material: defaults of one material computed as another
    for a, bb in itertools.product(C.MATS, C.MATS):
        s = C.defaults(C.MATS[a]); n += 1
        if pg.evaluate("([k, s]) => window.LE.compute(k, s)", [bb, s]) != norm(C.compute(bb, s)): fails.append(f"cross {a}->{bb} mismatch")
    print(f"compared {n} scenarios")

    # UI flow on the concrete page
    pg.goto(BASE + "/concrete-calculator/"); pg.wait_for_selector("[data-ready='1']")
    pg.fill("#m-len", "6"); pg.fill("#m-wid", "10"); pg.fill("#m-depth", "4"); pg.fill("#m-waste", "0")
    want = C.compute("concrete", dict(C.defaults(C.MATS["concrete"]), len="6", wid="10", depth="4", waste="0"))
    if table() != want["rows"]: fails.append(f"UI concrete flow: {table()} vs {want['rows']}")
    if "34 bags" not in json.dumps(table()): fails.append("60 sq ft x 4 in should need 34 x 80 lb bags (QUIKRETE check)")
    pg.select_option("#m-material", "sod"); pg.fill("#m-len", "50"); pg.fill("#m-wid", "20"); pg.fill("#m-waste", "10"); pg.fill("#m-spallet", "540")
    if ["Pallets (540 sq ft each)", "2.04 pallets (3 whole pallets)"] not in table(): fails.append(f"UI sod flow: {table()}")
    pg.select_option("#m-material", "crushed-stone"); pg.fill("#m-len", "20"); pg.fill("#m-wid", "10"); pg.fill("#m-depth", "4"); pg.fill("#m-waste", "0")
    if not any("3.46 tons" in r[1] for r in table()): fails.append(f"UI crushed stone flow (Krevel 3.46 t): {table()}")
    pg.select_option("#m-material", "mulch"); pg.fill("#m-depth", "3")
    t = table()
    if ["Cubic yards", "1.85 cu yd"] not in t or ["2 cu ft bag", "25 bags"] not in t: fails.append(f"UI mulch flow (Kurtz 1.85 yd, 25 bags): {t}")
    pg.select_option("#m-shape", "circle"); pg.fill("#m-dia", "10")
    if pg.text_content("#m-summary") != C.compute("mulch", dict(C.defaults(C.MATS["mulch"]), shape="circle", dia="10", depth="3", waste="0"))["summary"]: fails.append("UI circle flow")
    if foreign: fails.append(f"foreign requests without map: {foreign[:3]}")
    if pg.evaluate("() => localStorage.length + sessionStorage.length") != 0 or ctx.cookies(): fails.append("storage or cookies written")

    # map area formula: a ~30 m x 20 m rectangle at lat 33 vs flat-earth
    lat0, lng0 = 33.0, -117.0
    dlat = 30 / 111320.0; dlng = 20 / (111320.0 * math.cos(math.radians(lat0)))
    ring = [[lat0, lng0], [lat0 + dlat, lng0], [lat0 + dlat, lng0 + dlng], [lat0, lng0 + dlng]]
    a = pg.evaluate("r => window.LE.ringAreaM2(r)", ring)
    if abs(a - 600) / 600 > 0.01: fails.append(f"geodesic area {a} m2 vs ~600 m2")
    print(f"map formula: {a:.2f} m2 for a ~600 m2 rectangle")
    if errs: fails.append(f"console errors: {errs[:5]}")
    b.close()

if fails:
    print(f"FAIL ({len(fails)})"); [print("  -", f[:400]) for f in fails]; sys.exit(1)
print("PASS")
