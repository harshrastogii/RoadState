"""Salesforce Moirai 2.0, zero-shot (no training on NT data).

  moirai_2_small  Salesforce/moirai-2.0-R-small

The whole available history is given as context; the point forecast is the median.
Run from research/benchmark (own environment):
  ../.venv-moirai/bin/python run_moirai.py
"""
import numpy as np
from uni2ts.model.moirai2 import Moirai2Forecast, Moirai2Module

from harness import H, run_model

REPO = "Salesforce/moirai-2.0-R-small"
module = Moirai2Module.from_pretrained(REPO)
levels = list(getattr(module, "quantile_levels", [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]))
MEDIAN = levels.index(0.5)


def forecast(Y):
    model = Moirai2Forecast(prediction_length=H, target_dim=1, feat_dynamic_real_dim=0,
                            past_feat_dynamic_real_dim=0, context_length=Y.shape[1], module=module)
    out = model.predict(past_target=[row[:, None] for row in Y])       # batch x quantiles x 12 (x 1)
    out = np.asarray(out)
    return out[:, MEDIAN, :H] if out.ndim == 3 else out[:, MEDIAN, :H, 0]


run_model("moirai_2_small", forecast, device="cpu", note=f"zero-shot, {REPO}")
