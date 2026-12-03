# RoadState paper: access analysis feasibility

Checked 28 November 2026. This is an early source and method review, not a paper result.

## Draft research question

Which remote communities rely on roads with few alternatives to reach health services, and how often do reported seasonal hazards affect those routes?

Keep the 2014–25 traffic panel as context. Use 2020–25 as a recent comparison. The main paper contribution should be about where access may be vulnerable, not another traffic dashboard.

## Data we can use

- **Traffic:** 73 counters have a complete annual AADT series for 2014–25. The dashboard already reports the fixed-site averages and source revisions.
- **Annual restrictions:** NT traffic reports provide restrictions for 2014–23 and 2025. The 2024 report labels its restriction table as 2023, so 2024 remains unavailable. The annual tables give affected days and months, not exact start and end dates.
- **Road events:** the federal [Harmonised National Roadworks and Road Closures dataset](https://catalogue.data.infrastructure.gov.au/dataset/harmonised-national-roadworks-and-road-closures) includes NT point locations, event descriptions, and dates. Its notes say event types and detail vary by jurisdiction, and some older dates are inaccurate. In the NT records checked, 4,080 event rows had start years from 2017–25; only 67 had an end date. The heavy- and light-vehicle access fields were `1` for all 4,080 rows, so they cannot identify closed roads.
- **Health locations:** the [Geoscience Australia gazetteer](https://services.ga.gov.au/gis/rest/services/Composite_Gazetteer_of_Australia/MapServer/0) lists 88 NT community health-centre points and 6 hospital points, supplied in March 2024. The [NT Health 2023–24 report](https://health.nt.gov.au/media/pdf/annual-report/nt-health-annual-report-2023-24.pdf) describes 72 clinics and 6 hospitals. The clinic count difference needs to be reconciled before analysis.
- **Population:** [ABS 2021 Mesh Block counts and boundaries](https://www.abs.gov.au/census/guide-census-data/mesh-block-counts/2021) provide small-area population counts and mapped boundaries.

## First location check

The national event data contains 1,406 flood or water-over-road records dated 2020–25. Of these, 307 are within 10 km in a straight line of a listed health centre, and 523 are within 25 km. This is only a proximity screen. It does not show that a road was closed, that a clinic became unreachable, or how long a disruption lasted. Some records are located very close to a clinic, which may reflect a hazard point in the community rather than a blocked route to it.

## What must be resolved before estimating access

1. Get and document a suitable, reusable road-line network. NT road-centreline metadata describes connected road segments, but positional accuracy varies and some remote features may be imprecise.
2. Reconcile the health-centre list against NT Health’s active service list.
3. Match report locations and event points to specific road segments, recording match confidence.
4. Find reliable closure end dates, or frame the result as **possible access exposure** under a simulated road disruption. Do not present it as observed isolation or actual travel-time loss without better event timing.

## Sources

- [NT Transport and traffic report archive](https://dli.nt.gov.au/industry/technical-standards-guidelines-and-specifications/traffic-data)
- [National roadworks and closures dataset notes](https://spatial.infrastructure.gov.au/server/rest/services/Hosted/RADAR_Curated_Prod_roadworks/FeatureServer/info/iteminfo)
- [NT road-centreline metadata](https://www.ntlis.nt.gov.au/metadata/export_data?metadata_id=3866C09A840CE266E040CD9B21445F61&type=html)
- [NT geospatial data access and licence information](https://environment.nt.gov.au/natural-resource-management/info-systems/natural-resource-maps/spatial-data-requests)
