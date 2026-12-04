"""First look: do months with a recorded restriction at a counter show lower traffic?

For each counter-month in 2019-23, ratio = value / median of the same calendar
month in the other years. Compare months the restriction register names as
affected at that counter's site code against all other months. Exploratory only:
no model, no tuning. Standard library; run after extract_madt.py.
"""
import csv, json, statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cells = [c for c in csv.DictReader(open(ROOT / "research/audit/madt_long_2019_2023.csv"))
         if c["direction"] == "Both" and c["value"] != ""]
reg = json.load(open(ROOT / "data/nt.json"))["register"]
s = defaultdict(dict)
for c in cells: s[c["site"]][(int(c["report_year"]), int(c["month"]))] = float(c["value"])
affected = defaultdict(set)  # (site, year, month) -> categories
for r in reg:
    if r["site"] and 2019 <= r["year"] <= 2023:
        for m in r["affectedMonths"]: affected[(r["site"], r["year"], m)] = affected.get((r["site"], r["year"], m), set()) | {r["category"]}

def ratios(skip_2020):
    out = defaultdict(list)
    for site, ser in s.items():
        if len(ser) < 60: continue
        for (y, m), v in ser.items():
            if skip_2020 and y == 2020: continue
            others = [ser[(yy, m)] for yy in range(2019, 2024) if yy != y and (yy, m) in ser and not (skip_2020 and yy == 2020)]
            if len(others) < 2 or statistics.median(others) <= 0: continue
            ratio = v / statistics.median(others)
            cats = affected.get((site, y, m))
            out["no restriction"].append(ratio)
            if cats:
                out["any restriction"].append(ratio); out["no restriction"].pop()
                if "Road Closed" in cats: out["road closed"].append(ratio)
    return out

for skip in (False, True):
    print(f"\n== {'excluding 2020 (COVID)' if skip else 'all years 2019-23'}")
    for k, v in ratios(skip).items():
        print(f"  {k:16s} n={len(v):5d}  median ratio {statistics.median(v):.3f}  share <0.8: {sum(x<0.8 for x in v)/len(v):.1%}  share <0.5: {sum(x<0.5 for x in v)/len(v):.1%}")
