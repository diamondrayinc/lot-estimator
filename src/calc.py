"""Lot & material estimator math (Python mirror of assets/calc.js). Used at build time for the no-JS default results
and by tests/calc_check.py to confirm the browser math matches. Estimates only."""
import json, math, os, re
DATA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "materials.json")))
MATS = {m["id"]: m for m in DATA["materials"]}
EPS = 1e-9

def num(x):
    t = str("" if x is None else x).replace(",", "").strip()
    if not re.fullmatch(r"[+-]?(\d+\.?\d*|\.\d+)", t): return None
    v = float(t)
    return v if v >= 0 else None
def clamp(v, lo, hi, d):
    if v is None: return d
    return max(lo, min(hi, v))
def r2(x): return math.floor(x * 100 + EPS + 0.5) / 100
def r1(x): return math.floor(x * 10 + EPS + 0.5) / 10
def fmt(x, dp=2):
    v = math.floor(abs(x) * 10 ** dp + EPS + 0.5) / 10 ** dp
    whole = int(math.floor(v + EPS)); frac = int(round((v - whole) * 10 ** dp))
    if frac >= 10 ** dp: whole += 1; frac = 0
    t = f"{whole:,}"
    if frac: t += "." + str(frac).rjust(dp, "0").rstrip("0")
    return ("-" if x < 0 and (whole or frac) else "") + t
def plural(n, one, many): return one if n == 1 else many
def up(x): return int(math.ceil(x - EPS)) if x > 0 else 0

def area_from(s):
    shape = s.get("shape", "rect")
    if shape == "rect": return (num(s.get("len")) or 0) * (num(s.get("wid")) or 0)
    if shape == "circle":
        d = num(s.get("dia")) or 0
        return math.pi * d * d / 4
    if shape == "tri": return (num(s.get("base")) or 0) * (num(s.get("height")) or 0) / 2
    return num(s.get("area")) or 0

def defaults(m):
    d = {"shape": "rect", "len": "20", "wid": "10", "dia": "", "base": "", "height": "", "area": "", "waste": "10"}
    if m["kind"] in ("bulk", "concrete"):
        d.update(depth=str(m["depth"]), density=str(m["density"]))
        for i, b in enumerate(m["bags"]): d[f"pp{i}"] = str(b["perPallet"])
    if m["kind"] == "concrete": d.update(len="10", wid="10", waste="5")
    if m["kind"] == "sod": d.update(len="50", wid="20", roll=str(m["rollSqFt"]), spallet=str(m["palletSqFt"]))
    if m["kind"] == "pavers": d.update(len="12", wid="12", pl=str(m["paverL"]), pw=str(m["paverW"]), ppallet=str(m["palletSqFt"]),
                                       basein=str(m["baseIn"]), sandin=str(m["sandIn"]))
    return d

def compute(mid, s):
    m = MATS.get(mid)
    if not m: return {"error": "unknown material"}
    notes = []
    area = clamp(area_from(s), 0, 10000000, 0)
    waste = clamp(num(s.get("waste")), 0, 50, 10)
    f = 1 + waste / 100
    out = {"material": mid, "kind": m["kind"], "area": r1(area), "waste": r2(waste), "areaW": r1(area * f), "rows": []}
    if area <= 0: notes.append("Enter the size of the area, or draw it on the map.")
    rows = out["rows"]
    if m["kind"] in ("bulk", "concrete"):
        depth = clamp(num(s.get("depth")), 0, 120, m["depth"])
        dens = clamp(num(s.get("density")), 0.05, 5, m["density"])
        cuft = area * depth / 12 * f
        yd3 = cuft / 27
        rows.append(["Volume", f"{fmt(cuft, 1)} cu ft"])
        rows.append(["Cubic yards", f"{fmt(yd3)} cu yd"])
        rows.append(["Whole cubic yards to order (rounded up)", f"{fmt(up(yd3), 0)} cu yd"])
        rows.append(["Weight (tons)", f"{fmt(yd3 * dens)} tons at {fmt(dens)} tons per cu yd"])
        for i, b in enumerate(m["bags"]):
            pp = clamp(num(s.get(f"pp{i}")), 1, 500, b["perPallet"])
            n = up(cuft / b["cuft"])
            rows.append([b["label"], f"{fmt(n, 0)} {plural(n, 'bag', 'bags')}"])
            rows.append([f"Pallets of {b['label'].split(' (')[0]}s ({fmt(pp, 0)} per pallet)", f"{fmt(n / pp)} pallets ({up(n / pp)} whole {plural(up(n / pp), 'pallet', 'pallets')})"])
        if depth <= 0: notes.append("Enter a depth greater than zero.")
        out.update(depth=r2(depth), density=r2(dens), cuft=r1(cuft), yd3=r2(yd3), tons=r2(yd3 * dens))
    elif m["kind"] == "sod":
        roll = clamp(num(s.get("roll")), 1, 1000, m["rollSqFt"])
        pal = clamp(num(s.get("spallet")), 10, 5000, m["palletSqFt"])
        sq = area * f
        rows.append(["Sod to order", f"{fmt(sq, 1)} sq ft"])
        rows.append([f"Sod rolls ({fmt(roll, 1)} sq ft each)", f"{fmt(up(sq / roll), 0)} {plural(up(sq / roll), 'roll', 'rolls')}"])
        rows.append([f"Pallets ({fmt(pal, 1)} sq ft each)", f"{fmt(sq / pal)} pallets ({up(sq / pal)} whole {plural(up(sq / pal), 'pallet', 'pallets')})"])
        out.update(sqft=r1(sq), rolls=up(sq / roll), pallets=up(sq / pal))
    elif m["kind"] == "pavers":
        pl = clamp(num(s.get("pl")), 1, 60, m["paverL"]); pw = clamp(num(s.get("pw")), 1, 60, m["paverW"])
        pal = clamp(num(s.get("ppallet")), 1, 1000, m["palletSqFt"])
        bi = clamp(num(s.get("basein")), 0, 24, m["baseIn"]); si = clamp(num(s.get("sandin")), 0, 6, m["sandIn"])
        sq = area * f
        per = 144 / (pl * pw)
        cnt = up(sq * per)
        byd = sq * bi / 12 / 27; syd = sq * si / 12 / 27
        rows.append(["Paver area to order", f"{fmt(sq, 1)} sq ft"])
        rows.append([f"Pavers ({fmt(pl)} x {fmt(pw)} in, about {fmt(per)} per sq ft)", f"{fmt(cnt, 0)} pavers"])
        rows.append([f"Pallets ({fmt(pal, 1)} sq ft each)", f"{fmt(sq / pal)} pallets ({up(sq / pal)} whole {plural(up(sq / pal), 'pallet', 'pallets')})"])
        rows.append([f"Crushed stone base ({fmt(bi)} in)", f"{fmt(byd)} cu yd, about {fmt(byd * m['baseDensity'])} tons"])
        rows.append([f"Bedding sand ({fmt(si)} in)", f"{fmt(syd)} cu yd, about {fmt(syd * m['sandDensity'])} tons"])
        out.update(sqft=r1(sq), pavers=cnt, pallets=up(sq / pal), baseYd3=r2(byd), sandYd3=r2(syd))
    out["notes"] = notes + ["Estimate only. Waste of " + fmt(waste) + "% is included. Confirm quantities with your supplier before you order."]
    out["summary"] = f"{m['name']}: {fmt(area, 1)} sq ft" + (f" at {fmt(clamp(num(s.get('depth')), 0, 120, m['depth']))} in deep" if m["kind"] in ("bulk", "concrete") else "") + f", plus {fmt(waste)}% waste."
    return out
