"""Audit monthly counter data for paper A. Standard library only.

Run after extract_madt.py:  python3 research/audit/audit_madt.py
Prints the findings and writes research/audit/station_coverage_2019_2023.csv.
"""
import csv, statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUD = ROOT / "research" / "audit"
cells = list(csv.DictReader(open(AUD / "madt_long_2019_2023.csv")))
panel = {(r["site"], int(r["year"])): int(r["aadt"]) for r in csv.DictReader(open(ROOT / "data/traffic_panel_2014_2025.csv"))}
panel_sites = {s for s, _ in panel}
register = list(csv.DictReader(open(ROOT / "data/closure_register_2014_2025.csv")))

print("== cells per file:", Counter((c["report_year"], c["table"]) for c in cells))
print("== direction labels:", Counter(c["direction"] for c in cells).most_common())
print("== units:", Counter(c["units"] for c in cells).most_common())
print("== non-numeric raw values:", Counter(c["raw_if_not_number"] for c in cells if c["value"] == "").most_common(8))
print("== shaded cells by file (colour: count, has key):")
for key, n in sorted(Counter((c["report_year"], c["table"], c["fill_colour"], c["file_has_key"]) for c in cells if c["fill_colour"]).items()):
    print("  ", key, n)

both = [c for c in cells if c["direction"].lower() == "both" and c["units"].lower().startswith("veh")]
series = defaultdict(dict); meta = {}; shaded = defaultdict(set)
for c in both:
    k = (int(c["report_year"]), int(c["month"]))
    if c["value"] != "": series[c["site"]][k] = float(c["value"])
    if c["fill_colour"]: shaded[c["site"]].add(k)
    meta[c["site"]] = (c["road"], c["location"], c["region"], c["table"])

years = sorted({int(c["report_year"]) for c in cells}); full = len(years) * 12
cov_rows = []
for site, s in sorted(series.items()):
    yrs_present = sorted({y for y, _ in s})
    gaps, run, longest = 0, 0, 0
    for y in years:
        for m in range(1, 13):
            if (y, m) in s: run = 0
            else: gaps += 1; run += 1; longest = max(longest, run)
    cov_rows.append({"site": site, "road": meta[site][0], "location": meta[site][1], "region": meta[site][2],
        "table": meta[site][3], "months_present": len(s), "months_possible": full, "missing": gaps,
        "longest_gap_months": longest, "shaded_months": len(shaded[site]),
        "years_present": " ".join(map(str, yrs_present)), "in_73_panel": int(site in panel_sites)})
with open(AUD / "station_coverage_2019_2023.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(cov_rows[0])); w.writeheader(); w.writerows(cov_rows)

n = len(cov_rows)
complete = [r for r in cov_rows if r["missing"] == 0]
print(f"\n== vehicle 'Both' series: {n} counters; complete {full}/{full} months: {len(complete)}; "
      f"complete & unshaded: {sum(r['shaded_months']==0 for r in complete)}")
print("   by table:", Counter(r["table"] for r in cov_rows), "complete by table:", Counter(r["table"] for r in complete))
print("   missing-month distribution:", sorted(Counter(r["missing"] for r in cov_rows).items()))
print("   in 73-station panel:", sum(r["in_73_panel"] for r in cov_rows), "of", len(panel_sites),
      "| panel & complete:", sum(r["in_73_panel"] for r in complete))

# Cross-check: mean of 12 monthly values vs the AADT the 2025 report gives that year.
diffs = []
for site, s in series.items():
    for y in years:
        vals = [s.get((y, m)) for m in range(1, 13)]
        if None not in vals and (site, y) in panel:
            diffs.append((abs(statistics.mean(vals) / panel[(site, y)] - 1) * 100, site, y))
diffs.sort(reverse=True)
print(f"\n== monthly-mean vs annual AADT (2025 report): {len(diffs)} station-years; "
      f"median gap {statistics.median(d for d,_,_ in diffs):.1f}%; >5%: {sum(d>5 for d,_,_ in diffs)}; >20%: {sum(d>20 for d,_,_ in diffs)}")
print("   largest:", [(f"{d:.0f}%", s, y) for d, s, y in diffs[:6]])

# Closure linkage: register rows naming a counter site, 2019-23 and all years.
reg_sites = Counter(r["site"] for r in register if r["site"])
reg_sites_1923 = Counter(r["site"] for r in register if r["site"] and 2019 <= int(r["year"]) <= 2023)
linked = [r for r in cov_rows if r["site"] in reg_sites_1923]
print(f"\n== register rows with a site code: {sum(reg_sites.values())} of {len(register)}; distinct sites {len(reg_sites)}")
print(f"   counters with monthly data AND register rows 2019-23: {len(linked)} "
      f"({sum(reg_sites_1923[r['site']] for r in linked)} rows); complete among them: {sum(r['missing']==0 for r in linked)}")
print("   top linked:", [(r["site"], r["road"], reg_sites_1923[r["site"]]) for r in sorted(linked, key=lambda r: -reg_sites_1923[r["site"]])[:8]])
print("   register site-code prefixes:", Counter(s[:3] for s in reg_sites).most_common(6))
