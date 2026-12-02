#!/usr/bin/env python3
"""Static site builder for Lot Estimator (traffic build #11). Output: ../dist. No Functions, no env vars at runtime."""
import json, os, shutil, html as H
from content import *
import calc as C

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "..", "dist")
BASE = os.environ.get("SITE_BASE", "https://lot-estimator.pages.dev").rstrip("/")
SITE = "Lot Estimator"
UPDATED, UPDATED_TXT = CHECKED, CHECKED_TXT
e = H.escape
PAGES = []
ORG = {"@type": "Organization", "name": OPERATOR, "email": EMAIL, "url": BASE + "/"}
CALC_SCRIPTS = ("/assets/materials-data.js", "/assets/calc.js", "/assets/vendor/leaflet/leaflet.js", "/assets/ui.js", "/assets/map.js")
CALC_CSS = ("/assets/vendor/leaflet/leaflet.css",)

def write(path, content):
    fp = os.path.join(DIST, path.lstrip("/"))
    if path.endswith("/"): fp = os.path.join(fp, "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(content)

def ld(o): return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False).replace("</", "<\\/") + "</script>"
def crumbs_ld(c):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p} for i, (n, p) in enumerate(c)]}
def faq_ld(qas):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qas]}
def howto_ld(name, desc, steps, path):
    return {"@context": "https://schema.org", "@type": "HowTo", "name": name, "description": desc, "url": BASE + path, "inLanguage": "en-US",
            "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t} for i, (n, t) in enumerate(steps)]}
def app_ld(path, name, desc):
    return {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": desc, "url": BASE + path,
            "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any (runs in the browser)", "browserRequirements": "Requires JavaScript",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "publisher": ORG}
def faq_html(qas): return '<section class="noprint"><h2>Questions</h2>' + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in qas) + "</section>"
def honest(): return f'<p class="note"><strong>Estimates only.</strong> {e(DISCLAIMER)}</p>'
def quotes_box():
    return f"""<aside class="shop noprint" aria-label="Getting quotes"><p><strong>Ready to buy?</strong> Print your materials list and use our <a href="/get-quotes/">guide to getting local quotes</a>: what to send suppliers and what to ask. It's our own page, run by {OPERATOR}. We don't sell your information, take referral fees or contact anyone for you.</p></aside>"""

DESC_TAILS = [" Free, runs in your browser.", " Free."]
def pad_desc(desc, path):
    if path == "/404.html" or len(desc) >= 120: return desc
    for tail in DESC_TAILS:
        if len(desc) + len(tail) <= 160: return desc + tail
    return desc

def page(path, title, desc, body, crumbs=None, schema=None, priority="0.6", scripts=(), css=(), ogtype="article"):
    desc = pad_desc(desc, path)
    crumbs = crumbs or [("Home", "/")]
    PAGES.append((path, priority))
    url = BASE + path
    blocks = ([crumbs_ld(crumbs)] if len(crumbs) > 1 else []) + (schema or [])
    ch = ""
    if len(crumbs) > 1:
        ch = '<nav class="crumbs noprint" aria-label="Breadcrumb">' + " &rsaquo; ".join(
            (f'<a href="{p}">{e(n)}</a>' if i < len(crumbs) - 1 else e(n)) for i, (n, p) in enumerate(crumbs)) + "</nav>"
    sc = "".join(f'<script src="{s}" defer></script>' for s in scripts)
    cs = "".join(f'<link rel="stylesheet" href="{c}">' for c in css)
    full = title if (SITE in title or len(title) + len(SITE) + 3 > 65) else f"{title} | {SITE}"
    og = BASE + "/og/og-default.png"
    write(path, f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:site_name" content="{SITE}">
<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#3d2a14">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
{cs}<link rel="stylesheet" href="/assets/style.css">
{"".join(ld(b) for b in blocks)}
{sc}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="wrap">
<a class="brand" href="/">Lot <span>Estimator</span></a>
<nav class="top" aria-label="Main"><a href="/measure-on-a-map/">Measure on a map</a><a href="/mulch-calculator/">Mulch</a><a href="/gravel-driveway-calculator/">Gravel</a><a href="/concrete-calculator/">Concrete</a><a href="/all-calculators/">All calculators</a></nav>
</div></header>
<main id="main"><div class="wrap">
{ch}
{body}
</div></main>
<footer class="site"><div class="wrap">
<p><a href="/about/">About</a><a href="/how-we-check/">How we check the math</a><a href="/get-quotes/">Getting quotes</a><a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/disclosure/">Disclosure</a><a href="mailto:{EMAIL}">{EMAIL}</a></p>
<p>&copy; 2026 {OPERATOR}. {SITE} is run by {OPERATOR}. Estimates only: confirm quantities with your supplier. Math last checked {UPDATED_TXT}. {MAPNOTE} No cookies, no tracking.</p>
</div></footer>
</body>
</html>
""")

# ------------------------------------------------------------------ calculator widget
SHAPES = [("rect", "Rectangle (length x width)"), ("circle", "Circle (diameter)"), ("tri", "Triangle (base x height)"), ("area", "I know the square feet"), ("map", "Draw it on a map")]
def opts(items, sel): return "".join(f'<option value="{e(v)}"{" selected" if v == sel else ""}>{e(l)}</option>' for v, l in items)
def hid(cond): return "" if cond else " hidden"
def inp(k, label, d, ph=""):
    return f'<label for="m-{k}">{label}</label><input type="text" inputmode="decimal" id="m-{k}" autocomplete="off" value="{e(d.get(k, ""))}"{f" placeholder=\"{ph}\"" if ph else ""}>'
def rows_html(r): return "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in r["rows"])

def widget(m, heading=None, shape="rect"):
    d = C.defaults(m); d["shape"] = shape
    r = C.compute(m["id"], dict(d, shape="area" if shape == "map" else shape))
    k = m["kind"]
    pps = "".join(f'<label for="m-pp{i}">{e(b["label"].split(" (")[0])}s per pallet</label><input type="text" inputmode="decimal" id="m-pp{i}" autocomplete="off" value="{b["perPallet"]}" data-pp="{i}">' for i, b in enumerate(m["bags"]))
    return f"""<section class="calc" id="calculator" data-calc="{m['id']}" aria-labelledby="calc-h">
<h2 id="calc-h" class="noprint">{e(heading or (m['name'] + ' calculator'))}</h2>
<p class="small noprint">Runs in your browser. Nothing you type or draw is sent to us or saved.</p>
<noscript><p class="note">The calculator needs JavaScript. The table shows the default example; the formulas are written out below.</p></noscript>
<div class="calcopts noprint">
<div><label for="m-material">Material</label><select id="m-material">{opts([(x["id"], x["name"]) for x in MATERIALS], m["id"])}</select>
<label for="m-shape">Area shape</label><select id="m-shape">{opts(SHAPES, shape)}</select>
<div data-shape="rect"{hid(shape == "rect")}>{inp("len", "Length (ft)", d)}{inp("wid", "Width (ft)", d)}</div>
<div data-shape="circle"{hid(shape == "circle")}>{inp("dia", "Diameter (ft)", d, "e.g. 12")}</div>
<div data-shape="tri"{hid(shape == "tri")}>{inp("base", "Base (ft)", d, "e.g. 20")}{inp("height", "Height (ft)", d, "e.g. 10")}</div>
<div data-shape="area map"{hid(shape in ("area", "map"))}>{inp("area", "Area (sq ft)", d, "e.g. 350")}</div>
</div>
<div>
<div data-kind="bulk concrete"{hid(k in ("bulk", "concrete"))}><label for="m-depth">Depth (inches)</label><input type="text" inputmode="decimal" id="m-depth" autocomplete="off" value="{e(d.get('depth', str(m['depth'])))}"><p class="small" id="m-hint">{e(m.get("depthHint", ""))}</p>
<label for="m-density">Weight (tons per cubic yard)</label><input type="text" inputmode="decimal" id="m-density" autocomplete="off" value="{e(d.get('density', str(m['density'])))}"><p class="small" id="m-dnote">{e(m.get("densityNote", ""))}</p></div>
<div data-kind="sod"{hid(k == "sod")}>{inp("roll", "Sod roll size (sq ft)", C.defaults(C.MATS["sod"]))}{inp("spallet", "Sod per pallet (sq ft)", C.defaults(C.MATS["sod"]))}<p class="small">Roll and pallet sizes vary by farm. Use your supplier's numbers.</p></div>
<div data-kind="pavers"{hid(k == "pavers")}>{inp("pl", "Paver length (in)", C.defaults(C.MATS["pavers"]))}{inp("pw", "Paver width (in)", C.defaults(C.MATS["pavers"]))}{inp("ppallet", "Pavers per pallet (sq ft)", C.defaults(C.MATS["pavers"]))}{inp("basein", "Base depth (in)", C.defaults(C.MATS["pavers"]))}{inp("sandin", "Bedding sand depth (in)", C.defaults(C.MATS["pavers"]))}</div>
<label for="m-waste">Extra for waste (%)</label><input type="text" inputmode="decimal" id="m-waste" autocomplete="off" value="{e(d['waste'])}">
<details id="m-ppwrap"{hid(bool(m["bags"]))}><summary>Bag pallet sizes</summary><div id="m-pps">{pps}</div><p class="small">Bags per pallet vary by store and brand. Edit to match yours.</p></details>
</div>
</div>
<div class="mapwrap noprint" data-shape="map"{hid(shape == "map")}>
<p class="small">Search an address or use your location, zoom in, then click each corner of the area. The map is loaded from OpenStreetMap only after you pick this option. Your search text goes to OpenStreetMap's Nominatim service, not to us.</p>
<div class="maptools"><label for="m-q" class="vh">Address to find on the map</label><input type="text" id="m-q" autocomplete="off" placeholder="Street address, city, state"><button type="button" class="btn" id="m-go">Find</button><button type="button" class="btn ghost" id="m-locate">Use my location</button><button type="button" class="btn ghost" id="m-undo">Undo point</button><button type="button" class="btn ghost" id="m-clear">Clear</button></div>
<div id="m-map" class="map" role="application" aria-label="Map for drawing your area"></div>
<p class="small" id="m-mapstat" aria-live="polite">Click the corners of your area on the map, in order. Zoom in for accuracy.</p>
</div>
<div class="results" id="m-list">
<h3 class="printonly">Materials list (estimate) &middot; <span id="m-date">{UPDATED_TXT}</span></h3>
<p class="summary" id="m-summary" aria-live="polite">{e(r["summary"])}</p>
<div class="tablewrap"><table class="results"><tbody id="m-rows">{rows_html(r)}</tbody></table></div>
<ul class="cnotes" id="m-notes">{"".join(f"<li>{e(n)}</li>" for n in r["notes"])}</ul>
<p class="printonly small">Estimate from {BASE.split("//")[1]}. Confirm quantities with your supplier before you buy.</p>
</div>
<div class="btns noprint"><button type="button" class="btn" id="m-print">Print materials list</button><a class="btn ghost" href="/get-quotes/">How to get local quotes</a></div>
</section>"""

# ------------------------------------------------------------------ per-material copy
def ex_state(m):
    d = C.defaults(m); return d, C.compute(m["id"], d)
def bags_per_yard(b): return C.fmt(27 / b["cuft"], 1)
def material_copy(m):
    d, r = ex_state(m); k = m["kind"]; n = m["name"]; nl = n.lower()
    area = C.fmt(r["area"], 1)
    if k in ("bulk", "concrete"):
        dep = C.fmt(m["depth"])
        ex = (f"A {d['len']} x {d['wid']} ft area is {area} sq ft. At {dep} inches deep that's {area} x {dep} / 12 = {C.fmt(r['area'] * m['depth'] / 12, 1)} cu ft. "
              f"Add {d['waste']}% waste: {C.fmt(r['cuft'], 1)} cu ft, or {C.fmt(r['cuft'], 1)} / 27 = {C.fmt(r['yd3'])} cubic yards"
              + (f", about {C.fmt(r['tons'])} tons at {C.fmt(m['density'])} tons per cubic yard." if m["density"] else "."))
        bagq = [(f"How many {b['label'].split(' (')[0]}s of {nl} make a cubic yard?", f"A cubic yard is 27 cubic feet, so it takes about {bags_per_yard(b)} bags that yield {C.fmt(b['cuft'])} cu ft each. The calculator rounds up to whole bags.") for b in m["bags"][:2]]
        qas = [(f"How do I figure out how much {nl} I need?", f"Multiply length by width (in feet) to get square feet, multiply by the depth in inches divided by 12 to get cubic feet, then divide by 27 for cubic yards. Add a little extra for waste and settling. {m['depthHint']}"),
               (f"How much does a cubic yard of {nl} weigh?", m["densityNote"] + " You can type your supplier's figure into the calculator.")] + bagq + [
               ("Is this exact?", "No. It's an estimate for planning. Uneven ground, compaction, moisture and product differences all change what you need, so confirm with your supplier before you order.")]
        steps = [("Measure the area", "Measure length and width in feet, or draw the area on the map."), ("Choose the depth", m["depthHint"] or "Enter the depth in inches."),
                 ("Add waste", "Add 5 to 10 percent for waste, uneven ground and settling."), ("Read the results", "Use cubic yards or tons for bulk delivery, or the bag count for bagged product."),
                 ("Confirm with your supplier", "Check the supplier's weight per yard, bag sizes and minimums before you order.")]
    elif k == "sod":
        ex = f"A 50 x 20 ft lawn is 1,000 sq ft. Add 10% for cuts and edges: 1,100 sq ft. With {m['rollSqFt']} sq ft rolls that's 110 rolls; with {m['palletSqFt']} sq ft pallets it's 2.2 pallets, so 3 whole pallets."
        qas = [("How many rolls of sod do I need?", f"Divide the lawn's square feet (plus waste) by the size of one roll. Small rolls are often about {m['rollSqFt']} sq ft, but sizes vary by farm."),
               ("How much sod is on a pallet?", f"It depends on the farm and grass type; figures like 450 to 540 sq ft per pallet are common. The calculator starts at {m['palletSqFt']} sq ft so you can change it."),
               ("How much extra sod should I order?", "Many suppliers suggest about 5 to 10 percent extra for straight edges and more for curves and odd shapes."),
               ("Is this exact?", "No. It's an estimate for planning. Confirm roll and pallet sizes with your sod supplier.")]
        steps = [("Measure the lawn", "Measure in feet or draw the lawn on the map."), ("Add waste", "Add 5 to 10 percent, more for curves."), ("Enter roll and pallet sizes", "Use your sod farm's numbers."), ("Read the results", "Order rolls for small areas or pallets for larger ones.")]
    else:
        ex = f"A 12 x 12 ft patio is 144 sq ft. Add 10%: 158.4 sq ft. 4 x 8 inch pavers cover 32 sq in each, so about 4.5 per sq ft: 713 pavers. A 4 inch crushed stone base is about 1.96 cubic yards, and 1 inch of bedding sand is about 0.49 cubic yards."
        qas = [("How many pavers per square foot?", "Divide 144 by the paver's length times width in inches. A 4 x 8 inch paver is about 4.5 per sq ft; a 12 x 12 is 1. Joints make the real count a little lower; manufacturers list coverage per pallet."),
               ("How deep should the base be?", "Manufacturers' installation guides commonly call for about 4 to 6 inches of compacted base under patios and walks and more under driveways. Follow the guide for your paver and soil."),
               ("How much sand goes under pavers?", "A bedding layer of about 1 inch is common, plus joint sand swept in after."),
               ("Is this exact?", "No. It's an estimate for planning. Use the manufacturer's coverage per pallet and confirm with your supplier.")]
        steps = [("Measure the patio or path", "Measure in feet or draw it on the map."), ("Enter the paver size", "Use the nominal size in inches."), ("Set base and sand depths", "Follow the paver maker's installation guide."), ("Add waste", "10 percent is common; more for diagonal patterns and curves."), ("Read the results", "Pavers, pallets, base stone and bedding sand.")]
    return ex, qas, steps

TITLES = {"bulk": "{n} Calculator: Cubic Yards, Tons and Bags", "concrete": "Concrete Calculator: Cubic Yards and Bags", "sod": "Sod Calculator: Square Feet, Rolls and Pallets", "pavers": "Paver Calculator: Pavers, Base and Sand"}
def formulas(m):
    k = m["kind"]
    if k in ("bulk", "concrete"):
        return ("<ul><li>Square feet = length x width (ft). Circles: 3.1416 x diameter&sup2; / 4. Triangles: base x height / 2.</li>"
                "<li>Cubic feet = square feet x depth (in) / 12 x (1 + waste %).</li><li>Cubic yards = cubic feet / 27.</li>"
                "<li>Tons = cubic yards x tons per cubic yard.</li><li>Bags = cubic feet / bag yield, rounded up.</li><li>Pallets = bags / bags per pallet.</li></ul>")
    if k == "sod":
        return "<ul><li>Sod (sq ft) = area x (1 + waste %).</li><li>Rolls = sod / roll size, rounded up.</li><li>Pallets = sod / sq ft per pallet.</li></ul>"
    return ("<ul><li>Paver area = area x (1 + waste %).</li><li>Pavers = paver area x 144 / (paver length x width in inches), rounded up.</li>"
            "<li>Base (cu yd) = paver area x base depth (in) / 12 / 27; tons at 1.4 per cu yd.</li><li>Bedding sand (cu yd) = paver area x sand depth (in) / 12 / 27; tons at 1.35 per cu yd.</li></ul>")

def build_material(m):
    path = f"/{m['slug']}/"
    title = TITLES[m["kind"]].format(n=m["name"])
    ex, qas, steps = material_copy(m)
    desc = f"Free {m['name'].lower()} calculator for {m['job']}: type dimensions or draw the area on a map. Estimates only, with a printable materials list."
    if len(desc) > 160: desc = f"Free {m['name'].lower()} calculator: type dimensions or draw the area on a map. Estimates only, with a printable list."
    others = "".join(f'<li><a href="/{x["slug"]}/">{e(x["name"])} calculator</a></li>' for x in MATERIALS if x["id"] != m["id"])
    body = f"""<h1>{e(title)}</h1>
<p class="lede noprint">Estimate {e(m['name'].lower())} for {e(m['job'])}. Type your measurements or draw the area on a map, and get an estimate you can print and take to a supplier.</p>
{widget(m)}
<section class="noprint"><h2>Worked example</h2><p>{e(ex)}</p>
<h2>The math</h2>{formulas(m)}
{"<h2>How deep?</h2><p>" + e(m["depthHint"]) + "</p>" if m.get("depthHint") else ""}
{"<h2>Weight</h2><p>" + e(m["densityNote"]) + " Weights vary, so the calculator lets you enter your supplier's number.</p>" if m.get("densityNote") else ""}
</section>
{faq_html(qas)}{quotes_box()}{honest()}
<section class="noprint"><h2>Other calculators</h2><ul class="links">{others}</ul></section>"""
    page(path, title, desc, body, [("Home", "/"), ("All calculators", "/all-calculators/"), (f"{m['name']} calculator", path)],
         [app_ld(path, f"{m['name']} calculator", desc), faq_ld(qas), howto_ld(f"How to estimate {m['name'].lower()}", desc, steps, path)],
         priority="0.8", scripts=CALC_SCRIPTS, css=CALC_CSS)

# ------------------------------------------------------------------ pages
HOME_QAS = [("Is the estimator free?", "Yes. It runs in your browser with no sign-up. Nothing you type or draw is sent to us."),
            ("How accurate is the map measurement?", "Drawing on the map gives a good estimate when you zoom in and click the corners carefully, but map imagery and your clicks aren't survey-grade. For anything that must be exact, measure on site."),
            ("Why do bag counts and tons differ between sites?", "Bag yields, weights per cubic yard and rounding vary by product and supplier. We show our assumptions and let you change them."),
            ("Do you sell materials or contractor leads?", f"No. {SITE} doesn't sell anything, doesn't sell or share your information and doesn't take referral fees.")]
def build_home():
    m = C.MATS["mulch"]
    cards = "".join(f'<a class="card" href="/{x["slug"]}/"><h3>{e(x["name"])}</h3><p>{e(x["job"].capitalize())}</p></a>' for x in MATERIALS)
    body = f"""<h1>How much material do you need?</h1>
<p class="lede noprint">Mulch, soil, gravel, stone, sand, concrete, sod and pavers. Type your measurements or draw your yard on a map, pick a material and depth, and get cubic yards, tons, bags and pallets, with a printable materials list.</p>
{widget(m, "Estimate your materials")}
<section class="noprint"><h2>Calculators by material</h2><div class="grid">{cards}</div>
<h2>How it works</h2><ol class="steps"><li>Measure the area, or <a href="/measure-on-a-map/">draw it on a map</a>.</li><li>Pick a material and depth.</li><li>Add a little extra for waste.</li><li>Print the list and <a href="/get-quotes/">get local quotes</a>.</li></ol></section>
{faq_html(HOME_QAS)}{quotes_box()}{honest()}"""
    page("/", "Lot & Material Estimator: Yards, Tons, Bags", "Estimate mulch, soil, gravel, sand, concrete, sod and pavers. Draw your area on a map or type dimensions; get cubic yards, tons, bags and pallets.", body, None,
         [{"@context": "https://schema.org", "@type": "WebSite", "name": SITE, "url": BASE + "/", "publisher": ORG}, dict(ORG, **{"@context": "https://schema.org"}),
          app_ld("/", SITE, "Landscape and hardscape material estimator."), faq_ld(HOME_QAS)], priority="1.0", scripts=CALC_SCRIPTS, css=CALC_CSS, ogtype="website")

def build_all():
    rows = "".join(f'<tr><td><a href="/{x["slug"]}/">{e(x["name"])}</a></td><td>{e(x["job"].capitalize())}</td><td>{(C.fmt(x["depth"]) + " in") if x["depth"] else "-"}</td><td>{(C.fmt(x["density"]) + " tons/cu yd") if x["density"] else "-"}</td></tr>' for x in MATERIALS)
    items = [{"@type": "ListItem", "position": i + 1, "url": f"{BASE}/{x['slug']}/", "name": x["name"] + " calculator"} for i, x in enumerate(MATERIALS)]
    body = f"""<h1>All material calculators</h1><p class="lede">One calculator per material, each with a worked example and the math written out. Default depths and weights are starting points you can change.</p>
<div class="tablewrap"><table><thead><tr><th>Calculator</th><th>Typical job</th><th>Default depth</th><th>Default weight</th></tr></thead><tbody>{rows}</tbody></table></div>{honest()}"""
    page("/all-calculators/", "All Material Calculators", "Every Lot Estimator calculator: mulch, topsoil, compost, gravel, stone, sand, fill, concrete, sod and pavers, with default depths and weights.", body,
         [("Home", "/"), ("All calculators", "/all-calculators/")], [{"@context": "https://schema.org", "@type": "ItemList", "itemListElement": items}], priority="0.7")

MAP_QAS = [("Does the map send my address to you?", "No. If you use address search, the text you type goes from your browser to OpenStreetMap's Nominatim service to find the spot. Nothing is sent to us, and the map loads only after you choose to draw."),
           ("How do I get the most accurate area?", "Zoom in as far as the map allows, click each corner in order around the edge, and use Undo for mistakes. Break odd shapes into simpler ones if needed."),
           ("Can I measure a curved bed?", "Yes. Click more points along the curve. More points follow the curve more closely.")]
def build_map_page():
    m = C.MATS["mulch"]
    steps = [("Open the map", "Choose 'Draw it on a map' as the area shape."), ("Find your property", "Search an address, use your location, or pan and zoom."),
             ("Click the corners", "Click each corner of the area in order. The area updates as you go."), ("Pick the material", "Choose a material and depth to see yards, tons and bags."), ("Print", "Print the materials list.")]
    body = f"""<h1>Measure your yard on a map</h1>
<p class="lede noprint">Draw the outline of a bed, lawn, driveway or patio on the map and the estimator uses that area. Map data &copy; <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a>.</p>
{widget(m, "Draw your area", shape="map")}
<section class="noprint"><h2>Steps</h2><ol class="steps">{"".join(f"<li><strong>{e(a)}.</strong> {e(b)}</li>" for a, b in steps)}</ol>
<h2>How the area is computed</h2><p>The drawn outline's area is computed on the curve of the earth (the same spherical formula used by common web-mapping tools) and converted to square feet. On a small lot this is very close to a flat measurement; the bigger source of error is where you click.</p></section>
{faq_html(MAP_QAS)}{quotes_box()}{honest()}"""
    desc = "Draw your lawn, bed, driveway or patio on a free OpenStreetMap map to get its square footage, then estimate mulch, gravel, soil, sod or pavers."
    page("/measure-on-a-map/", "Measure Your Yard on a Map", desc, body, [("Home", "/"), ("Measure on a map", "/measure-on-a-map/")],
         [app_ld("/measure-on-a-map/", "Yard area map measure", desc), howto_ld("Measure a yard area on a map", desc, steps, "/measure-on-a-map/"), faq_ld(MAP_QAS)], priority="0.8", scripts=CALC_SCRIPTS, css=CALC_CSS)

def build_quotes():
    body = f"""<h1>How to get local quotes for landscape materials</h1>
<p class="lede">You've got an estimate. Here's how to turn it into quotes you can compare. This is our own guide; we don't connect you with anyone.</p>
<p class="note"><strong>Disclosure:</strong> This page is run by {OPERATOR}, which also runs {SITE}. We don't sell or share your information, don't take referral or affiliate fees, and don't contact suppliers or contractors for you.</p>
<h2>Before you call</h2><ul class="check"><li>Print your materials list from the calculator.</li><li>Note the delivery address and where the load can be dumped (driveway, street, on a tarp).</li><li>Measure the access width if a truck needs to back in.</li><li>Decide whether you want bulk delivery or bags.</li></ul>
<h2>What to ask each supplier</h2><ul class="check"><li>Do you sell by the cubic yard or by the ton? What weight per yard do you use for this product?</li><li>Is there a minimum order or a short-load fee?</li><li>What's the delivery fee and delivery window? Can you dump in a specific spot?</li><li>For bags: how many bags per pallet, and is there a pallet deposit?</li><li>Can I return unopened bags or unused pallets?</li><li>Is sales tax included in the quote?</li></ul>
<h2>What to ask a contractor</h2><ul class="check"><li>Is the quote for materials only, or materials and labor?</li><li>What depth and base will you use, and how will it be compacted?</li><li>Are you licensed and insured for this work where I live?</li><li>Who handles permits, if any are needed?</li><li>What's the payment schedule? Get it in writing.</li></ul>
<h2>Compare quotes fairly</h2><p>Put every quote in the same units (cubic yards or tons), include delivery and tax, and check that each one covers the same depth and area. Ask before paying a large deposit.</p>
<p><a class="btn" href="/">Back to the estimator</a></p>{honest()}"""
    qas = [("Do you share my information with suppliers?", "No. We don't collect it. You contact suppliers yourself, with your own printed list."),
           ("Should I buy by the yard or by the ton?", "Either works if you know the supplier's weight per yard. Ask which they use, and convert with the calculator.")]
    body += faq_html(qas)
    page("/get-quotes/", "How to Get Local Quotes for Landscape Materials", "What to send and ask when getting local quotes for mulch, gravel, soil, concrete, sod and pavers. Our own guide; no lead selling, no referral fees.", body,
         [("Home", "/"), ("Getting quotes", "/get-quotes/")], [faq_ld(qas)], priority="0.6")

def build_method():
    V = VERIFY
    body = f"""<h1>How we check the math</h1>
<ul><li>All math runs in your browser. The same formulas are written out on every calculator page.</li>
<li>Our test suite runs thousands of inputs through the browser version and a separate copy of the formulas and checks they match.</li>
<li>On {UPDATED_TXT} we spot-checked results against public calculators from suppliers and manufacturers, using the same inputs and their stated bag sizes, weights and pallet sizes. Our numbers matched after accounting for rounding:</li></ul>
<div class="tablewrap"><table><thead><tr><th>Public calculator</th><th>Input</th><th>Their result</th><th>Ours (same settings)</th></tr></thead><tbody>
<tr><td><a href="{V['quikrete']['url']}" rel="noopener">{e(V['quikrete']['name'])}</a></td><td>60 sq ft slab, 4 in, no waste</td><td>34 x 80 lb, 45 x 60 lb, 67 x 40 lb bags</td><td>34, 45, 67 bags</td></tr>
<tr><td><a href="{V['quikrete']['url']}" rel="noopener">{e(V['quikrete']['name'])}</a></td><td>100 sq ft slab, 6 in, no waste</td><td>84 x 80 lb, 112 x 60 lb, 167 x 40 lb bags</td><td>84, 112, 167 bags</td></tr>
<tr><td><a href="{V['krevel']['url']}" rel="noopener">{e(V['krevel']['name'])}</a></td><td>20 x 10 ft, 4 in crushed stone</td><td>about 3.46 tons</td><td>3.46 tons (2.47 cu yd at 1.4)</td></tr>
<tr><td><a href="{V['kurtz']['url']}" rel="noopener">{e(V['kurtz']['name'])}</a></td><td>20 x 10 ft mulch, 3 in, no waste</td><td>2 cu yd (1.85 rounded up), 25 bags of 2 cu ft</td><td>1.85 cu yd (2 whole), 25 bags</td></tr>
<tr><td><a href="{V['triturf']['url']}" rel="noopener">{e(V['triturf']['name'])}</a></td><td>50 x 20 ft, 10% waste, 540 sq ft pallets</td><td>1,100 sq ft, 3 pallets</td><td>1,100 sq ft, 2.04 pallets (3 whole)</td></tr>
</tbody></table></div>
<p class="small">{e(TRADEMARKS)} Their calculators may change; these were the results on the date shown.</p>
<h2>Defaults</h2><p>Default depths, weights per cubic yard, bag sizes and pallet sizes are common starting points, not promises. Weights vary with moisture and product, and bag and pallet sizes vary by brand and store, so every one can be changed in the calculator. Concrete bag yields (0.30, 0.45 and 0.60 cu ft for 40, 60 and 80 lb bags) match what a major bagged-concrete maker publishes.</p>
<h2>Maps</h2><p>Map tiles and address search come from OpenStreetMap under its tile and Nominatim usage policies, with attribution on the map. Map data &copy; <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap contributors</a>. The map is drawn with the open-source Leaflet library (BSD 2-Clause license; <a href="/assets/vendor/leaflet/LICENSE.txt">license text</a>).</p>
<p>Found an error? Email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>{honest()}"""
    page("/how-we-check/", "How We Check the Math", f"How {SITE} tests its formulas and how its results compared with public supplier calculators on {UPDATED_TXT}.", body,
         [("Home", "/"), ("How we check the math", "/how-we-check/")], None, priority="0.3")

def build_about():
    body = f"""<h1>About {SITE}</h1><p>{SITE} is a free set of calculators for landscape and hardscape materials: mulch, soil, compost, gravel, stone, sand, fill, concrete, sod and pavers. You can type measurements or draw your area on a map. It's run by {OPERATOR}.</p>
<h2>Check dates</h2><ul><li>Formulas and defaults last reviewed: {UPDATED_TXT}.</li><li>Spot-check against public supplier calculators: {UPDATED_TXT} (see <a href="/how-we-check/">how we check the math</a>).</li></ul>
<h2>What we don't do</h2><ul><li>We don't sell materials, take referral or affiliate fees, or sell leads.</li><li>We don't collect your measurements, address or contact details.</li><li>We don't give engineering or construction advice.</li></ul>
<h2>Accuracy</h2><p>{e(DISCLAIMER)}</p><h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a></p>"""
    page("/about/", "About", f"About {SITE}: free material calculators with map drawing, run by {OPERATOR}. Check dates and what we don't do.", body, [("Home", "/"), ("About", "/about/")],
         [{"@context": "https://schema.org", "@type": "AboutPage", "name": "About", "url": BASE + "/about/", "publisher": ORG, "dateModified": UPDATED}], priority="0.3", ogtype="website")

def build_disclosure():
    body = f"""<h1>Disclosure</h1><p class="small">Effective {UPDATED_TXT}.</p>
<p>{SITE} is run by {OPERATOR}. The "get local quotes" links on this site go to our own guide page, not to any supplier, contractor or lead service.</p>
<ul><li>There are no affiliate or referral links on this site, and no supplier or manufacturer pays us.</li><li>We don't sell, rent or share leads or personal information.</li><li>We don't run ads and don't collect emails.</li></ul>
<p>Some pages link to public calculators from suppliers and manufacturers only to show how we checked our math. {e(TRADEMARKS)}</p><p>Questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    page("/disclosure/", "Disclosure", f"No affiliate links, no lead selling: how {SITE}'s get-local-quotes guide works, run by {OPERATOR}.", body, [("Home", "/"), ("Disclosure", "/disclosure/")], None, priority="0.2", ogtype="website")

def build_privacy():
    body = f"""<h1>Privacy Policy</h1><p class="small">Effective {UPDATED_TXT}.</p>
<p>This policy covers {SITE} (the "site"), run by {OPERATOR} ("we", "us"). It is written to meet the California Consumer Privacy Act (as amended by the CPRA) and the California Online Privacy Protection Act.</p>
<h2>The short version</h2><ul><li>No accounts, no forms, no email collection.</li><li><strong>No cookies</strong>, no analytics, no ad pixels, no tracking. That's why there's no cookie banner.</li><li>The calculators run entirely in your browser. Your measurements and drawings are not sent to us or stored.</li><li>We don't sell or share personal information or use it for targeted ads.</li></ul>
<h2>What is collected</h2><p>Our host (Cloudflare) receives standard technical data whenever any website is visited, such as IP address, browser type, the page requested and the time, to deliver pages and protect against abuse. We don't use it to identify or profile you. CCPA categories: identifiers (IP address) and internet activity (pages requested), for security and operating the site only.</p>
<h2>Maps and address search (OpenStreetMap)</h2><p>Only if you choose "Draw it on a map", your browser loads map tiles directly from OpenStreetMap's tile servers, which receive your IP address and the map area you view. If you use the address search, the text you type is sent from your browser to OpenStreetMap's Nominatim service to find the location. "Use my location" asks your browser for your location and uses it only to center the map in your browser; it isn't sent to us. These services are run by the OpenStreetMap Foundation under its own privacy policy (<a href="https://osmfoundation.org/wiki/Privacy_Policy" rel="noopener">OSMF privacy policy</a>). We never receive your search text, location or drawing.</p>
<h2>Email</h2><p>If you email us, we use your message only to reply.</p>
<h2>Children</h2><p>The site is for adults and is not directed to children under 13. We don't knowingly collect personal information from children under 13 (COPPA). If you believe a child has sent us personal information, email us and we'll delete it.</p>
<h2>Your California rights</h2><p>California residents may ask to know, delete or correct personal information we hold, and to opt out of sale or sharing (we do neither). We won't treat you differently for asking. Email <a href="mailto:{EMAIL}">{EMAIL}</a>; an authorized agent may ask for you, and we may need to verify the request. We don't track, so Do Not Track and Global Privacy Control signals need no action, but we honor them.</p>
<h2>Changes</h2><p>We'll post changes here with a new effective date.</p><h2>Contact</h2><p>{OPERATOR}, <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    page("/privacy/", "Privacy Policy", f"Privacy policy for {SITE}: no forms, no cookies, no tracking; calculators run in your browser; how OpenStreetMap maps and search work. CCPA and COPPA.", body, [("Home", "/"), ("Privacy", "/privacy/")], None, priority="0.2", ogtype="website")

def build_terms():
    body = f"""<h1>Terms of Use</h1><p class="small">Effective {UPDATED_TXT}.</p>
<p>These terms apply to {SITE} (the "site"), run by {OPERATOR}. By using the site you agree to them.</p>
<h2>Estimates only: no reliance</h2><p>Everything on the site, including calculator results, map measurements, default depths, weights, bag and pallet sizes, is a general estimate for planning, not engineering, construction, surveying or other professional advice. {e(DISCLAIMER)} Don't rely on the site for structural design, code compliance, property lines or ordering decisions; confirm with your supplier, contractor or a licensed professional. You are responsible for your decisions and purchases.</p>
<h2>Maps</h2><p>Map data &copy; OpenStreetMap contributors, used under the Open Database License. Map measurements are approximate and are not a survey; they don't show property lines.</p>
<h2>Trademarks and no affiliation</h2><p>{e(TRADEMARKS)}</p>
<h2>Acceptable use</h2><p>Don't scrape the site in bulk, overload it, or misuse the map or search features (which are subject to OpenStreetMap's usage policies). Content is &copy; {OPERATOR}.</p>
<h2>Disclaimer and limits</h2><p>The site is provided "as is" and "as available," without warranties of any kind, to the extent the law allows. To the extent the law allows, {OPERATOR} is not liable for any indirect, incidental or consequential loss, or loss arising from reliance on site content or calculations, including over- or under-ordering materials. Our total liability for any claim about this free site is limited to $0, or the lowest amount the law allows.</p>
<h2>Law</h2><p>These terms are governed by the laws of the State of California, without regard to conflict-of-law rules.</p><h2>Contact</h2><p><a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    page("/terms/", "Terms of Use", f"Terms of use for {SITE}: estimates only, no reliance, not professional advice, map measurements aren't a survey.", body, [("Home", "/"), ("Terms", "/terms/")], None, priority="0.2", ogtype="website")

def build_404():
    global PAGES
    keep = list(PAGES)
    page("/404.html", "Page not found", "This page could not be found.", '<h1>Page not found</h1><p>Try the <a href="/">estimator</a> or <a href="/all-calculators/">all calculators</a>.</p>' + honest())
    PAGES = keep
    fp = os.path.join(DIST, "404.html"); s = open(fp).read().replace('content="index,follow,max-image-preview:large"', 'content="noindex"'); open(fp, "w").write(s)

HEADERS = """/*
  Content-Security-Policy: default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data: https://tile.openstreetmap.org; font-src 'self'; connect-src 'self' https://nominatim.openstreetmap.org; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; object-src 'none'; upgrade-insecure-requests
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: accelerometer=(), camera=(), geolocation=(self), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=(), browsing-topics=(), interest-cohort=()
  Cross-Origin-Opener-Policy: same-origin

/404.html
  X-Robots-Tag: noindex

/404
  X-Robots-Tag: noindex

/assets/*
  Cache-Control: public, max-age=3600

/og/*
  Cache-Control: public, max-age=86400

/llms.txt
  Content-Type: text/plain; charset=utf-8

https://:version.{proj}.pages.dev/*
  X-Robots-Tag: noindex
"""

def build_static():
    A = os.path.join(DIST, "assets"); os.makedirs(A, exist_ok=True)
    for f in ("style.css", "calc.js", "ui.js", "map.js"):
        shutil.copy(os.path.join(ROOT, "assets", f), os.path.join(A, f))
    shutil.copytree(os.path.join(ROOT, "assets", "vendor"), os.path.join(A, "vendor"))
    open(os.path.join(A, "materials-data.js"), "w", encoding="utf-8").write("window.LE_DATA = " + json.dumps(DATA, ensure_ascii=False) + ";\n")
    open(os.path.join(DIST, "favicon.svg"), "w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#3d2a14"/><path d="M10 46 L32 18 L54 46 Z" fill="#f3c27a"/><rect x="10" y="46" width="44" height="6" fill="#8fbf6a"/></svg>')
    proj = BASE.split("//")[1].split(".")[0]
    open(os.path.join(DIST, "_headers"), "w").write(HEADERS.replace("{proj}", proj))
    open(os.path.join(DIST, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{UPDATED}</lastmod><priority>{pr}</priority></url>\n" for p, pr in PAGES)
    open(os.path.join(DIST, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    llms = [f"# {SITE}", "", f"> Free in-browser estimator for landscape and hardscape materials (mulch, topsoil, compost, gravel, crushed stone, river rock, sand, decomposed granite, fill dirt, concrete, sod, pavers). Users type dimensions or draw an area on an OpenStreetMap map and get cubic yards, tons, bags, pallets, sod rolls and paver counts with a waste factor. Estimates only. Run by {OPERATOR}; no lead selling, no affiliate links. Math checked {UPDATED_TXT}.", "",
            "## Calculators", "", f"- [Estimator]({BASE}/)", f"- [Measure on a map]({BASE}/measure-on-a-map/)"] + \
           [f"- [{m['name']} calculator]({BASE}/{m['slug']}/)" for m in MATERIALS] + ["", "## Optional", "", f"- [How we check the math]({BASE}/how-we-check/)", f"- [Getting local quotes]({BASE}/get-quotes/)", f"- [About]({BASE}/about/)", f"- [Privacy]({BASE}/privacy/)", f"- [Terms]({BASE}/terms/)", ""]
    open(os.path.join(DIST, "llms.txt"), "w").write("\n".join(llms))

def main():
    if os.path.isdir(DIST): shutil.rmtree(DIST)
    os.makedirs(DIST)
    build_home(); build_map_page(); build_all()
    for m in MATERIALS: build_material(m)
    build_quotes(); build_method(); build_about(); build_disclosure(); build_privacy(); build_terms(); build_404(); build_static()
    print(f"built {len(PAGES)} pages into {os.path.abspath(DIST)}")

if __name__ == "__main__":
    main()
