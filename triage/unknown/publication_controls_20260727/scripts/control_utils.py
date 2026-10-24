"""Pure, deterministic utilities for isolated publication controls."""
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

def safe_output(path):
    p = Path(path).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError(f"output escapes control root: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        raise FileExistsError(f"refusing to overwrite: {p}")
    return p

def circular_shifts(lengths, permutations, seed, min_shift=4):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(permutations):
        row = []
        for n in lengths:
            if n <= 2 * min_shift:
                raise ValueError("region too short for nontrivial shift")
            allowed = np.arange(min_shift, n - min_shift + 1)
            row.append(int(rng.choice(allowed)))
        out.append(row)
    return np.asarray(out)

def shift_regions(x, lengths, shifts):
    x = np.asarray(x)
    parts, start = [], 0
    for n, shift in zip(lengths, shifts):
        parts.append(np.roll(x[start:start+n], int(shift), axis=0))
        start += n
    if start != len(x):
        raise ValueError("region lengths do not match array")
    return np.concatenate(parts)

def pearson_matrix(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("non-finite signal")
    x -= x.mean(0); y -= y.mean(0)
    den = np.sqrt((x*x).sum(0)[:,None] * (y*y).sum(0)[None,:])
    out = x.T @ y / den
    out[den == 0] = np.nan
    return out

def crossfit_ridge_residuals(x, signals, groups, alpha=1.0):
    from sklearn.linear_model import Ridge
    x, signals, groups = np.asarray(x), np.asarray(signals), np.asarray(groups)
    pred = np.full(signals.shape, np.nan)
    for g in np.unique(groups):
        tr, te = groups != g, groups == g
        if not tr.any() or not te.any():
            raise ValueError("invalid held-out grouping")
        model = Ridge(alpha=alpha).fit(x[tr], signals[tr])
        pred[te] = model.predict(x[te])
    if not np.isfinite(pred).all():
        raise ValueError("cross-fit predictions incomplete")
    return signals - pred, pred

def empirical_p(observed, null, greater=True):
    null = np.asarray(null)
    count = np.sum(null >= observed) if greater else np.sum(null <= observed)
    return float((1 + count) / (1 + len(null)))
