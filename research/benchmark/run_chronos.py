"""Amazon Chronos models, zero-shot (no training on NT data).

  chronos_bolt_base  amazon/chronos-bolt-base (205M parameters)
  chronos_2          amazon/chronos-2 (120M parameters)

The point forecast is the model's median. Run from research/benchmark:
  ../.venv/bin/python run_chronos.py [model names...]
"""
import sys
import numpy as np
import torch
from chronos import BaseChronosPipeline

from harness import H, run_model

DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"
MODELS = {"chronos_bolt_base": "amazon/chronos-bolt-base", "chronos_2": "amazon/chronos-2"}


def median_of(q):
    """Median forecast as counters x 12, whatever shape the pipeline returns."""
    if isinstance(q, (list, tuple)):                       # Chronos-2: one (variates, H, q) per series
        return np.stack([np.asarray(x)[0, :, 0] for x in q])
    q = np.asarray(q)
    return q[:, :, 0] if q.ndim == 3 else q[:, 0, :, 0]


for name in sys.argv[1:] or MODELS:
    repo = MODELS[name]
    pipe = BaseChronosPipeline.from_pretrained(repo, device_map=DEVICE, torch_dtype=torch.float32)
    is_v2 = name == "chronos_2"

    def forecast(Y, pipe=pipe, is_v2=is_v2):
        x = torch.tensor(Y, dtype=torch.float32)
        q, _ = pipe.predict_quantiles(x[:, None, :] if is_v2 else x, prediction_length=H, quantile_levels=[0.5])
        return median_of(q)

    run_model(name, forecast, device=DEVICE, note=f"zero-shot, {repo}")
