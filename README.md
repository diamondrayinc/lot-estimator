# Lot Estimator

Landscape and hardscape material estimator. Type dimensions or draw an area on an OpenStreetMap map and get cubic yards, tons, bags, pallets, sod rolls, pavers, base and sand with a waste factor. All math runs in the browser.

A free tool from [Diamond Ray Inc](mailto:support@liteflow.app). Questions and corrections: support@liteflow.app.

## Local Rules API

The rules data behind several Diamond Ray tools comes from **[Local Rules API](https://local-rules.vercel.app/)**, a citation-backed lookup of local business rules from official government sources (read-only public endpoint: `https://local-rules.vercel.app/v1/`). This repository links back to it so you can look up the same kind of records for your own city.

## Disclaimer: accuracy and no reliance

This tool gives rough estimates for planning. Real quantities depend on site conditions, products and supplier practices, and prices change. Confirm quantities and prices with your supplier before ordering.

Everything here is provided "as is", without warranty of any kind (see the LICENSE). Diamond Ray Inc and the contributors are not liable for decisions made using this software or its data.

## Trademarks and affiliation

Company, product and brand names are the property of their owners and are used only to identify the things being discussed. This project is not affiliated with, endorsed by or sponsored by the suppliers named. No third-party logos or trademarked artwork are included.

## Data and sources

| File | What it is |
|---|---|
| `src/materials.json` | Material density, bag-size and coverage assumptions, and links to four supplier calculators (Quikrete, Kurtz Bros, Krevel Supply, TriTurf Sod) whose sample results are compared on the site (read 2026-11-22). |

Licensing of the data: Densities and coverage are common industry assumptions; the supplier comparison figures are facts read from those suppliers' public calculators. No supplier text, images or logos are included.  Leaflet 1.x is bundled under BSD-2-Clause (src/assets/vendor/leaflet/LICENSE.txt). Map tiles and address search are fetched live from OpenStreetMap (© OpenStreetMap contributors, ODbL) and are subject to the OSM tile usage policy; use your own tile provider for heavy production traffic.

## Run it

Needs Python 3.10+ and (for the tests only) Node 18+. The build uses the Python standard library only.

```bash
cd src && python3 build.py      # writes the static site to dist/
cd .. && python3 -m http.server 8000 --directory dist   # open http://127.0.0.1:8000
```

Optional:
- `cd src && python3 pdfgen.py` renders the PDF downloads and social image (needs `pip install playwright` and a Chrome/Chromium install).

## Tests

- browser checks such as `python3 tests/calc_check.py http://127.0.0.1:8000` or `tests/e2e_check.py` (need `pip install playwright`, a running local server, and the build above; each file's header shows its default port)
- `python3 tests/check.py http://127.0.0.1:PORT` crawls the built site (headers, SEO, links, banned-string scan). It expects Cloudflare Pages-style `_headers`, so run it against `npx wrangler pages dev dist --port PORT`; some checks also request third-party sites.

## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Diamond Ray Inc.
