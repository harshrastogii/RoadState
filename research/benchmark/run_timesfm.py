"""Google TimesFM models, zero-shot (no training on NT data).

  timesfm_2_5  google/timesfm-2.5-200m-pytorch
  timesfm_3    google/timesfm-3.0-pytorch

The point forecast is the model's median. Run from research/benchmark:
  ../.venv/bin/python run_timesfm.py [model names...]
"""
import sys
import numpy as np
import timesfm

from harness import H, run_model


def timesfm_2_5():
    model = timesfm.TimesFM_2p5_200M_torch.from_pretrained("google/timesfm-2.5-200m-pytorch")
    model.compile(timesfm.ForecastConfig(max_context=256, max_horizon=H, normalize_inputs=True,
                                         use_continuous_quantile_head=True, infer_is_positive=True,
                                         fix_quantile_crossing=True))

    def forecast(Y):
        point, _ = model.forecast(horizon=H, inputs=[row for row in Y])
        return np.asarray(point)[:len(Y), :H]
    return forecast, "zero-shot, google/timesfm-2.5-200m-pytorch"


def timesfm_3():
    model = timesfm.TimesFM3Forecaster.from_pretrained("google/timesfm-3.0-pytorch")

    def forecast(Y):
        outs = model.predict_batch(contexts=[row for row in Y], horizon=H, make_positive=True)
        return np.stack([np.asarray(o.forecast)[:H] for o in outs])
    return forecast, "zero-shot, google/timesfm-3.0-pytorch"


MODELS = {"timesfm_2_5": timesfm_2_5, "timesfm_3": timesfm_3}
for name in sys.argv[1:] or MODELS:
    fn, note = MODELS[name]()
    run_model(name, fn, device="cpu", note=note)
