"""Score every model's saved forecasts the same way and write the summary.

Reads results/forecasts/<model>.csv (from run_baselines.py and the AI model runners)
and compares each forecast with the published value.

Scores per counter and test year
  ape   average % miss: mean of |forecast - actual| / actual
  mase  average miss divided by the counter's normal year-to-year change before the
        test year (1.00 = off by about one normal year's change)
Scored months: "published" run = every month the NT did not shade; "checked" run =
also not suspect (data.suspect_months).

Run:  ../.venv/bin/python score.py
Writes results/scores_all.csv and results/summary.md
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

from data import load, suspect_months, clean_history
from harness import FC_DIR, TIMINGS, MAIN_YEARS, SHOCK_YEARS, TEST_YEARS, H

OUT = Path(__file__).resolve().parent / "results"
RNG = np.random.default_rng(20261204)
BASELINES = ["copy_last_year", "avg_last_3_years", "ets", "boosted_trees"]

values, scored, info = load()
suspect, reasons = suspect_months(values)
sites = list(values.index)
years = np.array([p.year for p in values.columns])
RAW = values.to_numpy()
OK = {"published": scored.to_numpy(), "checked": scored.to_numpy() & ~suspect.to_numpy()}
# scale: normal year-to-year change in the history each run's models saw
SCALE = {}
for run in OK:
    for year in TEST_YEARS:
        o = int(np.argmax(years == year))
        hist = RAW[:, :o] if run == "published" else clean_history(values, reasons, year).to_numpy()[:, :o]
        SCALE[(run, year)] = np.mean(np.abs(hist[:, 12:] - hist[:, :-12]), axis=1)

rows = []
models = sorted(p.stem for p in FC_DIR.glob("*.csv"))
for model in models:
    fc = pd.read_csv(FC_DIR / f"{model}.csv")
    for (run, year), g in fc.groupby(["run", "test_year"]):
        pred = g.pivot(index="site", columns="month", values="forecast").reindex(sites).to_numpy()
        o = int(np.argmax(years == year))
        actual = RAW[:, o:o + H]
        ok = OK[run][:, o:o + H] & (actual > 0)
        err = np.abs(pred - actual)
        for i, s in enumerate(sites):
            m = ok[i]
            rows.append({"model": model, "run": run, "test_year": year, "site": s, "area": info.area.iloc[i],
                         "years": "shock" if year in SHOCK_YEARS else "main", "months_scored": int(m.sum()),
                         "ape": float(np.mean(err[i][m] / actual[i][m]) * 100) if m.any() else np.nan,
                         "mase": float(np.mean(err[i][m]) / SCALE[(run, year)][i])
                         if m.any() and SCALE[(run, year)][i] > 0 else np.nan})
scores = pd.DataFrame(rows)
scores.to_csv(OUT / "scores_all.csv", index=False)


def per_counter(df, col):
    return df.groupby(["model", "site"])[col].mean().unstack(0)


def ci(v, stat):
    v = v[~np.isnan(v)]
    boots = [stat(RNG.choice(v, len(v))) for _ in range(2000)]
    return stat(v), *np.percentile(boots, [2.5, 97.5])


def paired_vs(df, model, ref, col="ape"):
    """Share of counters where `model` beats `ref`, and the median difference with a 95% range."""
    pc = per_counter(df, col)[[model, ref]].dropna()
    d = (pc[model] - pc[ref]).to_numpy()
    boots = [np.median(RNG.choice(d, len(d))) for _ in range(2000)]
    return (d < 0).mean() * 100, np.median(d), *np.percentile(boots, [2.5, 97.5])


timing = json.loads(TIMINGS.read_text()) if TIMINGS.exists() else {}
ai = [m for m in models if m not in BASELINES]
order = [m for m in BASELINES if m in models] + ai
best_simple = "avg_last_3_years"

lines = ["# Paper A benchmark: results", "",
         "Each model forecasts a whole year (12 months) from the years before it, for 90 counters. "
         "Scores are per counter, summarised across counters with a 95% range (resampling counters). Lower is better.", "",
         "- **Typical % miss:** the median counter's average monthly miss, as a share of real traffic.",
         "- **Miss vs normal yearly change:** average miss divided by how much that counter's traffic normally "
         "changes from one year to the next (1.00 = off by about one normal year's change).", "",
         f"**Two versions.** *Checked*: {int(suspect.to_numpy().sum())} counter-months that look like recording errors are "
         "repaired in the history (earlier years only) and left out of scoring. *Published*: the data exactly as published, "
         "scored on every month the NT did not shade.", ""]
for run in ("checked", "published"):
    for yrs, title in (("main", "test years 2018, 2019, 2021-25"), ("shock", "2020, the COVID year")):
        sel = scores[(scores.run == run) & (scores.years == yrs)]
        lines += [f"## {run.capitalize()} data, {title}", "",
                  "| Model | All 90: typical % miss | Urban 42 | Rural 48 | All 90: miss vs normal yearly change |",
                  "|---|---|---|---|---|"]
        a_all, a_u, a_r = (per_counter(d, "ape") for d in (sel, sel[sel.area == "urban"], sel[sel.area == "rural"]))
        m_all = per_counter(sel, "mase")
        for model in order:
            f = lambda pc, stat: "{:.1f}% ({:.1f}–{:.1f})".format(*ci(pc[model].to_numpy(), stat))
            mm = ci(m_all[model].to_numpy(), np.mean)
            lines.append(f"| {model} | {f(a_all, np.median)} | {f(a_u, np.median)} | {f(a_r, np.median)} | "
                         f"{mm[0]:.2f} ({mm[1]:.2f}–{mm[2]:.2f}) |")
        lines.append("")
        if ai and best_simple in models:
            lines += [f"**Each AI model against {best_simple}** (same counters, typical % miss):", "",
                      "| Model | Counters where it wins | Median difference (points) |", "|---|---|---|"]
            for model in ai:
                w, d, lo, hi = paired_vs(sel, model, best_simple)
                lines.append(f"| {model} | {w:.0f}% | {d:+.1f} ({lo:+.1f} to {hi:+.1f}) |")
            lines.append("")
by_year = (scores[(scores.run == "checked") & (scores.years == "main")]
           .groupby(["test_year", "model"]).ape.median().unstack()[order])
lines += ["## Typical % miss by test year (checked data)", "", by_year.round(1).to_markdown(), "",
          "## Compute time (both versions, 8 test years each, 90 counters, Apple M2 laptop)", "",
          "| Model | Seconds | Device | Note |", "|---|---|---|---|",
          *[f"| {m} | {timing.get(m, {}).get('seconds_all_runs', '')} | {timing.get(m, {}).get('device', '')} | "
            f"{timing.get(m, {}).get('note', '')} |" for m in order], ""]
(OUT / "summary.md").write_text("\n".join(lines))
print("\n".join(lines))
