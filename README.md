# RoadState

Interactive report on Northern Territory traffic counts and seasonal road access.
Built with Next.js and Visx; the site is static and has no backend.

**Live:** https://roadstate.harshrastogii.com

## Run locally

```bash
npm install
npm run dev
```

Open http://localhost:3000.

## Data and method

The dashboard uses the Northern Territory Government [Annual Traffic Report 2025](https://dli.nt.gov.au/__data/assets/pdf_file/0005/1629725/annual-traffic-report-2025.pdf) and the [traffic data report archive](https://dli.nt.gov.au/industry/technical-standards-guidelines-and-specifications/traffic-data). Normalized source extracts are stored in `data/`:

- `primary_stations_2025.csv`: 78 vehicle primary-count stations from the 2025 report.
- `traffic_panel_2014_2025.csv`: a fixed cohort of 73 stations with complete vehicle AADT values in every year from 2014 through 2025. The 2014–15 values come from the [2023 ten-year workbooks](https://data.nt.gov.au/dataset/3fba4ed5-f87c-4b39-b78e-b2a289b6aa34); 2016–25 values come from the 2025 report. For overlapping years, the 2025 report is used consistently. Five overlapping station-year readings differ from the earlier release: UDVDP005 (2021, 9,809 vs 11,809), RAVDP013 (2020, 20 vs 40), and UDVDP014, UDVDP017 and UDVDP020 (2023: 16,684 vs 17,990; 14,014 vs 27,571; 27,602 vs 12,626).
- `closure_register_2014_2025.csv`: transcribed annual road restriction rows for available report years 2014–23 and 2025. A 2024 register is excluded because the 2024 report labels Table 4D as `Year: 2023`.
- `monthly_profile_2023.csv` and `bike_profile_2023.csv`: separate monthly traffic and bike observations, both labelled 2023 in the dashboard.

Traffic trends show the mean two-way AADT per counter in the same 73-site cohort. This is not a sum of traffic across the NT network and does not measure congestion or travel time. The 2025 road ranking shows the highest-volume primary counter for each road.

The closure register records `Days Affected` and `Month(s) Affected`; month ranges are expanded so a row can contribute to multiple month bars. The charts therefore show rows naming a month as affected, not event start dates or counts of unique closure incidents. PDF-based rows from 2014–18 are retained, but the extracted row counts for 2014, 2016 and 2018 (342, 579 and 391) do not match those reports' printed “All Total” values (369, 614 and 448). Read pooled views involving those older years cautiously. The 2020–25 comparison uses observed report years 2020–23 and 2025; 2024 is absent.

Monthly traffic and bike-path charts are retained as separately labelled 2023 observations; they are not presented as 2025 data.

## Data timeline (editions)

RoadState keeps every edition instead of overwriting it. The **Data Timeline** tab compares them:

- `data/editions/2023.json`: Edition 1, the payload exactly as published from the 2023 report (July 2026). Archived files are never regenerated.
- Edition 2 (current, 2025 report) is `data/nt.json`. `export_json.py` also writes plain snapshots of every edition to `public/editions/` for download.
- `data/revisions_2023_to_2025.csv`: station-year readings that differ between the 2023 and 2025 reports. The timeline rebuilds the 2023 report's panel series by restoring these values, and adds a like-for-like check: under today's definition the 2023 wet-season share is 75%, not the 66% Edition 1 printed.

When the NT publishes a new report, copy the current `data/nt.json` to `data/editions/<its report year>.json`, add it to `ARCHIVED_EDITIONS` in `export_json.py`, update the CSVs, record any revised readings, and rerun the builder.

## Rebuild the site data payload

After updating the normalized CSVs, run:

```bash
python3 export_json.py
```

This writes `data/nt.json`, which the Next.js app imports at build time. The builder uses only the Python standard library.

## Deploy

Push to GitHub and import the repository in Vercel; the framework is detected as Next.js.

Independent civic-data project; not affiliated with or endorsed by the NT Government.
