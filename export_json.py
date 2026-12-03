"""Build the static site payload from reviewed, normalized source tables.

Run from the repository root with ``python3 export_json.py``. The inputs in
``data/`` are source extracts documented in README.md; no pandas dependency is
needed to regenerate ``data/nt.json``.
"""

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = DATA / "nt.json"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTH_PATTERN = re.compile(
    r"Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|"
    r"Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?",
    re.I,
)
COORDS = {
    "Darwin": [-12.46, 130.84],
    "Katherine": [-14.46, 132.26],
    "Tennant Creek": [-19.65, 134.19],
    "Alice Springs": [-23.70, 133.88],
    "East Arnhem": [-12.20, 136.80],
    "Regional / Remote": [-18.50, 133.50],
}
WET_MONTHS = {11, 12, 1, 2, 3}


def read_csv(name):
    with (DATA / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def month_number(value):
    token = value[:3].lower()
    return next((i + 1 for i, month in enumerate(MONTHS) if month.lower() == token), None)


def affected_month_numbers(raw):
    """Expand month ranges in the report's Month(s) Affected field."""
    tokens = [month_number(token) for token in MONTH_PATTERN.findall(raw or "")]
    tokens = [number for number in tokens if number is not None]
    if not tokens:
        return []
    if len(tokens) >= 2 and re.search(r"[-–—]|\bto\b", raw or ""):
        start, end = tokens[0], tokens[-1]
        expanded = [start]
        current = start
        while current != end and len(expanded) < 12:
            current = current % 12 + 1
            expanded.append(current)
        return expanded
    return list(dict.fromkeys(tokens))


def category_for(row):
    text = " ".join(
        row.get(key, "") or ""
        for key in ("restriction", "description", "details")
    ).lower()
    if "closed" in text or "impassable" in text:
        return "Road Closed"
    if "lane closure" in text:
        return "Lane Closure"
    if any(term in text for term in ("weight", "vehicle type", "overmass", "over mass")):
        return "Vehicle/Weight Restriction"
    if "4wd" in text or "high clearance" in text:
        return "4WD / High Clearance"
    if "caution" in text:
        return "Drive With Caution"
    return "Other"


def int_or_none(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def point(row):
    return {"year": int(row["year"]), "aadt": int(row["aadt"])}


panel_rows = read_csv("traffic_panel_2014_2025.csv")
latest_stations = read_csv("primary_stations_2025.csv")
closure_rows = read_csv("closure_register_2014_2025.csv")
monthly_rows = read_csv("monthly_profile_2023.csv")
bike_rows = read_csv("bike_profile_2023.csv")

years = sorted({int(row["year"]) for row in panel_rows})
sites = sorted({row["site"] for row in panel_rows})
annual_values = defaultdict(list)
road_year_values = defaultdict(lambda: defaultdict(list))
for row in panel_rows:
    year = int(row["year"])
    value = int(row["aadt"])
    annual_values[year].append(value)
    road_year_values[row["road"]][year].append(value)

panel_name = f"NT fixed-site average ({len(sites)} stations)"
panel_trend = [
    {"year": year, "aadt": round(sum(annual_values[year]) / len(annual_values[year]))}
    for year in years
]
trends = {panel_name: panel_trend}
for road, by_year in sorted(road_year_values.items()):
    trends[road] = [
        {"year": year, "aadt": round(sum(values) / len(values))}
        for year, values in sorted(by_year.items())
    ]

latest_by_region = defaultdict(list)
for row in latest_stations:
    latest_by_region[row["region"]].append(int(row["aadt"]))
regions = []
for region, values in sorted(latest_by_region.items(), key=lambda item: -sum(item[1]) / len(item[1])):
    lat, lon = COORDS.get(region, [None, None])
    regions.append({
        "region": region,
        "aadt": round(sum(values) / len(values)),
        "stationCount": len(values),
        "lat": lat,
        "lon": lon,
    })

latest_by_road = {}
for row in latest_stations:
    entry = {
        "road": row["road"],
        "region": row["region"],
        "site": row["site"],
        "location": row["location"],
        "aadt": int(row["aadt"]),
    }
    if row["road"] not in latest_by_road or entry["aadt"] > latest_by_road[row["road"]]["aadt"]:
        latest_by_road[row["road"]] = entry
top_roads = sorted(latest_by_road.values(), key=lambda row: -row["aadt"])[:25]
busiest = top_roads[0]

register = []
for row in closure_rows:
    affected = affected_month_numbers(row.get("months", ""))
    register.append({
        "year": int(row["year"]),
        "road": row.get("road") or None,
        "location": row.get("location") or None,
        "site": row.get("site") or None,
        "days": int_or_none(row.get("days")),
        "months": row.get("months") or None,
        "affectedMonths": affected,
        "restriction": row.get("restriction") or None,
        "description": row.get("description") or None,
        "details": row.get("details") or None,
        "category": row.get("category") or category_for(row),
        "source": row.get("source") or f"Annual Traffic Report {row['year']}",
    })

current_register = [row for row in register if row["year"] == 2025]
wet_pct = round(
    100 * sum(bool(set(row["affectedMonths"]) & WET_MONTHS) for row in current_register)
    / len(current_register)
) if current_register else 0
category_counts = Counter(row["category"] for row in current_register)
categories = [
    {"category": category, "count": count}
    for category, count in category_counts.most_common()
]

# The grouped restriction field records days affected, not unique days that a
# road was impassable. Keep this field for reference but avoid summing it.
longest_by_road = {}
for row in current_register:
    if row["road"] and row["days"] is not None:
        old = longest_by_road.get(row["road"])
        if old is None or row["days"] > old["days"]:
            longest_by_road[row["road"]] = {
                "road": row["road"], "days": row["days"], "category": row["category"]
            }
longest_roads = sorted(longest_by_road.values(), key=lambda row: -row["days"])[:12]

# Monthly traffic and cycling tables remain separate 2023 observations until
# their 2025 station-level source tables are fully normalized.
monthly = [
    {"month": row["month"], "adt": int_or_none(row.get("adt"))}
    for row in monthly_rows
]
bike_by_road = defaultdict(list)
for row in bike_rows:
    bike_by_road[row["road"]].append({
        "month": row["month"], "riders": int_or_none(row.get("riders"))
    })
bike = [
    {"road": road, "values": sorted(values, key=lambda row: MONTHS.index(row["month"]))}
    for road, values in sorted(bike_by_road.items())
]
monthly_year = 2023 if monthly else None
bike_year = 2023 if bike else None

full_start = panel_trend[0]["aadt"]
full_end = panel_trend[-1]["aadt"]
recent_start = next(row["aadt"] for row in panel_trend if row["year"] == 2020)
change_full = round((full_end / full_start - 1) * 100, 1)
change_recent = round((full_end / recent_start - 1) * 100, 1)
closure_years = sorted({row["year"] for row in register})

# ---------------------------------------------------------------------------
# Data timeline: every RoadState edition is kept, never overwritten.
#
# ``data/editions/<report year>.json`` holds the payload exactly as an earlier
# edition published it. The current edition is this script's output. The
# timeline compares them: what each edition covered, how its headline figures
# moved, and which historical readings the NT revised between reports.
# ---------------------------------------------------------------------------
EDITIONS_DIR = DATA / "editions"
PUBLIC_EDITIONS = ROOT / "public" / "editions"
NT_ARCHIVE_YEARS = list(range(2003, 2026))  # reports listed on the DLI archive page
CURRENT_EDITION = {
    "id": "2025",
    "label": "Edition 2",
    "report": 2025,
    "published": "2026-12",
    "status": "current",
}
ARCHIVED_EDITIONS = {
    "2023": {
        "id": "2023",
        "label": "Edition 1",
        "report": 2023,
        "published": "2026-07",
        "status": "archived",
    },
}


def wet_share(rows):
    if not rows:
        return None
    return round(100 * sum(bool(set(r["affectedMonths"]) & WET_MONTHS) for r in rows) / len(rows))


revision_rows = read_csv("revisions_2023_to_2025.csv")
revisions = []
for row in revision_rows:
    old, new = int(row["value_2023_report"]), int(row["value_2025_report"])
    revisions.append({
        "site": row["site"],
        "road": row["road"],
        "location": row["location"] or None,
        "year": int(row["year"]),
        "before": old,
        "after": new,
        "change": new - old,
        "changePct": round((new / old - 1) * 100, 1) if old else None,
        "note": row.get("note") or None,
    })

# Rebuild the fixed-panel mean as the 2023 report printed it: same stations,
# 2014-23 only, with each revised station-year set back to its 2023 value.
revised_back = {(r["site"], r["year"]): r["before"] for r in revisions}
vintage_2023 = defaultdict(list)
for row in panel_rows:
    year = int(row["year"])
    if year <= 2023:
        vintage_2023[year].append(revised_back.get((row["site"], year), int(row["aadt"])))
vintages = {
    "2023": [{"year": y, "aadt": round(sum(v) / len(v))} for y, v in sorted(vintage_2023.items())],
    "2025": panel_trend,
}

editions = []
for edition_id, info in sorted(ARCHIVED_EDITIONS.items()):
    archived = json.loads((EDITIONS_DIR / f"{edition_id}.json").read_text(encoding="utf-8"))
    old_meta = archived["meta"]
    trend_years = sorted({p["year"] for series in archived["trends"].values() for p in series})
    editions.append({
        **info,
        "file": f"/editions/{edition_id}.json",
        "coverage": {
            "traffic": [trend_years[0], trend_years[-1]],
            "register": [old_meta["latest"]],
            "monthly": old_meta["latest"] if archived.get("monthly") else None,
            "bike": old_meta["latest"] if archived.get("bike") else None,
        },
        "headline": {
            "busiest": {"road": old_meta["busiest"]["road"], "aadt": old_meta["busiest"]["aadt"],
                        "year": old_meta["latest"]},
            "stations": old_meta["stations"],
            "registerRows": old_meta["closureCount"],
            "wetPct": old_meta["wetPct"],
            "darwinShare": old_meta.get("darwinShare"),
        },
        "method": [
            "Regional traffic added AADT across counters into regional totals.",
            "Wet-season share counted register rows that began in Nov–Mar.",
            "Road trends used the 2023 report's ten-year tables (2014–23).",
        ],
    })

editions.append({
    **CURRENT_EDITION,
    "file": f"/editions/{CURRENT_EDITION['id']}.json",
    "coverage": {
        "traffic": [years[0], years[-1]],
        "register": closure_years,
        "monthly": monthly_year,
        "bike": bike_year,
    },
    "headline": {
        "busiest": {"road": busiest["road"], "aadt": busiest["aadt"], "year": 2025},
        "stations": len(latest_stations),
        "registerRows": len(current_register),
        "wetPct": wet_pct,
        "darwinShare": None,
    },
    "method": [
        "Regional traffic is the mean AADT per primary counter; counters are not summed.",
        "Wet-season share counts rows naming any Nov–Mar affected month.",
        f"Trends use a fixed cohort of {len(sites)} counters complete for {years[0]}–{years[-1]}.",
    ],
})

# Like-for-like checks: re-measure the 2023 report year with today's method.
register_2023 = [row for row in register if row["year"] == 2023]
bagot_2023 = next((int(r["aadt"]) for r in panel_rows
                   if r["site"] == busiest["site"] and int(r["year"]) == 2023), None)
timeline = {
    "archiveYears": NT_ARCHIVE_YEARS,
    "registerGap": {2024: "The 2024 report labels its restriction table (Table 4D) as 2023, so no 2024 register is used."},
    "editions": editions,
    "vintages": vintages,
    "revisions": revisions,
    "likeForLike": {
        "wetPct2023NewMethod": wet_share(register_2023),
        "registerRows2023": len(register_2023),
        "busiestSite2023In2025Report": bagot_2023,
    },
}

PUBLIC_EDITIONS.mkdir(parents=True, exist_ok=True)
for edition_id in ARCHIVED_EDITIONS:
    (PUBLIC_EDITIONS / f"{edition_id}.json").write_bytes((EDITIONS_DIR / f"{edition_id}.json").read_bytes())

payload = {
    "meta": {
        "latest": 2025,
        "stations": len(latest_stations),
        "panelStations": len(sites),
        "regionCount": len(regions),
        "closureCount": len(current_register),
        "wetPct": wet_pct,
        "monthlyYear": monthly_year,
        "bikeYear": bike_year,
        "closureYears": closure_years,
        "change2014Pct": change_full,
        "change2020Pct": change_recent,
        "busiest": busiest,
    },
    "regions": regions,
    "topRoads": top_roads,
    "trends": trends,
    "monthly": monthly,
    "bike": bike,
    "closuresByMonth": [],
    "categories": categories,
    "longestRoads": longest_roads,
    "register": register,
    "timeline": timeline,
}

OUT.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
# Publish the current edition beside the archived ones, without its own timeline
# block, so each download is a plain snapshot of what that edition showed.
snapshot = {key: value for key, value in payload.items() if key != "timeline"}
(PUBLIC_EDITIONS / f"{CURRENT_EDITION['id']}.json").write_text(
    json.dumps(snapshot, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")
print(
    f"wrote {OUT.relative_to(ROOT)} | {len(sites)} fixed traffic sites | "
    f"{len(latest_stations)} 2025 stations | {len(register)} closure register rows | "
    f"2014–25 {change_full:+.1f}% | 2020–25 {change_recent:+.1f}%"
)
