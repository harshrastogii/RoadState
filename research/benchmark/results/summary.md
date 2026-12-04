# Paper A benchmark: results

Each model forecasts a whole year (12 months) from the years before it, for 90 counters. Scores are per counter, summarised across counters with a 95% range (resampling counters). Lower is better.

- **Typical % miss:** the median counter's average monthly miss, as a share of real traffic.
- **Miss vs normal yearly change:** average miss divided by how much that counter's traffic normally changes from one year to the next (1.00 = off by about one normal year's change).

**Two versions.** *Checked*: 433 counter-months that look like recording errors are repaired in the history (earlier years only) and left out of scoring. *Published*: the data exactly as published, scored on every month the NT did not shade.

## Checked data, test years 2018, 2019, 2021-25

| Model | All 90: typical % miss | Urban 42 | Rural 48 | All 90: miss vs normal yearly change |
|---|---|---|---|---|
| copy_last_year | 11.7% (9.0–13.1) | 6.8% (5.6–8.5) | 13.8% (12.8–16.0) | 1.24 (1.13–1.39) |
| avg_last_3_years | 9.4% (8.2–11.2) | 6.4% (5.7–8.0) | 12.3% (10.5–14.5) | 1.13 (1.02–1.28) |
| ets | 10.3% (8.2–12.1) | 6.0% (5.0–8.1) | 13.1% (11.6–15.7) | 1.17 (1.03–1.33) |
| boosted_trees | 11.5% (8.8–12.9) | 6.9% (5.1–7.6) | 14.3% (12.4–17.7) | 1.25 (1.13–1.42) |
| chronos_2 | 10.0% (7.4–11.2) | 5.5% (4.6–6.7) | 12.4% (10.2–14.5) | 1.05 (0.94–1.20) |
| chronos_bolt_base | 10.1% (7.4–12.0) | 5.7% (4.6–7.1) | 12.7% (11.4–14.2) | 1.09 (0.98–1.24) |
| moirai_2_small | 10.5% (7.5–11.8) | 6.0% (4.9–7.5) | 12.5% (11.4–14.6) | 1.10 (1.00–1.24) |
| moment_large_probe | 12.8% (10.5–14.5) | 7.4% (6.4–8.6) | 17.6% (15.1–20.3) | 1.43 (1.30–1.59) |
| timesfm_2_5 | 8.7% (6.9–10.5) | 4.9% (4.5–6.4) | 11.1% (9.6–14.0) | 1.00 (0.90–1.15) |
| timesfm_3 | 8.7% (6.9–10.6) | 5.1% (4.2–6.4) | 11.7% (9.8–13.2) | 0.97 (0.87–1.12) |
| ttm_r2 | 17.9% (15.1–21.0) | 9.5% (8.3–11.3) | 28.3% (22.5–32.6) | 2.22 (2.01–2.44) |
| ttm_r2_hourly_token | 11.7% (8.9–13.9) | 6.6% (5.9–8.4) | 15.3% (14.2–18.1) | 1.28 (1.17–1.43) |

**Each AI model against avg_last_3_years** (same counters, typical % miss):

| Model | Counters where it wins | Median difference (points) |
|---|---|---|
| chronos_2 | 72% | -0.8 (-1.1 to -0.5) |
| chronos_bolt_base | 59% | -0.4 (-0.8 to +0.3) |
| moirai_2_small | 61% | -0.3 (-0.6 to -0.1) |
| moment_large_probe | 23% | +2.3 (+1.5 to +3.9) |
| timesfm_2_5 | 78% | -1.0 (-1.2 to -0.7) |
| timesfm_3 | 80% | -1.1 (-1.4 to -0.9) |
| ttm_r2 | 9% | +6.7 (+4.2 to +11.4) |
| ttm_r2_hourly_token | 27% | +1.2 (+0.5 to +2.0) |

## Checked data, 2020, the COVID year

| Model | All 90: typical % miss | Urban 42 | Rural 48 | All 90: miss vs normal yearly change |
|---|---|---|---|---|
| copy_last_year | 18.9% (14.9–28.2) | 10.3% (9.0–12.6) | 48.0% (38.2–79.3) | 3.34 (2.92–3.81) |
| avg_last_3_years | 20.4% (14.7–28.6) | 11.3% (9.7–12.7) | 47.0% (39.1–68.1) | 3.29 (2.88–3.73) |
| ets | 22.2% (14.9–28.6) | 9.7% (8.4–10.9) | 46.5% (38.9–70.0) | 3.25 (2.81–3.72) |
| boosted_trees | 19.5% (14.1–27.9) | 9.6% (8.7–11.9) | 51.1% (38.6–74.2) | 3.40 (2.91–3.87) |
| chronos_2 | 20.1% (14.1–26.2) | 9.3% (8.0–11.1) | 48.6% (30.7–76.6) | 3.27 (2.80–3.75) |
| chronos_bolt_base | 19.6% (14.1–26.9) | 9.2% (8.3–12.0) | 47.5% (37.1–72.4) | 3.18 (2.75–3.62) |
| moirai_2_small | 17.5% (13.7–26.8) | 8.8% (7.6–10.6) | 50.7% (36.8–72.3) | 3.13 (2.70–3.60) |
| moment_large_probe | 17.2% (13.1–28.0) | 9.8% (8.3–11.8) | 47.7% (34.5–80.7) | 3.28 (2.82–3.74) |
| timesfm_2_5 | 20.2% (13.5–24.0) | 9.4% (8.3–11.4) | 47.3% (34.0–68.5) | 3.26 (2.81–3.77) |
| timesfm_3 | 19.6% (14.1–25.7) | 9.4% (8.3–11.4) | 50.5% (37.3–67.9) | 3.29 (2.83–3.80) |
| ttm_r2 | 18.2% (14.4–28.0) | 9.8% (9.2–10.9) | 46.8% (37.1–61.6) | 2.98 (2.66–3.32) |
| ttm_r2_hourly_token | 17.4% (13.5–25.3) | 10.6% (9.0–12.1) | 51.3% (39.9–70.3) | 3.17 (2.75–3.60) |

**Each AI model against avg_last_3_years** (same counters, typical % miss):

| Model | Counters where it wins | Median difference (points) |
|---|---|---|
| chronos_2 | 64% | -0.7 (-1.0 to -0.2) |
| chronos_bolt_base | 63% | -0.6 (-1.2 to -0.2) |
| moirai_2_small | 58% | -0.8 (-1.8 to +0.3) |
| moment_large_probe | 58% | -0.5 (-0.9 to +0.2) |
| timesfm_2_5 | 56% | -0.5 (-0.8 to +0.2) |
| timesfm_3 | 62% | -0.5 (-0.9 to -0.1) |
| ttm_r2 | 67% | -2.3 (-3.4 to -0.9) |
| ttm_r2_hourly_token | 57% | -0.5 (-1.3 to +0.1) |

## Published data, test years 2018, 2019, 2021-25

| Model | All 90: typical % miss | Urban 42 | Rural 48 | All 90: miss vs normal yearly change |
|---|---|---|---|---|
| copy_last_year | 12.9% (11.6–13.8) | 7.9% (6.2–10.4) | 14.0% (13.2–17.4) | 1.33 (1.20–1.50) |
| avg_last_3_years | 10.8% (9.2–13.5) | 7.3% (5.8–10.1) | 13.5% (10.7–14.7) | 1.21 (1.08–1.38) |
| ets | 12.0% (10.0–13.8) | 7.7% (5.6–11.1) | 14.1% (12.1–17.1) | 1.27 (1.14–1.47) |
| boosted_trees | 12.4% (10.3–13.9) | 7.8% (5.7–10.4) | 14.3% (12.4–18.5) | 1.32 (1.18–1.52) |
| chronos_2 | 10.4% (8.3–12.3) | 6.0% (4.8–9.0) | 12.8% (11.1–15.7) | 1.11 (1.00–1.28) |
| chronos_bolt_base | 11.4% (9.6–12.7) | 6.2% (4.9–8.9) | 13.9% (12.2–16.6) | 1.27 (1.05–1.59) |
| moirai_2_small | 11.6% (9.6–12.7) | 7.4% (5.3–9.6) | 13.8% (11.6–15.9) | 1.17 (1.05–1.34) |
| moment_large_probe | 14.4% (12.3–17.1) | 8.4% (7.1–10.9) | 19.3% (17.3–21.4) | 1.54 (1.40–1.70) |
| timesfm_2_5 | 9.6% (7.7–11.7) | 5.9% (4.7–7.4) | 12.2% (10.1–14.1) | 1.07 (0.95–1.24) |
| timesfm_3 | 9.6% (8.3–11.6) | 5.9% (4.5–7.2) | 12.0% (10.1–13.9) | 1.12 (0.93–1.39) |
| ttm_r2 | 19.9% (16.5–26.0) | 10.6% (8.6–13.8) | 29.6% (26.2–33.6) | 2.35 (2.10–2.65) |
| ttm_r2_hourly_token | 13.1% (11.0–15.0) | 7.8% (6.2–9.7) | 16.4% (14.8–19.6) | 1.35 (1.23–1.51) |

**Each AI model against avg_last_3_years** (same counters, typical % miss):

| Model | Counters where it wins | Median difference (points) |
|---|---|---|
| chronos_2 | 71% | -0.8 (-1.1 to -0.6) |
| chronos_bolt_base | 57% | -0.3 (-0.8 to +0.4) |
| moirai_2_small | 59% | -0.3 (-0.6 to +0.2) |
| moment_large_probe | 24% | +2.7 (+1.8 to +4.2) |
| timesfm_2_5 | 77% | -1.1 (-1.3 to -0.7) |
| timesfm_3 | 81% | -1.2 (-1.5 to -0.9) |
| ttm_r2 | 10% | +7.9 (+4.1 to +11.7) |
| ttm_r2_hourly_token | 29% | +1.2 (+0.6 to +2.2) |

## Published data, 2020, the COVID year

| Model | All 90: typical % miss | Urban 42 | Rural 48 | All 90: miss vs normal yearly change |
|---|---|---|---|---|
| copy_last_year | 19.6% (14.9–28.4) | 10.3% (9.0–12.1) | 49.2% (36.6–81.7) | 3.39 (2.96–3.85) |
| avg_last_3_years | 20.7% (14.9–27.9) | 11.3% (9.7–12.7) | 47.4% (38.2–76.8) | 3.32 (2.91–3.75) |
| ets | 22.3% (14.6–29.6) | 9.7% (8.4–10.8) | 47.4% (38.9–70.9) | 3.24 (2.86–3.69) |
| boosted_trees | 19.5% (13.9–28.6) | 9.8% (8.4–11.9) | 52.2% (40.3–78.8) | 3.46 (3.00–3.96) |
| chronos_2 | 20.9% (14.6–26.5) | 9.0% (8.1–11.1) | 49.2% (34.4–70.1) | 3.30 (2.87–3.75) |
| chronos_bolt_base | 19.6% (14.8–27.2) | 9.2% (8.3–11.6) | 48.3% (38.4–72.4) | 3.20 (2.81–3.65) |
| moirai_2_small | 18.7% (14.5–27.4) | 8.8% (7.6–10.6) | 50.8% (36.4–73.8) | 3.16 (2.71–3.61) |
| moment_large_probe | 17.6% (14.1–26.8) | 9.8% (8.3–11.7) | 47.9% (34.7–80.9) | 3.34 (2.89–3.80) |
| timesfm_2_5 | 20.3% (14.1–25.8) | 9.3% (8.3–11.4) | 49.0% (34.0–78.0) | 3.29 (2.84–3.77) |
| timesfm_3 | 20.1% (14.1–26.8) | 9.6% (8.4–11.4) | 50.6% (35.4–73.2) | 3.31 (2.87–3.76) |
| ttm_r2 | 19.3% (14.5–29.4) | 9.8% (9.2–11.1) | 47.1% (38.2–62.1) | 3.00 (2.68–3.33) |
| ttm_r2_hourly_token | 19.2% (14.5–25.5) | 10.6% (9.0–12.1) | 52.2% (36.2–70.3) | 3.20 (2.80–3.62) |

**Each AI model against avg_last_3_years** (same counters, typical % miss):

| Model | Counters where it wins | Median difference (points) |
|---|---|---|
| chronos_2 | 64% | -0.7 (-1.0 to -0.2) |
| chronos_bolt_base | 63% | -0.5 (-1.2 to -0.1) |
| moirai_2_small | 58% | -0.8 (-2.0 to +0.4) |
| moment_large_probe | 57% | -0.6 (-1.0 to +0.2) |
| timesfm_2_5 | 58% | -0.6 (-0.9 to +0.2) |
| timesfm_3 | 61% | -0.5 (-1.0 to -0.1) |
| ttm_r2 | 67% | -2.5 (-3.4 to -0.9) |
| ttm_r2_hourly_token | 56% | -0.5 (-1.1 to +0.3) |

## Typical % miss by test year (checked data)

|   test_year |   copy_last_year |   avg_last_3_years |   ets |   boosted_trees |   chronos_2 |   chronos_bolt_base |   moirai_2_small |   moment_large_probe |   timesfm_2_5 |   timesfm_3 |   ttm_r2 |   ttm_r2_hourly_token |
|------------:|-----------------:|-------------------:|------:|----------------:|------------:|--------------------:|-----------------:|---------------------:|--------------:|------------:|---------:|----------------------:|
|        2018 |              5.2 |                6.5 |   5.5 |             6.2 |         5.3 |                 5.5 |              5.8 |                  8.2 |           5.1 |         5   |     15   |                   7.8 |
|        2019 |              6   |                6.2 |   5.4 |             7.3 |         5.2 |                 6.4 |              6.7 |                  6.6 |           5.7 |         5.2 |     14.7 |                   7.8 |
|        2021 |             18.2 |               13.3 |  11.7 |            15.4 |        10.8 |                10.4 |             11.8 |                 22.2 |          11.3 |        10.2 |     19.3 |                  10.7 |
|        2022 |             11.2 |               10.7 |  11.6 |            13.1 |        11.2 |                13.4 |             11.8 |                 12.1 |           9.5 |         9.1 |     19.9 |                  13.7 |
|        2023 |             10.3 |                8.9 |   7.6 |             7.6 |         8   |                 8.1 |              7.7 |                 11.3 |           7.4 |         8.1 |     17.4 |                  10.2 |
|        2024 |              6.8 |                8.6 |   7.7 |             8.3 |         6.2 |                 7.2 |              8.1 |                  9.1 |           6.9 |         6.9 |     17.4 |                  11.7 |
|        2025 |              7.2 |                6.1 |   6.6 |             7.7 |         5.5 |                 5.7 |              6   |                  6.8 |           5.2 |         4.9 |     16.7 |                   8.9 |

## Compute time (both versions, 8 test years each, 90 counters, Apple M2 laptop)

| Model | Seconds | Device | Note |
|---|---|---|---|
| copy_last_year | 0.0 | cpu | simple method |
| avg_last_3_years | 0.0 | cpu | simple method |
| ets | 38.8 | cpu | simple method |
| boosted_trees | 9.5 | cpu | simple method |
| chronos_2 | 3.8 | mps | zero-shot, amazon/chronos-2 |
| chronos_bolt_base | 2.4 | mps | zero-shot, amazon/chronos-bolt-base |
| moirai_2_small | 0.6 | cpu | zero-shot, Salesforce/moirai-2.0-R-small |
| moment_large_probe | 1718.6 | mps | AutonLab/MOMENT-1-large, frozen encoder + fitted linear output layer (not zero-shot) |
| timesfm_2_5 | 163.8 | cpu | zero-shot, google/timesfm-2.5-200m-pytorch |
| timesfm_3 | 32.0 | cpu | zero-shot, google/timesfm-3.0-pytorch |
| ttm_r2 | 4.3 | cpu | zero-shot, ibm-granite/granite-timeseries-ttm-r2, frequency token 0 (unknown) |
| ttm_r2_hourly_token | 0.3 | cpu | zero-shot, ibm-granite/granite-timeseries-ttm-r2, frequency token 7 (hourly) |
