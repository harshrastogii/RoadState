# Paper A benchmark

Can AI forecasting models predict monthly NT road traffic better than simple methods?

## The test

- **Data:** 90 traffic counters with every month from January 2014 to December 2025 (42 urban, 48 rural), from `research/audit/madt_long_2014_2025.csv`.
- **How it works:** for each test year, every model sees only the months before that year and predicts all 12 months of it. Predictions are compared with what the NT published.
- **Test years:** 2018, 2019 and 2021–25. 2020 (COVID) is scored separately as a shock year.
- **Same inputs and scoring for every model:** `harness.py` hands each model its inputs, and `score.py` scores all of them.
- **Bad data:**
  - Months the NT shaded as adjusted are never scored.
  - A further 433 counter-months look like recording errors (zeros, impossible spikes, years that disagree with the NT's later corrected figures). They are listed in `results/suspect_months.csv`.
  - The **checked** results repair these in the history, using only earlier years, and leave them out of scoring.
  - The **published** results use the data exactly as published.

## The models

| Model | What it is | Trained on NT data? |
|---|---|---|
| copy_last_year | Next March = last March | – |
| avg_last_3_years | Next March = average of the last three Marches | – |
| ets | A classic statistics formula: trend plus the yearly pattern | Fitted per counter |
| boosted_trees | A standard machine-learning model (scikit-learn, the same type as LightGBM) | Yes, earlier years |
| timesfm_3, timesfm_2_5 | Google TimesFM 3.0 and 2.5 | No (zero-shot) |
| chronos_2, chronos_bolt_base | Amazon Chronos-2 and Chronos-Bolt | No (zero-shot) |
| moirai_2_small | Salesforce Moirai 2.0 | No (zero-shot) |
| ttm_r2, ttm_r2_hourly_token | IBM Tiny Time Mixer | No (zero-shot) |
| moment_large_probe | MOMENT-1-large: frozen encoder, only the output layer fitted | Output layer only, earlier years |

## Results (checked data, test years 2018, 2019, 2021–25)

Typical % miss is how far off a typical counter's monthly forecast is. Lower is better.

| Model | All 90 | Urban 42 | Rural 48 | Beats avg_last_3_years on |
|---|---|---|---|---|
| **timesfm_3** | **8.7%** | 5.1% | 11.7% | **80%** of counters |
| **timesfm_2_5** | **8.7%** | **4.9%** | **11.1%** | 78% |
| avg_last_3_years (best simple) | 9.4% | 6.4% | 12.3% | – |
| chronos_2 | 10.0% | 5.5% | 12.4% | 72% |
| chronos_bolt_base | 10.1% | 5.7% | 12.7% | 59% |
| ets | 10.3% | 6.0% | 13.1% | – |
| moirai_2_small | 10.5% | 6.0% | 12.5% | 61% |
| boosted_trees | 11.5% | 6.9% | 14.3% | – |
| copy_last_year | 11.7% | 6.8% | 13.8% | – |
| ttm_r2_hourly_token | 11.7% | 6.6% | 15.3% | 27% |
| moment_large_probe | 12.8% | 7.4% | 17.6% | 23% |
| ttm_r2 | 17.9% | 9.5% | 28.3% | 9% |

What this says:

1. **TimesFM is the clear winner.**
   - It beats the best simple method on about 80% of counters, typically by about 1 percentage point.
   - It does best on urban roads (about 5% against 6.4%).
   - The same holds on the data as published.
2. **Chronos-2 is a solid second.** Chronos-Bolt and Moirai are only slightly better than the best simple method.
3. **Not every AI model helps.**
   - MOMENT and TTM do worse than simply averaging the last three years.
   - TTM has no setting for monthly data: with the "unknown" setting it ignores the yearly cycle, and with the "hourly" setting it does better but still loses.
4. **The AI models gained most in 2021, the recovery year after COVID.** Copying last year missed by 18%, against about 10–11% for TimesFM and Chronos.
5. **Nothing predicts a shock like 2020.** Every model missed rural counters by about half that year.
6. **The best models are fast:**
   - Chronos and Moirai take a few seconds for all 90 counters and every test year.
   - TimesFM 3 takes about 30 seconds.
   - MOMENT took about 29 minutes.

Full tables with 95% ranges, results by test year and by run, and timings are in `results/summary.md`.

## Run it

Each model family has its own Python environment, because their libraries need different versions.

```bash
uv venv --python 3.11 research/.venv
uv pip install --python research/.venv/bin/python -r research/benchmark/requirements.txt torch chronos-forecasting "timesfm[torch]"
uv venv --python 3.11 research/.venv-ttm    && uv pip install --python research/.venv-ttm/bin/python granite-tsfm pandas
uv venv --python 3.11 research/.venv-moirai && uv pip install --python research/.venv-moirai/bin/python uni2ts pandas
uv venv --python 3.11 research/.venv-moment && uv pip install --python research/.venv-moment/bin/python momentfm pandas

cd research/benchmark
../.venv/bin/python run_baselines.py
../.venv/bin/python run_chronos.py
../.venv/bin/python run_timesfm.py
../.venv-ttm/bin/python run_ttm.py
../.venv-moirai/bin/python run_moirai.py
../.venv-moment/bin/python run_moment.py      # about 30 minutes
../.venv/bin/python score.py                  # writes results/summary.md
```

Model weights download from Hugging Face on first run.

## Still to do for the paper

- Test whether the gaps between models are real: a paired statistical test across counters and years.
- Check how well each model's uncertainty range covers what actually happened.
- The closure stress test: do forecast misses grow in months with recorded road closures?
- Pin exact library and model versions for reproducibility.
