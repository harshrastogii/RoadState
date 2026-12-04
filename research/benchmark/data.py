"""Load the monthly counter series used by the paper A benchmark.

Source: research/audit/madt_long_2014_2025.csv (built by the audit scripts).
Keeps two-way vehicle counts ("Both", "Veh") for counters with all 144 months
from January 2014 to December 2025.

Months the NT shaded as adjusted or unexplained ("Adjusted Data", "unkeyed",
"shaded") stay in the history the methods see, because that is what was
published, but they are not used to score forecasts.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "research" / "audit" / "madt_long_2014_2025.csv"
NOT_SCORED = {"Adjusted Data", "unkeyed", "shaded"}
FIRST, LAST = 2014, 2025


def load():
    """Return (values, scored, info).

    values: DataFrame, rows = counters, columns = monthly PeriodIndex, vehicles/day
    scored: same shape, True where the month can be used to score a forecast
    info:   DataFrame indexed by counter with road, region and area (urban/rural)
    """
    df = pd.read_csv(SRC, dtype={"value": "float64", "shade": "string"})
    df = df[(df.direction == "Both") & (df.units == "Veh")].copy()
    df["shade"] = df["shade"].fillna("")
    df["period"] = pd.PeriodIndex.from_fields(year=df.report_year, month=df.month, freq="M")

    values = df.pivot_table(index="site", columns="period", values="value", aggfunc="first")
    values = values.dropna()                                  # complete counters only
    n_months = (LAST - FIRST + 1) * 12
    values = values.loc[:, values.columns.notna()]
    assert values.shape[1] == n_months, values.shape

    flag = df.assign(ok=~df.shade.isin(NOT_SCORED)).pivot_table(
        index="site", columns="period", values="ok", aggfunc="all")
    flag = flag.reindex(index=values.index, columns=values.columns)
    scored = flag.isna() | (flag == True)  # noqa: E712  (missing flag = not shaded)

    last = df.sort_values("report_year").groupby("site").last()
    info = pd.DataFrame({
        "road": last.road, "region": last.region,
        "area": last.table.map({1.2: "urban", 2.2: "rural", "1.2": "urban", "2.2": "rural"}),
    }).reindex(values.index)
    return values, scored, info


def suspect_months(values):
    """Months whose published value is probably a recording or publishing error.

    Two rules, fixed before looking at any forecast:
      year rule:  the counter-year's monthly average differs by more than 5% from the
                  yearly figure the 2025 report gives for that counter and year
                  (only counters in the dashboard's 73-counter panel can be checked)
      month rule: the value is under 1/5 or over 3 times the median of the same
                  calendar month in the counter's other years (2020 is neither checked
                  nor used as a reference, because its COVID drops were real)
    Returns (mask, reasons): mask is True where suspect; reasons lists each finding.
    """
    panel = pd.read_csv(ROOT / "data" / "traffic_panel_2014_2025.csv")
    aadt = {(r.site, int(r.year)): r.aadt for r in panel.itertuples()}
    mask = pd.DataFrame(False, index=values.index, columns=values.columns)
    reasons = []
    years = sorted({p.year for p in values.columns})
    for site, row in values.iterrows():
        for y in years:
            cols = [p for p in values.columns if p.year == y]
            ref = aadt.get((site, y))
            if ref and abs(row[cols].mean() / ref - 1) > 0.05:
                mask.loc[site, cols] = True
                reasons.append((site, y, None, f"year mean {row[cols].mean():.0f} vs 2025-report AADT {ref}"))
        for p in values.columns:
            if p.year == 2020:      # real COVID drops; 2020 is scored separately as the shock year
                continue
            others = [row[q] for q in values.columns
                      if q.month == p.month and q.year not in (p.year, 2020)]
            med = pd.Series(others).median()
            if med > 0 and not (0.2 <= row[p] / med <= 3):
                mask.loc[site, p] = True
                reasons.append((site, p.year, p.month, f"value {row[p]:.0f} vs usual {med:.0f}"))
    return mask, reasons


def clean_history(values, reasons, before_year):
    """A copy of the series with suspect months repaired, for forecasting `before_year`.

    Only information from years before `before_year` is used, so nothing from the test
    year or later leaks into the history.
    1. Each month flagged by the month rule becomes the median of the same calendar
       month in the counter's other earlier years (2020 and other flagged months left
       out); if there is no such year, the month is left as published.
    2. Each earlier counter-year flagged by the year rule is rescaled so its monthly
       average equals the 2025 report's yearly figure for that year, keeping its monthly
       shape. (That figure was published later, but it describes the past year itself.)
    """
    clean = values.copy()
    bad_months = {(s, y, int(m)) for s, y, m, _ in reasons if m is not None}
    for site, y, m in bad_months:
        if y >= before_year:
            continue
        others = [values.loc[site, q] for q in values.columns
                  if q.month == m and q.year < before_year and q.year not in (y, 2020)
                  and (site, q.year, m) not in bad_months]
        if others:
            clean.loc[site, pd.Period(year=y, month=m, freq="M")] = float(pd.Series(others).median())
    panel = pd.read_csv(ROOT / "data" / "traffic_panel_2014_2025.csv")
    aadt = {(r.site, int(r.year)): r.aadt for r in panel.itertuples()}
    for site, y, m, _ in reasons:
        if m is None and y < before_year:
            cols = [p for p in values.columns if p.year == y]
            mean = clean.loc[site, cols].mean()
            if mean > 0:
                clean.loc[site, cols] = clean.loc[site, cols] * aadt[(site, y)] / mean
    return clean


if __name__ == "__main__":
    v, s, i = load()
    print(f"{len(v)} counters x {v.shape[1]} months; urban {sum(i.area=='urban')}, rural {sum(i.area=='rural')}; "
          f"months not scored: {(~s).values.sum()}")
