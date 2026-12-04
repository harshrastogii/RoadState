"""Shared test setup: every model gets exactly the same inputs.

A model runner loops over tasks(), forecasts 12 months for every counter, and
saves the forecasts with save(). score.py then scores every model the same way.
Needs only numpy and pandas, so it works in each model's own environment.

Task = (run, test_year, history, sites)
  run       "published": the series as published
            "checked":   suspect months repaired using earlier years only
  history   numpy array, counters x months before the test year (Jan 2014 onwards)
"""
import json, time
from pathlib import Path
import numpy as np
import pandas as pd

from data import load, suspect_months, clean_history

HERE = Path(__file__).resolve().parent
FC_DIR = HERE / "results" / "forecasts"
TIMINGS = HERE / "results" / "timings.json"
MAIN_YEARS = [2018, 2019, 2021, 2022, 2023, 2024, 2025]
SHOCK_YEARS = [2020]
TEST_YEARS = MAIN_YEARS + SHOCK_YEARS
H = 12


def tasks():
    values, _, info = load()
    _, reasons = suspect_months(values)
    years = np.array([p.year for p in values.columns])
    sites = list(values.index)
    for run in ("published", "checked"):
        for year in TEST_YEARS:
            series = values if run == "published" else clean_history(values, reasons, year)
            o = int(np.argmax(years == year))
            yield run, year, series.to_numpy()[:, :o].astype(float), sites


def area_flags():
    _, _, info = load()
    return (info.area == "urban").to_numpy()


def save(model, rows, seconds, device="cpu", note=""):
    """rows: dicts with run, site, test_year, month (1-12), forecast."""
    FC_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df["forecast"] = df["forecast"].clip(lower=0).round(1)
    df.to_csv(FC_DIR / f"{model}.csv", index=False)
    t = json.loads(TIMINGS.read_text()) if TIMINGS.exists() else {}
    t[model] = {"seconds_all_runs": round(seconds, 1), "device": device, "note": note}
    TIMINGS.write_text(json.dumps(t, indent=1))
    print(f"saved {model}: {len(df)} forecasts in {seconds:.1f}s on {device}")


def run_model(model, forecast_fn, device="cpu", note=""):
    """forecast_fn(history: counters x months) -> counters x 12 array."""
    rows, secs = [], 0.0
    for run, year, hist, sites in tasks():
        t0 = time.perf_counter()
        pred = np.asarray(forecast_fn(hist), dtype=float)
        secs += time.perf_counter() - t0
        assert pred.shape == (len(sites), H), (model, pred.shape)
        for i, s in enumerate(sites):
            for h in range(H):
                rows.append({"run": run, "site": s, "test_year": year, "month": h + 1, "forecast": pred[i, h]})
        print(f"  {model} {run} {year}")
    save(model, rows, secs, device, note)
