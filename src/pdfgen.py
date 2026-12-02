#!/usr/bin/env python3
"""Build the site, then render the OG image with Playwright + system Chrome. Output: ../dist/og/og-default.png."""
import os, tempfile
import build

DIST = os.path.abspath(build.DIST); TMP = tempfile.mkdtemp(prefix="le-")

def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(DIST, "og"), exist_ok=True)
    f = os.path.join(TMP, "og.html")
    open(f, "w").write("""<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;width:1200px;height:630px}body{background:#3d2a14;display:flex;align-items:center;justify-content:center;font-family:system-ui,sans-serif}
.c{width:1120px;height:550px;background:#fbf8f2;border-radius:28px;border:10px solid #f3c27a;box-sizing:border-box;padding:56px;display:flex;flex-direction:column;justify-content:center}
.k{color:#5f8f3a;font-size:30px;margin:0 0 18px;font-weight:600}.t{font-size:64px;color:#3d2a14;font-weight:800;margin:0 0 20px;line-height:1.1}.s{font-size:30px;color:#1d1f2b;margin:0 0 28px}.g{color:#5a5e72;font-size:24px;letter-spacing:2px}</style></head>
<body><div class="c"><p class="k">draw it on a map &middot; or type the size</p><p class="t">How much mulch, gravel, soil or concrete do you need?</p><p class="s">Cubic yards, tons, bags, pallets, sod rolls and pavers, with a printable list</p><p class="g">LOT ESTIMATOR &middot; FREE &middot; ESTIMATES ONLY</p></div></body></html>""")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1200, "height": 630}); pg.goto("file://" + f); pg.screenshot(path=os.path.join(DIST, "og", "og-default.png")); pg.close()
        b.close()
    print("og ok")

if __name__ == "__main__":
    build.main(); main()
