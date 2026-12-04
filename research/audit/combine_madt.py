"""Combine monthly counter data into one 2014-25 long file. Standard library only.

Report years 2019-23 come from the portal workbooks (madt_long_2019_2023.csv);
2014-18 and 2024-25 come from the report PDFs (madt_long_pdf.csv). Each report's
Tables 1.2/2.2 cover that report's own year, so report_year is the data year.

Flags:
  shade        what the source marked on the cell: the PDF key label
               ("Road Closure", "Road Restriction", "Adjusted Data", ...), "unkeyed"
               for PDF shading with no matching key, or "shaded" for workbook fill
  flagged      1 if the cell is shaded in any way (treat as possibly imputed)

Run after extract_madt.py and extract_madt_pdf.py:
  python3 research/audit/combine_madt.py
"""
import csv
from pathlib import Path

AUD = Path(__file__).resolve().parent
FIELDS = ["report_year", "source", "table", "region", "site", "road", "location", "direction",
          "units", "month", "value", "shade", "flagged", "printed_aadt"]

out = []
for c in csv.DictReader(open(AUD / "madt_long_2019_2023.csv")):
    out.append({"report_year": c["report_year"], "source": "portal xls", "table": c["table"],
                "region": c["region"], "site": c["site"], "road": c["road"], "location": c["location"],
                "direction": c["direction"], "units": c["units"], "month": c["month"],
                "value": c["value"].removesuffix(".0"),
                "shade": ("Adjusted Data" if c["flag_adjusted_key"] == "1" else "shaded") if c["fill_colour"] else "",
                "flagged": int(bool(c["fill_colour"])), "printed_aadt": ""})

pdf = list(csv.DictReader(open(AUD / "madt_long_pdf.csv")))
aadt = {(c["report_year"], c["site"], c["direction"], c["units"]): c["value"] for c in pdf if c["month"] == "13"}
for c in pdf:
    if c["month"] == "13":
        continue
    shade = "unkeyed" if c["shade"].startswith("unkeyed") else c["shade"]
    out.append({"report_year": c["report_year"], "source": "report pdf", "table": c["table"],
                "region": c["region"], "site": c["site"], "road": c["road"], "location": c["location"],
                "direction": c["direction"], "units": c["units"], "month": c["month"], "value": c["value"],
                "shade": shade, "flagged": int(bool(shade)),
                "printed_aadt": aadt.get((c["report_year"], c["site"], c["direction"], c["units"]), "")})

out.sort(key=lambda r: (int(r["report_year"]), r["table"], r["site"], r["direction"], int(r["month"])))
with open(AUD / "madt_long_2014_2025.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader(); w.writerows(out)
print(f"wrote madt_long_2014_2025.csv: {len(out)} cells, "
      f"years {sorted({int(r['report_year']) for r in out})}")
