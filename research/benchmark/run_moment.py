"""MOMENT-1-large with a fitted output layer ("linear probing").

MOMENT has no pre-trained forecasting layer, so it cannot forecast zero-shot. As in
the MOMENT paper, the pre-trained encoder stays frozen and only the final linear layer
is fitted. For each test year it is fitted on windows from that run's history only
(origins every 3 months, 12 months ahead), so nothing from the test year is used.
The layer is fitted as ridge regression; its strength is picked on the last year of
training windows before refitting on all of them.

Inputs go through MOMENT's own per-window normalisation (RevIN); history is
left-padded to 512 steps and the padding is masked out.

Run from research/benchmark (own environment):
  ../.venv-moment/bin/python run_moment.py
"""
import numpy as np
import torch
from momentfm import MOMENTPipeline

from harness import H, run_model

REPO = "AutonLab/MOMENT-1-large"
SEQ = 512
DEVICE = "mps" if torch.backends.mps.is_available() else "cpu"

model = MOMENTPipeline.from_pretrained(REPO, model_kwargs={"task_name": "forecasting", "forecast_horizon": H})
model.init()
model.eval().to(DEVICE)
assert not model.normalizer.affine, "the manual de-normalisation below assumes RevIN without affine weights"
_captured = {}
model.head.register_forward_hook(lambda m, inp, out: _captured.__setitem__("x", inp[0].detach()))


def encode(contexts, batch=32):
    """Frozen-encoder features plus MOMENT's normalisation stats for each context."""
    feats, means, stds = [], [], []
    for b in range(0, len(contexts), batch):
        chunk = contexts[b:b + batch]
        x = np.zeros((len(chunk), 1, SEQ), dtype=np.float32)
        mask = np.zeros((len(chunk), SEQ), dtype=np.float32)
        for i, c in enumerate(chunk):
            c = c[-SEQ:]
            x[i, 0, -len(c):] = c
            mask[i, -len(c):] = 1
        with torch.no_grad():
            model(x_enc=torch.tensor(x, device=DEVICE), input_mask=torch.tensor(mask, device=DEVICE))
        feats.append(_captured["x"].flatten(start_dim=1).float().cpu().numpy())
        means.append(model.normalizer.mean.reshape(len(chunk)).float().cpu().numpy())
        stds.append(model.normalizer.stdev.reshape(len(chunk)).float().cpu().numpy())
    return np.concatenate(feats), np.concatenate(means), np.concatenate(stds)


def ridge_dual(X, Y, lam):
    K = X @ X.T
    a = np.linalg.solve(K + lam * np.eye(len(K)), Y)
    return X.T @ a                                          # weights: features x 12


def forecast(Y):
    o = Y.shape[1]
    origins = list(range(24, o - H + 1, 3))
    ctx = [Y[i, :t] for t in origins for i in range(len(Y))]
    tgt = np.stack([Y[i, t:t + H] for t in origins for i in range(len(Y))])
    t_of = np.repeat(origins, len(Y))
    X, mu, sd = encode(ctx)
    Z = (tgt - mu[:, None]) / sd[:, None]
    X = X.astype(np.float64)
    # pick the ridge strength on the last 12 months of training origins
    hold = t_of > o - 2 * H
    scale = np.trace(X[~hold] @ X[~hold].T) / max((~hold).sum(), 1)
    best = None
    for lam in (1e-3, 1e-2, 1e-1, 1.0):
        W = ridge_dual(X[~hold], Z[~hold], lam * scale)
        err = np.mean(np.abs((X[hold] @ W) * sd[hold, None] + mu[hold, None] - tgt[hold]))
        best = min(best or (err, lam), (err, lam))
    W = ridge_dual(X, Z, best[1] * np.trace(X @ X.T) / len(X))
    Xt, mt, st = encode([row for row in Y])
    return (Xt.astype(np.float64) @ W) * st[:, None] + mt[:, None]


run_model("moment_large_probe", forecast, device=DEVICE,
          note=f"{REPO}, frozen encoder + fitted linear output layer (not zero-shot)")
