"""IBM Tiny Time Mixer (TTM r2), zero-shot (no training on NT data).

TTM comes in fixed history lengths (52, 90, 180, ... steps). For each test year the
longest variant that fits the available months is used. 2018 has only 48 months, so
its 4 earliest missing months are filled with the same months one year later.
Inputs are standardised per counter (mean and spread of the history), as TTM expects.
TTM's frequency tokens stop at weekly, so there is no monthly setting. Two versions:
  ttm_r2              "unknown frequency" token (the library's default for unlisted data)
  ttm_r2_hourly_token the hourly token. Chosen on a synthetic 12-step repeating series
                      (never on NT data): only this token reproduces the cycle there.

Run from research/benchmark (own environment):
  ../.venv-ttm/bin/python run_ttm.py
"""
import numpy as np
import torch
from tsfm_public.toolkit.get_model import get_model

from harness import H, run_model

REPO = "ibm-granite/granite-timeseries-ttm-r2"
TOKENS = {"ttm_r2": 0, "ttm_r2_hourly_token": 7}   # 0 = out of vocabulary, 7 = hourly
_cache = {}


def model_for(length):
    if length not in _cache:
        m = get_model(REPO, context_length=length, prediction_length=H)
        m.eval()
        _cache[length] = m
    return _cache[length]


def forecast(Y, token):
    L = Y.shape[1]
    if L < 52:                      # the k months before Jan 2014 = the same months of 2014
        k = 52 - L
        pad = Y[:, 12 - k:12]
        Y = np.concatenate([pad, Y], axis=1)
    model = model_for(Y.shape[1])
    ctx = model.config.context_length
    x = Y[:, -ctx:]
    mu, sd = x.mean(axis=1, keepdims=True), x.std(axis=1, keepdims=True) + 1e-6
    kw = {}
    if getattr(model.config, "resolution_prefix_tuning", False):
        kw["freq_token"] = torch.full((len(x),), token, dtype=torch.long)
    with torch.no_grad():
        out = model(past_values=torch.tensor(((x - mu) / sd)[:, :, None], dtype=torch.float32), **kw)
    pred = out.prediction_outputs[:, :H, 0].numpy()
    return pred * sd + mu


for name, token in TOKENS.items():
    run_model(name, lambda Y, t=token: forecast(Y, t), device="cpu",
              note=f"zero-shot, {REPO}, frequency token {token} ({'unknown' if token == 0 else 'hourly'})")
print("variants used:", {k: v.config.context_length for k, v in _cache.items()})
