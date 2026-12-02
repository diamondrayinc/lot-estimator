#!/usr/bin/env python3
"""Checks for Lot Estimator: crawl + headers + SEO + JSON-LD + CSP-safety + banned-term/secret/lead-selling scan +
allowlisted external links + map/OSM policy wiring + disclaimers + legal pages. Browser test: tests/calc_check.py.
Usage: python3 tests/check.py [base_url]   (default http://127.0.0.1:8811, from `npx wrangler pages dev dist --port 8811`)"""
import glob, json, os, re, sys, time, urllib.request, urllib.error
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from content import DATA, MATERIALS, CHECKED_TXT, VERIFY
# Hosts that sometimes rate-limit (429) or block scripted link checks; their pages were read with a normal fetch on the check date.
BOT_BLOCKED_HOSTS = {"kurtz-bros.com", "krevelsupply.com", "triturfsod.com", "www.quikrete.com"}
ALLOWED_EXT_HOSTS = {"www.quikrete.com", "krevelsupply.com", "kurtz-bros.com", "triturfsod.com", "www.openstreetmap.org", "osmfoundation.org"}

args = [a for a in sys.argv[1:] if not a.startswith("--")]
BASE = (args[0] if args else "http://127.0.0.1:8811").rstrip("/")
PROD = os.environ.get("SITE_BASE", "https://lot-estimator.pages.dev").rstrip("/")
DIST = os.path.join(os.path.dirname(__file__), "..", "dist")
fails, notes = [], []
def fail(m): fails.append(m)

def get(url, method="GET"):
    req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0 (lot-estimator linkcheck; support@liteflow.app)"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            return r.status, dict((k.lower(), v) for k, v in r.headers.items()), (r.read() if method == "GET" else b"")
    except urllib.error.HTTPError as ex:
        return ex.code, dict((k.lower(), v) for k, v in ex.headers.items()), b""

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.scripts = []; s.meta = {}; s.canon = None; s.title = ""; s._t = False; s._ld = False; s.ld = []; s.styleattr = 0; s.handlers = 0; s.h1 = 0; s.forms = 0
    def handle_starttag(s, tag, a):
        a = dict(a)
        if "style" in a: s.styleattr += 1
        if any(k.startswith("on") for k in a): s.handlers += 1
        if tag == "form": s.forms += 1
        if tag == "a" and a.get("href"): s.links.append(a["href"])
        if tag == "link" and a.get("href"):
            s.links.append(a["href"])
            if a.get("rel") == "canonical": s.canon = a["href"]
        if tag == "script":
            if a.get("type") == "application/ld+json": s._ld = True
            elif a.get("src"): s.links.append(a["src"])
            else: s.scripts.append("inline")
        if tag == "img" and a.get("src"): s.links.append(a["src"])
        if tag == "meta": s.meta[a.get("property") or a.get("name")] = a.get("content")
        if tag == "title": s._t = True
        if tag == "h1": s.h1 += 1
    def handle_endtag(s, tag):
        if tag == "title": s._t = False
        if tag == "script": s._ld = False
    def handle_data(s, d):
        if s._t: s.title += d
        if s._ld: s.ld.append(d)

REQ_HEADERS = {"content-security-policy": "frame-ancestors 'none'", "strict-transport-security": "max-age=31536000; includeSubDomains",
               "x-content-type-options": "nosniff", "referrer-policy": "strict-origin-when-cross-origin", "permissions-policy": "camera=()",
               "x-frame-options": "DENY", "cross-origin-opener-policy": "same-origin"}

# 1. sitemap + robots
st, h, body = get(BASE + "/sitemap.xml")
locs = re.findall(r"<loc>([^<]+)</loc>", body.decode())
if st != 200 or not locs: fail("sitemap missing")
if any(not l.startswith(PROD + "/") for l in locs): fail("sitemap has URLs outside " + PROD)
st, h, rb = get(BASE + "/robots.txt"); rb = rb.decode()
if [l for l in rb.splitlines() if l.lower().startswith("disallow") and l.strip() != "Disallow:"]: fail("robots has a Disallow (should list no private paths)")
if f"Sitemap: {PROD}/sitemap.xml" not in rb: fail("robots sitemap line")

pages = [l.replace(PROD, BASE) for l in locs]
seen, ext, titles, checked = set(), set(), {}, 0
queue = list(pages)
while queue:
    u = queue.pop(0)
    if u in seen: continue
    seen.add(u)
    st, h, b = get(u)
    checked += 1
    if st != 200: fail(f"{st} {u}"); continue
    for k, must in REQ_HEADERS.items():
        if must not in h.get(k, ""): fail(f"header {k} missing/weak on {u}")
    if "x-powered-by" in h: fail(f"x-powered-by on {u}")
    if "set-cookie" in h: fail(f"cookie set on {u}")
    ctype = h.get("content-type", "")
    if "text/html" not in ctype: continue
    p = P(); p.feed(b.decode("utf-8"))
    path = urlparse(u).path
    if p.scripts: fail(f"inline script on {path}")
    if p.styleattr: fail(f"style attr on {path}")
    if p.handlers: fail(f"inline handler on {path}")
    if p.forms: fail(f"<form> on {path}")
    if p.h1 != 1: fail(f"h1 count {p.h1} on {path}")
    for m in ("description", "og:title", "og:description", "og:image", "og:url", "twitter:card"):
        if not p.meta.get(m): fail(f"missing meta {m} on {path}")
    if p.meta.get("og:image") != PROD + "/og/og-default.png": fail(f"og:image base on {path}")
    if p.canon != PROD + path: fail(f"canonical {p.canon} on {path}")
    if not (20 <= len(p.title) <= 65): notes.append(f"title length {len(p.title)} on {path}: {p.title}")
    if p.title in titles: fail(f"duplicate title {p.title}: {path} & {titles[p.title]}")
    titles[p.title] = path
    if len(p.meta.get("description", "")) > 170: notes.append(f"description {len(p.meta['description'])} chars on {path}")
    for blk in p.ld:
        try: json.loads(blk)
        except Exception as ex: fail(f"bad JSON-LD on {path}: {ex}")
    if path != "/" and not any('"BreadcrumbList"' in x for x in p.ld): fail(f"no breadcrumb LD on {path}")
    for l in p.links:
        if l.startswith(("mailto:", "#", "data:")): continue
        full = urljoin(u, l)
        if full.startswith(PROD): full = full.replace(PROD, BASE)
        if full.startswith(BASE):
            full = full.split("#")[0]
            if full not in seen: queue.append(full)
        else:
            ext.add(full)

for a in ("/og/og-default.png", "/favicon.svg", "/assets/style.css", "/assets/calc.js", "/assets/ui.js", "/assets/map.js", "/assets/materials-data.js", "/assets/vendor/leaflet/leaflet.js", "/assets/vendor/leaflet/leaflet.css", "/assets/vendor/leaflet/LICENSE.txt", "/llms.txt"):
    st, h, b = get(BASE + a)
    if st != 200: fail(f"{st} {a}")

# 2. external links: official sources + the Local Rules funnel must answer 200 (bot-blocking boards noted)
ext_ok = {}
def get_ext(x):
    last = None
    for i in range(3):
        try:
            st = get(x)[0]
            if st == 200: return st
            last = st
        except Exception as ex: last = f"error {ex}"
        time.sleep(2 * (i + 1))
    return last
for x in sorted({u.split("#")[0] for u in ext}):
    st = get_ext(x); ext_ok[x] = st
    if st != 200:
        if st in (403, 429, 500) and urlparse(x).hostname in BOT_BLOCKED_HOSTS: notes.append(f"external {st} (board blocks scripts; read via fetcher on check date) {x}")
        else: fail(f"external {st} {x}")
for x in ext:
    if urlparse(x).hostname not in ALLOWED_EXT_HOSTS: fail(f"external link to a host outside the allowlist: {x}")

# 3. 404s and exposed files
for pth in ("/nope-does-not-exist/", "/.git/HEAD", "/.git/config", "/package.json", "/package-lock.json", "/.env", "/.env.local", "/.dev.vars", "/wrangler.toml",
            "/src/build.py", "/src/content.py", "/src/materials.json", "/src/calc.py", "/src/pdfgen.py", "/tests/check.py", "/research/raw/", "/REPORT.md", "/VERIFY.md", "/drafts/", "/drafts/social-drafts.md", "/assets/calc.js.map", "/assets/vendor/leaflet/leaflet.js.map", "/node_modules/"):
    st, h, b = get(BASE + pth)
    if st != 404: fail(f"{pth} returned {st}")
st, h, b = get(BASE + "/404.html")
if "noindex" not in h.get("x-robots-tag", ""): fail("no X-Robots-Tag noindex on /404.html")

# 4. static scans of dist
bad_words = [r"sk_live_", r"sk_test_", r"whsec_", r"sb_secret_", r"service_role", r"eyJhbGci", r"rules\.liteflow\.app",
             r"google-analytics", r"gtag\(", r"document\.cookie", r"localstorage", r"sessionstorage", r"xmlhttprequest", r"sourcemappingurl",
             r"guaranteed", r"<img", r"\?ref=", r"utm_", r"[?&]tag=", r"affiliate_id", r"amzn\.to",
             r"get matched", r"contractor network", r"free quotes from", r"top-rated (pros|contractors)", r"we'll connect you", r"2027"]
own_js = {"calc.js", "ui.js", "map.js", "materials-data.js"}
for root, _, files in os.walk(DIST):
    for f in files:
        fp = os.path.join(root, f); rel = os.path.relpath(fp, DIST)
        if f.endswith((".png",)): continue
        try: t = open(fp, encoding="utf-8").read().lower()
        except UnicodeDecodeError: t = open(fp, "rb").read().decode("latin-1").lower()
        vendor = rel.startswith(os.path.join("assets", "vendor"))
        for w in bad_words:
            if vendor and w in (r"<img",): continue
            if re.search(w, t): fail(f"banned term /{w}/ in {rel}")
        if not vendor and "innerhtml" in t: fail(f"innerHTML in {rel}")
        if not vendor and f != "map.js" and "fetch(" in t: fail(f"fetch( outside map.js in {rel}")
        if f.endswith(".map"): fail(f"source map shipped: {f}")
mj = open(os.path.join(DIST, "assets", "map.js")).read()
if mj.count("fetch(") != 1 or 'NOMINATIM = "https://nominatim.openstreetmap.org/search"' not in mj or "fetch(url" not in mj: fail("map.js network use isn't limited to the Nominatim search")
if "https://tile.openstreetmap.org/{z}/{x}/{y}.png" not in mj or "openstreetmap.org/copyright" not in mj: fail("map.js missing OSM tile URL or attribution")
if "maxZoom: 19" not in mj: fail("map.js maxZoom should be 19 (OSM tile policy)")

# 5. disclaimers + funnel + honesty copy
for fp in glob.glob(os.path.join(DIST, "**", "*.html"), recursive=True):
    t = open(fp, encoding="utf-8").read(); rel = os.path.relpath(fp, DIST)
    if "Diamond Ray Inc" not in t: fail(f"no operator on {rel}")
    if "support@liteflow.app" not in t: fail(f"no contact on {rel}")
    if "OpenStreetMap contributors" not in t: fail(f"no OSM attribution in footer of {rel}")
    if "not engineering, construction or professional advice" not in t and rel not in ("privacy/index.html", "disclosure/index.html"): fail(f"no not-advice line in {rel}")
    if 'type="email"' in t: fail(f"email input on {rel}")
    if 'href="/get-quotes/"' in t and "It's our own page" not in t and rel not in ("get-quotes/index.html",) and 'class="shop' in t: fail(f"quotes link box without own-page disclosure in {rel}")
    if "data-calc" in t:
        for s in ("/assets/materials-data.js", "/assets/calc.js", "/assets/ui.js", "/assets/map.js", "/assets/vendor/leaflet/leaflet.js"):
            if s not in t: fail(f"calculator without {s} on {rel}")
        for idn in ('id="m-rows"', 'id="m-print"', 'id="m-map"', 'id="m-material"', 'id="m-shape"', "Estimate only"):
            if idn not in t: fail(f"calculator missing {idn} on {rel}")
for m in MATERIALS:
    rel = f"{m['slug']}/index.html"
    t = open(os.path.join(DIST, rel), encoding="utf-8").read()
    if f'data-calc="{m["id"]}"' not in t: fail(f"no calculator preset on {rel}")
    for w in ('"FAQPage"', '"HowTo"', '"WebApplication"', '"BreadcrumbList"', "Worked example", "The math"):
        if w not in t: fail(f"{rel} missing {w}")
gq = open(os.path.join(DIST, "get-quotes", "index.html"), encoding="utf-8").read()
for w in ("Disclosure:", "don't sell or share your information", "referral or affiliate fees", "don't contact suppliers or contractors for you"):
    if w not in gq: fail(f"get-quotes page missing {w}")
hw = open(os.path.join(DIST, "how-we-check", "index.html"), encoding="utf-8").read()
for v in VERIFY.values():
    if v["url"] not in hw: fail(f"how-we-check missing {v['name']}")
ab = open(os.path.join(DIST, "about", "index.html"), encoding="utf-8").read()
if CHECKED_TXT not in ab or "Check dates" not in ab: fail("about page missing check dates")
pv = open(os.path.join(DIST, "privacy", "index.html"), encoding="utf-8").read()
for w in ("No cookies", "COPPA", "California Consumer Privacy Act", "under 13", "Nominatim", "tile servers"):
    if w not in pv: fail(f"privacy page missing {w}")
tm = open(os.path.join(DIST, "terms", "index.html"), encoding="utf-8").read()
for w in ("no reliance", "not engineering, construction, surveying or other professional advice", "Acceptable use", "Trademarks and no affiliation", "not a survey"):
    if w not in tm: fail(f"terms page missing {w}")
dc = open(os.path.join(DIST, "disclosure", "index.html")).read()
for w in ("no affiliate or referral links", "don't sell, rent or share leads", "Diamond Ray Inc"):
    if w not in dc: fail(f"disclosure page missing {w}")
hd = open(os.path.join(DIST, "_headers")).read()
if "https://:version." not in hd or "X-Robots-Tag: noindex" not in hd: fail("_headers missing preview noindex")
if "img-src 'self' data: https://tile.openstreetmap.org;" not in hd or "connect-src 'self' https://nominatim.openstreetmap.org;" not in hd: fail("CSP map hosts not pinned")
if os.path.isdir(os.path.join(DIST, "functions")) or os.path.exists(os.path.join(DIST, "_worker.js")): fail("Functions/worker present; site must be static")
lt = open(os.path.join(DIST, "llms.txt")).read()
if "Diamond Ray Inc" not in lt or "/mulch-calculator/" not in lt: fail("llms.txt incomplete")

print(f"checked {checked} internal URLs ({len(pages)} in sitemap), {len(ext)} external links")
for x, s in ext_ok.items(): print(f"  ext {s} {x}")
for n in notes: print("  note:", n)
if fails:
    print(f"FAIL ({len(fails)})"); [print("  -", f) for f in fails]; sys.exit(1)
print("PASS")
