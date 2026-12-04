"""Audit the combined 2014-25 monthly counter data for paper A. Standard library only.

Run after combine_madt.py:  python3 research/audit/audit_2014_2025.py
Prints the findings and writes research/audit/station_coverage_2014_2025.csv.
"""
import csv, statistics
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUD = ROOT / "research" / "audit"
cells = list(csv.DictReader(open(AUD / "madt_long_2014_2025.csv")))
panel = {(r["site"], int(r["year"])): int(r["aadt"]) for r in csv.DictReader(open(ROOT / "data/traffic_panel_2014_2025.csv"))}
panel_sites = {s for s, _ in panel}
YEARS = list(range(2014, 2026)); FULL = len(YEARS) * 12

print("== cells per year:", sorted(Counter(int(c["report_year"]) for c in cells).items()))
print("== flagged cells by year and label:")
for k, n in sorted(Counter((c["report_year"], c["shade"]) for c in cells if c["flagged"] == "1").items()):
    print("  ", k, n)

both = [c for c in cells if c["direction"] == "Both" and c["units"] == "Veh"]
series = defaultdict(dict); flagged = defaultdict(set); meta = {}; locs = defaultdict(set)
for c in both:
    k = (int(c["report_year"]), int(c["month"]))
    if c["value"] != "": series[c["site"]][k] = float(c["value"])
    if c["flagged"] == "1": flagged[c["site"]].add(k)
    meta[c["site"]] = (c["road"], c["region"], c["table"])
    locs[c["site"]].add(c["location"].split(" | ")[0].strip().lower())

cov = []
for site, s in sorted(series.items()):
    missing = run = longest = 0
    for y in YEARS:
        for m in range(1, 13):
            if (y, m) in s: run = 0
            else: missing += 1; run += 1; longest = max(longest, run)
    yrs = sorted({y for y, _ in s})
    cov.append({"site": site, "road": meta[site][0], "region": meta[site][1], "table": meta[site][2],
                "months_present": len(s), "months_possible": FULL, "missing": missing,
                "longest_gap_months": longest, "flagged_months": len(flagged[site]),
                "first_year": yrs[0], "last_year": yrs[-1], "years_present": len(yrs),
                "location_variants": len(locs[site]), "in_73_panel": int(site in panel_sites)})
with open(AUD / "station_coverage_2014_2025.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(cov[0])); w.writeheader(); w.writerows(cov)

complete = [r for r in cov if r["missing"] == 0]
print(f"\n== vehicle 'Both' series: {len(cov)} counters")
print(f"   complete {FULL}/{FULL} months: {len(complete)} "
      f"(urban {sum(r['table']=='1.2' for r in complete)}, rural {sum(r['table']=='2.2' for r in complete)}); "
      f"complete & never flagged: {sum(r['flagged_months']==0 for r in complete)}")
for k in (132, 120, 108, 96):
    print(f"   >= {k} months present: {sum(r['months_present']>=k for r in cov)}")
print("   in 73-station panel:", sum(r["in_73_panel"] for r in cov), "| panel & complete:",
      sum(r["in_73_panel"] for r in complete))
print("   incomplete panel counters:", [(r["site"], r["missing"]) for r in cov if r["in_73_panel"] and r["missing"]])
print("   years-present distribution:", sorted(Counter(r["years_present"] for r in cov).items()))
print("   counters whose location text changes across years:",
      sum(r["location_variants"] > 1 for r in cov), "(spelling or relocation; check before modelling)")

diffs = []
for site, s in series.items():
    for y in YEARS:
        vals = [s.get((y, m)) for m in range(1, 13)]
        if None not in vals and (site, y) in panel and panel[(site, y)]:
            diffs.append((abs(statistics.mean(vals) / panel[(site, y)] - 1) * 100, site, y))
diffs.sort(reverse=True)
print(f"\n== monthly mean vs panel AADT: {len(diffs)} station-years; median gap "
      f"{statistics.median(d for d, _, _ in diffs):.2f}%; >5%: {sum(d>5 for d,_,_ in diffs)}; >20%: {sum(d>20 for d,_,_ in diffs)}")
print("   >5% by year:", sorted(Counter(y for d, _, y in diffs if d > 5).items()))
print("   largest:", [(f"{d:.0f}%", s, y) for d, s, y in diffs[:8]])

print("\n== flagged months per year in complete counters:",
      sorted(Counter(y for r in complete for (y, _) in flagged[r["site"]]).items()))
