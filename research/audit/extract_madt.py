"""Extract monthly ADT (MADT) per primary counter from NT Annual Traffic Report workbooks.

Reads Tables 1.2 (urban primary) and 2.2 (rural primary) .xls files saved in
research/sources/portal/ as <year>_<table>_*.xls and writes a long CSV with one
row per station, direction, month. Each value keeps the cell's fill colour,
because some workbooks shade adjusted (imputed) months.

Run:  python -I research/audit/extract_madt.py   (needs xlrd 2.x for .xls)
"""
import csv, re, sys
from pathlib import Path
import xlrd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "research" / "sources" / "portal"
OUT = ROOT / "research" / "audit" / "madt_long_2019_2023.csv"
MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]

rows = []
for path in sorted(SRC.glob("*_madt.xls")):
    year = int(path.name[:4]); table = path.name.split("_")[1]
    book = xlrd.open_workbook(str(path), formatting_info=True)
    def shade(sheet, r, c):
        bg = book.xf_list[sheet.cell_xf_index(r, c)].background
        return bg.pattern_colour_index if bg.fill_pattern else ""
    # A key cell reading "Adjusted Data" names the colour used for adjusted months.
    key_colours = set()
    for sheet in book.sheets():
        for r in range(min(4, sheet.nrows)):
            for c in range(sheet.ncols):
                if "adjusted" in str(sheet.cell_value(r, c)).lower():
                    key_colours.add(shade(sheet, r, c))
    for sheet in book.sheets():
        header = next((r for r in range(sheet.nrows)
                       if str(sheet.cell_value(r, 4)).strip() == "Jan"), None)
        if header is None:
            print(f"warn: no header in {path.name}/{sheet.name}", file=sys.stderr); continue
        region = next((str(v).split(":", 1)[1].strip() for r in range(header)
                       for v in sheet.row_values(r) if str(v).startswith("Region:")), sheet.name)
        site = road = location = None
        for r in range(header + 1, sheet.nrows):
            vals = sheet.row_values(r)
            if str(vals[1]).strip():
                site, road = str(vals[1]).strip(), str(vals[0]).strip()
                location = str(sheet.cell_value(r + 1, 0)).strip() if r + 1 < sheet.nrows else ""
            direction = str(vals[2]).strip()
            if not site or not direction:
                if not any(str(v).strip() for v in vals): site = None
                continue
            for i, month in enumerate(MONTHS):
                c = 4 + i
                cell = sheet.cell(r, c)
                value = cell.value if cell.ctype == xlrd.XL_CELL_NUMBER else None
                raw = "" if value is not None else str(cell.value).strip()
                colour = shade(sheet, r, c)
                rows.append({
                    "report_year": year, "table": table, "region": region, "site": site,
                    "road": road, "location": location, "direction": direction,
                    "units": str(vals[3]).strip(), "month": i + 1, "value": value,
                    "raw_if_not_number": raw, "fill_colour": colour,
                    "flag_adjusted_key": int(colour != "" and colour in key_colours),
                    "file_has_key": int(bool(key_colours)),
                })

with OUT.open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} cells")
