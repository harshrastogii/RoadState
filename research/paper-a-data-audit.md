# Paper A: data audit (report years 2014–25)

Run 4 December 2026. Paper A asks whether pre-trained time-series models (TimesFM, Chronos-Bolt, Moirai, MOMENT, TTM) forecast monthly NT counter traffic better than simple baselines, and whether unusual months line up with recorded road restrictions. This audit checks whether the monthly data can support that.

Part 1 covered 2019–23 from the open data portal. Part 2 adds the 2014–18 and 2024–25 report PDFs, giving twelve years.

## Short answer

- **Forecasting benchmark: go, and stronger than in part 1.** 90 of 103 primary vehicle counters have all 144 months from January 2014 to December 2025 (42 urban, 48 rural). 72 of those 90 never have a month the NT shaded as adjusted. 72 of the dashboard's 73 panel counters are complete.
- **Detecting closures from monthly counts: still weak, but the tail is real.** Registered restriction months have the same median as other months. "Road closed" months fall below 80% of normal more often (13% against 4.6%). Cells the 2014 report itself shades as a closure fall below 80% in 26% of cases. The 60-day hint from part 1 (ratio 0.875, n = 10) disappears with more data (0.995, n = 288).
- **Shaded cells must be handled explicitly.** Months the NT shaded as adjusted or unexplained are where the anomalies are: 35% fall below 80% of normal and 19% below 50%. They cannot be used as forecast targets without a flag.

## Sources

| Years | Source | Files |
|---|---|---|
| 2019–23 | NT open data portal, Tables 1.2 (Urban Primary MADT) and 2.2 (Rural Primary MADT) | 10 `.xls` files, 0.83 MB, in `research/sources/portal/` |
| 2014–18, 2024–25 | Annual Traffic Report PDFs from dli.nt.gov.au, same two tables | 7 PDFs, 65 MB, in `research/sources/pdf/` |

Neither folder is tracked in git. The PDFs were saved from the user's own Chrome and renamed to `annual-traffic-report-<year>.pdf`. In each report, Tables 1.2 and 2.2 cover that report's own year, and every page's printed "Year:" matched the report year.

## Reproduce

```bash
python -I research/audit/extract_madt.py              # portal xls, needs xlrd 2.x
python3 -I research/audit/extract_madt_pdf.py         # report PDFs, needs pdfplumber
python3 research/audit/combine_madt.py                # writes madt_long_2014_2025.csv
python3 research/audit/audit_2014_2025.py             # coverage and quality; writes station_coverage_2014_2025.csv
python3 research/audit/closure_signal_2014_2025.py    # restriction-month comparison
```

`audit_madt.py` and `closure_signal.py` reproduce part 1 (2019–23 only).

### How the PDFs were read

The PDF tables are text with shaded rectangles behind some cells. Five details needed handling:

- Values are right-aligned, so columns are matched by each value's right edge. Each page is calibrated from its rows that fill all 13 columns; a page with no such row reuses the previous page's grid.
- The 2024 and 2025 reports draw the tables as rotated text on portrait pages, so their coordinates are turned back first.
- Some 2014 cells draw each digit twice, so duplicate characters are removed.
- Some 2015 pages misprint "Mar" as "May" in the header, so headings are read by position.
- Each page's colour key (for example "Road Closure", "Adjusted Data") is matched to the cell shading. Shading with no matching key is kept as "unkeyed".

## Validation of the PDF extraction

| Check | Result |
|---|---|
| Mean of 12 months vs the AADT printed on the same row | 1,989 rows, median gap 0.15%; 110 rows over 2% (station damage, partial years) |
| Inbound + outbound = both | 8,588 of 8,637 cells agree within 2 vehicles |
| 2025 PDF AADT vs `data/primary_stations_2025.csv` (from the report's AADT tables) | 76 of 77 identical. RDVDP015 (Batchelor Road) is 706 in the monthly table and 723 in the AADT table of the same report |
| 2024 PDF AADT vs dashboard panel | 73 of 73 identical |
| 2018 / 2017 / 2014 PDF AADT vs panel | 72 / 70 / 69 of 73 identical |
| 2016 / 2015 PDF AADT vs panel | 56 of 72 / 30 of 73 identical (see below) |

The 2015 and 2016 gaps are expected. The panel takes 2014–15 from the 2023 report's ten-year workbook and 2016 onward from the 2025 report, so these differences are revisions made after the original report. They should go into the revision ledger in the same way as the five 2023-to-2025 revisions.

## Findings

### Coverage, 2014–25

- 42,084 monthly cells from 12 report years, 3,348 to 3,612 per year.
- 103 counters have a both-direction vehicle series. 92 appear in all 12 years, and 90 have all 144 months.
- Of the dashboard's 73 panel counters, 72 are complete. The exception is UDVDP024, missing 15 months.
- 71 counters change their location text between years. Most changes are spelling ("Rd" vs "Road", "Hwy" vs "Highway"); the rest need checking for relocated counters before modelling.

### What the shading means

| Years | Shaded cells | What the key says |
|---|---|---|
| 2014 | 150 | Labelled "Road Closure" (13), "Road Restriction" (100), "Road Closure & Restriction" (14), "Adjusted Data" (23) |
| 2015–18 | 172 | "Adjusted Data" (77); the other 95 unkeyed, mostly on counters annotated "DUPLICATION" or "ROADWORKS" |
| 2019–23 | 161 | Workbook fill, keyed in some files only (see part 1) |
| 2024 | 131 | Unkeyed, in the colour the 2025 key calls "Adjusted Data"; on counters annotated "Station Damage" |
| 2025 | 101 | Unkeyed grey, on counters annotated "Station Damage" or "ROADWORKS" |

Only the 2014 report labels closures and restrictions on monthly cells. From 2015 on, shading marks counters with data problems. Each counter row also carries a free-text note under its location (for example "Station Damage", "ROADWORKS", "DUPLICATION", "OUTBOUND ONLY - INSTALLED"). That note is a second quality flag the paper should use.

### Monthly mean vs annual AADT

Over 874 station-years, the mean of the 12 months matches the dashboard panel's AADT with a median gap of 0.16%. 35 station-years differ by more than 5% and 6 by more than 20%. New in part 2:
- RAVDP002 (Larapinta Drive), 2025: 40%
- RTVDP007, 2016: 33%
- RKVDP010, 2016: 19%

### Do restricted months show lower traffic?

Ratio = the month's value divided by the median of the same calendar month in the other years. 2020 (COVID) is left out both as a target and as a reference. The register has counter site codes for 2014–21 only.

| Months | n | Median ratio | Below 0.8 | Below 0.5 |
|---|---|---|---|---|
| No registered restriction (2014–21) | 7,148 | 1.006 | 4.6% | 0.6% |
| Any registered restriction | 788 | 1.000 | 7.9% | 0.4% |
| Restriction ≥ 30 days | 448 | 0.996 | 8.7% | 0.4% |
| Restriction ≥ 60 days | 288 | 0.995 | 8.0% | 0.7% |
| "Road closed" | 123 | 0.983 | 13.0% | 0.8% |
| "Road closed" ≥ 14 days | 63 | 0.967 | 15.9% | 1.6% |
| 2014 report shades the cell as a closure | 27 | 0.923 | 25.9% | 0.0% |
| 2014 report shades the cell as a restriction | 114 | 0.995 | 11.4% | 0.9% |
| Cell shaded as adjusted or unkeyed (all years) | 100 | 0.870 | 35.0% | 19.0% |

A typical restricted month looks like any other month. The difference is in the tail: closures make a low month about three to six times more likely than baseline. The likely reasons the signal is weak are unchanged from part 1: a register row names the nearest counter, a monthly average dilutes a short closure, and most restrictions do not stop traffic.

## What this changes for paper A

1. **The benchmark has 90 complete 12-year series.** That is enough for rolling-origin evaluation with several test years, including the 2020 shock as a separate test window. Split results by urban (42) vs rural (48) counters (lessons 9–12 and 16).
2. **Use the NT's own flags.** Leave shaded months and rows annotated "Station Damage", "ROADWORKS" or "DUPLICATION" out of forecast targets in the main results, then report results with them included (lessons 17 and 20).
3. **Treat restrictions as a stress test of the forecast errors.** Ask whether errors grow in "road closed" months. The comparison is about how often months fall below normal (13–26% against 4.6%), not about the median, and the sample sizes should be stated plainly (lesson 10).
4. **Daily data is still the biggest improvement.** Ask DLI for daily counts at the 90 complete counters.
5. **Extend the revision ledger.** 2014–16 values differ between the original reports and later ones (43 counters in 2015 alone). That is useful ground truth for paper B.

## Found along the way

- The live dashboard's 2025 road ranking lists Berrimah Road under the site code "ROADWORKS". The row in `data/primary_stations_2025.csv` took the report's annotation instead of the code; the real code is UDVDP028.
- The 2023 report's ten-year AADT table swapped UDVDP017 and UDVDP020, while its monthly table had them right (part 1).

## Next steps

- [x] Save the seven PDFs and extract Tables 1.2 and 2.2.
- [x] Validate against the portal years, the 2025 AADT tables and the dashboard panel.
- [x] Rerun the audit across 2014–25.
- [ ] Fix the "ROADWORKS" site code in `data/primary_stations_2025.csv`.
- [ ] Check the 71 counters whose location text changes, for relocations.
- [ ] Draft the data request to DLI for daily counts at the 90 complete counters.
- [ ] Choose the target journal before writing (lessons 1–4).
