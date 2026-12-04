"""Do restricted months show lower traffic? 2014-25 version. Standard library only.

For each counter-month, ratio = value / median of the same calendar month in the
other years (2020 is excluded both as a target and as a reference, because of
COVID). Compares:
  * months the restriction register names as affected at the counter's site code
    (site codes exist for register years 2014-21 only), by category and duration;
  * cells the 2014 report itself shades as "Road Closure" / "Road Restriction".
Exploratory only: no model, no tuning. Run after combine_madt.py.
"""
import csv, json, statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cells = [c for c in csv.DictReader(open(ROOT / "research/audit/madt_long_2014_2025.csv"))
         if c["direction"] == "Both" and c["units"] == "Veh" and c["value"] != ""]
reg = json.load(open(ROOT / "data/nt.json"))["register"]

s = defaultdict(dict); shade = {}
for c in cells:
    k = (int(c["report_year"]), int(c["month"]))
    s[c["site"]][k] = float(c["value"]); shade[(c["site"],) + k] = c["shade"]

affected = defaultdict(list)  # (site, year, month) -> [(category, days)]
for r in reg:
    if r["site"]:
        for m in r["affectedMonths"]:
            affected[(r["site"], r["year"], m)].append((r["category"], r["days"] or 0))

def ratio(site, y, m):
    ser = s[site]
    others = [ser[(yy, m)] for yy in range(2014, 2026) if yy not in (y, 2020) and (yy, m) in ser]
    if len(others) < 4: return None
    med = statistics.median(others)
    return ser[(y, m)] / med if med > 0 else None

groups = defaultdict(list)
for site, ser in s.items():
    for (y, m) in ser:
        if y == 2020: continue
        r = ratio(site, y, m)
        if r is None: continue
        lab = shade.get((site, y, m), "")
        if lab in ("Road Closure", "Road Closure & Restriction"): groups["2014 PDF: shaded closure"].append(r)
        if lab in ("Road Restriction", "Road Closure & Restriction"): groups["2014 PDF: shaded restriction"].append(r)
        if lab in ("Adjusted Data", "unkeyed", "shaded"): groups["shaded adjusted/unkeyed"].append(r)
        if y > 2021: continue                       # register has no site codes after 2021
        hits = affected.get((site, y, m))
        if not hits:
            groups["register 2014-21: no restriction"].append(r); continue
        groups["register: any restriction"].append(r)
        cats = {c for c, _ in hits}; days = max(d for _, d in hits)
        if "Road Closed" in cats: groups["register: road closed"].append(r)
        if cats & {"Road Closed", "Vehicle/Weight Restriction", "4WD / High Clearance"}:
            groups["register: closed/weight/4WD"].append(r)
        for t in (14, 30, 60):
            if days >= t: groups[f"register: any, >= {t} days"].append(r)
        if "Road Closed" in cats and days >= 14: groups["register: road closed >= 14 days"].append(r)

print("ratio = month / median of same month in other years (2020 excluded)\n")
print(f"{'group':38s} {'n':>6s} {'median':>7s} {'<0.8':>6s} {'<0.5':>6s}")
for k, v in groups.items():
    print(f"{k:38s} {len(v):6d} {statistics.median(v):7.3f} {sum(x<0.8 for x in v)/len(v):6.1%} {sum(x<0.5 for x in v)/len(v):6.1%}")
