"""Extract monthly ADT (MADT) per primary counter from NT Annual Traffic Report PDFs.

Reads Tables 1.2 (urban primary) and 2.2 (rural primary) from the report PDFs in
research/sources/pdf/annual-traffic-report-<year>.pdf and writes a long CSV with
one row per station, direction and month (month 13 = the printed AADT).

The PDFs shade some cells and print a colour key on each page (for example
"Road Closure", "Road Restriction", "Adjusted Data"). Each value keeps the label
of the key colour whose shaded rectangle covers it.

Run:  python3 -I research/audit/extract_madt_pdf.py [years...]   (needs pdfplumber)
"""
import csv, re, statistics, sys
from pathlib import Path
import pdfplumber

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "research" / "sources" / "pdf"
OUT = ROOT / "research" / "audit" / "madt_long_pdf.csv"
MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec","AADT"]
DIRS = {"Inbound","Outbound","Both"}
SITE = re.compile(r"^[A-Z]{5}\d{3}[A-Z]?$")
NUM = re.compile(r"^\d[\d,]*$")
YEARS = [int(y) for y in sys.argv[1:]] or [2014, 2015, 2016, 2017, 2018, 2024, 2025]


def lines_of(words, tol=3):
    """Group words into text lines by their top coordinate."""
    out = []
    for w in sorted(words, key=lambda w: (w["top"], w["x0"])):
        if out and abs(out[-1][0] - w["top"]) <= tol:
            out[-1][1].append(w)
        else:
            out.append([w["top"], [w]])
    return [sorted(ws, key=lambda w: w["x0"]) for _, ws in out]


def inside(w, r, pad=1):
    cx, cy = (w["x0"] + w["x1"]) / 2, (w["top"] + w["bottom"]) / 2
    return r["x0"] - pad <= cx <= r["x1"] + pad and r["top"] - pad <= cy <= r["bottom"] + pad


def colour(r):
    c = r.get("non_stroking_color")
    return tuple(round(float(v), 3) for v in c) if isinstance(c, (list, tuple)) else c


def layout(page):
    """Words and rectangles in reading orientation.

    The 2024-25 reports draw the tables as text rotated 90 degrees on portrait
    pages; rotate those coordinates back so rows run left to right.
    """
    page = page.dedupe_chars()
    rotated = sum(not c["upright"] for c in page.chars) > len(page.chars) / 2
    if not rotated:
        return page.extract_words(), list(page.rects)
    W = page.width
    def turn(o):
        o = dict(o)
        x0, x1, top, bottom = o["x0"], o["x1"], o["top"], o["bottom"]
        o.update(x0=top, x1=bottom, top=W - x1, bottom=W - x0, doctop=W - x1,
                 width=bottom - top, height=x1 - x0)
        if "upright" in o:
            o["upright"] = True
        return o
    chars = [turn(c) for c in page.chars if not c["upright"]]
    words = pdfplumber.utils.extract_words(chars)
    return words, [turn(r) for r in page.rects]


rows, problems = [], []
for year in YEARS:
    pdf = pdfplumber.open(str(SRC / f"annual-traffic-report-{year}.pdf"))
    last_edges = None
    for pno, page in enumerate(pdf.pages, start=1):
        words, rects = layout(page)
        lines = lines_of(words)
        text = "\n".join(" ".join(w["text"] for w in ln) for ln in lines)
        m = re.search(r"Table:\s*(1\.2|2\.2)\s+Calculated AADT and Monthly ADT", text)
        if not m:
            continue
        table = m.group(1)
        hdr = next((ln for ln in lines if [w["text"] for w in ln].count("Jan") == 1
                    and any(w["text"] == "AADT" for w in ln)), None)
        if hdr is None:
            problems.append(f"{year} p{pno}: no header row"); continue
        hdr_top = hdr[0]["top"]
        # Take the 13 headings from "Jan" by position: some pages misprint a month name.
        jan = [w["text"] for w in hdr].index("Jan")
        heads = hdr[jan:jan + 13]
        if len(heads) != 13 or heads[-1]["text"] != "AADT":
            problems.append(f"{year} p{pno}: odd header {[w['text'] for w in hdr]}"); continue
        col_x = [w["x0"] for w in heads]
        site_x = next((w["x0"] for w in hdr if w["text"] == "Station"), None)
        printed_year = re.search(r"Year:\s*(\d{4})", text)
        region = re.search(r"Region:\s*([^\n]+)", text)
        region = region.group(1).strip() if region else ""
        # Shaded rectangles: the key ones sit above the header and contain label words.
        fills = [r for r in rects if r["width"] > 3 and r["height"] > 3
                 and colour(r) not in (None, 0, 1, (0,), (1,), (1.0, 1.0, 1.0), (0.0, 0.0, 0.0))]
        key = {}
        for r in fills:
            if r["bottom"] <= hdr_top + 1:
                label = " ".join(w["text"] for w in words if inside(w, r) and w["text"] != "Key:")
                if label:
                    key[colour(r)] = label
        cells = [r for r in fills if r["top"] > hdr_top + 1]

        site = road = None; loc_lines = []; pending = []
        for ln in lines:
            if ln[0]["top"] <= hdr_top + 1:
                continue
            texts = [w["text"] for w in ln]
            if any(t.startswith("Total") for t in texts) or (texts and texts[0] == "Table"):
                site = None; continue
            label_words = [w for w in ln if site_x is not None and w["x1"] < site_x - 2]
            code = next((w["text"] for w in ln if SITE.match(w["text"])), None)
            direction = next((t for t in texts if t in DIRS), None)
            if code:
                site, road, loc_lines = code, " ".join(w["text"] for w in label_words), []
            elif label_words and site:
                loc_lines.append(" ".join(w["text"] for w in label_words))
            if not (site and direction):
                continue
            units_i = texts.index(direction) + 1
            units = texts[units_i] if units_i < len(texts) else ""
            nums = [w for w in ln if NUM.match(w["text"]) and w["x0"] > col_x[0] - 25]
            pending.append((site, road, direction, units, nums, loc_lines))

        # Values are right-aligned under their headings. Calibrate each column's right
        # edge from rows that fill all 13 columns; otherwise reuse earlier offsets.
        full = [n for *_, n, _ in pending if len(n) == 13]
        if full:
            edges = [statistics.median(n[i]["x1"] for n in full) for i in range(13)]
            last_edges = edges
        elif last_edges:
            edges = last_edges   # same report template as the previous table page
        else:
            problems.append(f"{year} p{pno}: no full row to calibrate columns"); continue
        half = min(b - a for a, b in zip(edges, edges[1:])) / 2
        for site, road, direction, units, nums, locs in pending:
            seen = {}
            for w in nums:
                i = min(range(13), key=lambda i: abs(edges[i] - w["x1"]))
                if abs(edges[i] - w["x1"]) > half:
                    problems.append(f"{year} p{pno} {site} {direction}: {w['text']} off-grid"); continue
                if i in seen:
                    problems.append(f"{year} p{pno} {site} {direction}: two values in {MONTHS[i]}"); continue
                seen[i] = w
            for i, mo in enumerate(MONTHS):
                w = seen.get(i)
                shade = ""
                if w is not None:
                    hit = next((r for r in cells if inside(w, r)), None)
                    if hit is not None:
                        shade = key.get(colour(hit), f"unkeyed{colour(hit)}")
                rows.append({
                    "report_year": year, "printed_year": printed_year.group(1) if printed_year else "",
                    "table": table, "region": region, "page": pno, "site": site, "road": road,
                    "location": " | ".join(locs), "direction": direction, "units": units,
                    "month": i + 1, "value": int(w["text"].replace(",", "")) if w is not None else "",
                    "shade": shade,
                })
    print(f"{year}: {sum(r['report_year']==year for r in rows)} cells", file=sys.stderr)

# Location lines arrive after the Inbound row, so fill each (year, site) with the
# longest location seen for it.
best = {}
for r in rows:
    k = (r["report_year"], r["site"])
    if len(r["location"]) > len(best.get(k, "")):
        best[k] = r["location"]
for r in rows:
    r["location"] = best.get((r["report_year"], r["site"]), r["location"])

with OUT.open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} cells")
for p in problems[:40]:
    print("problem:", p)
print(f"{len(problems)} problems")
