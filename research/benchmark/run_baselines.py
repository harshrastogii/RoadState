"""Simple forecasting methods for the paper A benchmark.

  copy_last_year   each month equals the same month last year
  avg_last_3_years each month equals the average of the same month in the last 3 years
  ets              classic exponential smoothing: damped trend + yearly pattern, on log values
  boosted_trees    one gradient-boosted tree model trained on all counters at once
                   (scikit-learn HistGradientBoosting, the same family as LightGBM)

Run:  ../.venv/bin/python run_baselines.py      (from research/benchmark)
Then: ../.venv/bin/python score.py
"""
import warnings
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from harness import H, run_model, area_flags

URBAN = area_flags().astype(float)


def copy_last_year(Y):
    return Y[:, -12:]


def avg_last_3_years(Y):
    return np.mean([Y[:, Y.shape[1] - 12 * k:Y.shape[1] - 12 * (k - 1)] for k in (1, 2, 3)], axis=0)


def ets(Y):
    out = np.empty((len(Y), H))
    for i, y in enumerate(Y):
        z = np.log1p(y)
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = ExponentialSmoothing(z, trend="add", damped_trend=True, seasonal="add",
                                           seasonal_periods=12, initialization_method="estimated").fit()
            f = fit.forecast(H)
            if not np.all(np.isfinite(f)):
                raise ValueError("non-finite forecast")
        except Exception:
            f = z[-12:]                     # fall back to copy-last-year
        out[i] = np.expm1(f)
    return out


def _features(Y, o):
    """Features for the 12 months after month index o (Y[:, :o] is known), scaled by
    the counter's average over the 12 months before o so big and small roads share one model."""
    level = Y[:, o - 12:o].mean(axis=1)
    level = np.where(level > 0, level, 1.0)
    nan = np.full(len(Y), np.nan)
    rows = []
    for h in range(H):
        t = o + h
        rows.append(np.column_stack([
            np.full(len(Y), h + 1),                         # months ahead
            np.full(len(Y), t % 12 + 1),                    # calendar month (series start in January)
            Y[:, t - 12] / level,                           # same month last year
            Y[:, t - 24] / level if t >= 24 else nan,       # same month two years ago
            Y[:, o - 1] / level,                            # most recent month
            Y[:, o - 3:o].mean(axis=1) / level,             # last 3 months
            Y[:, o - 12:o].mean(axis=1) / Y[:, o - 24:o - 12].mean(axis=1) if o >= 24 else nan,
            np.log(level),                                  # size of the road
            URBAN,
        ]))
    return np.stack(rows, axis=1), level[:, None]


def boosted_trees(Y):
    o = Y.shape[1]
    X_tr, y_tr = [], []
    for oo in range(24, o - H + 1, 12):                     # past origins whose targets are all known
        F, lev = _features(Y, oo)
        X_tr.append(F.reshape(-1, F.shape[-1]))
        y_tr.append((Y[:, oo:oo + H] / lev).reshape(-1))
    model = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15,
                                          min_samples_leaf=20, random_state=0)
    model.fit(np.vstack(X_tr), np.concatenate(y_tr))
    F, lev = _features(Y, o)
    return model.predict(F.reshape(-1, F.shape[-1])).reshape(len(Y), H) * lev


if __name__ == "__main__":
    for name, fn in {"copy_last_year": copy_last_year, "avg_last_3_years": avg_last_3_years,
                     "ets": ets, "boosted_trees": boosted_trees}.items():
        run_model(name, fn, note="simple method")
