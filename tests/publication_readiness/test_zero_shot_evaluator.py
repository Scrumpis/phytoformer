"""Scientific contracts for zero-shot BigWig evaluation."""

import numpy as np
import pytest

from zero_shot import eval_zero_shot as evaluator


def test_missing_bigwig_coverage_is_zero_in_fixed_genomic_bins():
    """Sparse BigWig gaps must represent absent signal, not selected-away bins."""
    observed = evaluator._rasterize_bins([(0, 64, 2.0)], 0, 128, 128, "mean")
    np.testing.assert_allclose(observed, [1.0])


def test_constant_tracks_have_undefined_pearson():
    """Zero-variance tracks must not be reported as a plausible correlation of zero."""
    assert np.isnan(evaluator.pearson_raw(np.ones(4), np.arange(4.0)))
    assert np.isnan(evaluator.metrics_all(np.ones(4), np.arange(4.0))[0])


def test_cache_region_signature_includes_interior_intervals():
    """BEDs with equal endpoints but different interiors must not share cached vectors."""
    first = [("Chr1", 0, 10), ("Chr1", 20, 30), ("Chr1", 40, 50)]
    second = [("Chr1", 0, 10), ("Chr1", 25, 30), ("Chr1", 40, 50)]
    assert evaluator._regions_sig(first, 128) != evaluator._regions_sig(second, 128)


def test_prediction_target_length_mismatch_fails_instead_of_truncating(monkeypatch, tmp_path):
    """Coordinate/coverage disagreement must not be hidden by shorter-vector truncation."""
    vectors = {"target.bw": np.arange(4.0), "prediction.bw": np.arange(3.0)}
    monkeypatch.setattr(
        evaluator,
        "get_binned_vector_abs_cached",
        lambda path, *_args, **_kwargs: vectors[path],
    )
    payload = (
        0,
        {"identifier": "target", "sum_stat": "mean"},
        "CHIP",
        "target.bw",
        True,
        [("Chr1", 0, 512)],
        128,
        10,
        10,
        0,
        [(0, {"identifier": "prediction", "sum_stat": "mean"}, "prediction.bw")],
        ["identifier", "sum_stat"],
        ["identifier", "sum_stat"],
        str(tmp_path),
        "",
        False,
        0,
        False,
        100,
        0,
        123,
        False,
    )
    with pytest.raises(RuntimeError, match="Binned-vector length mismatch"):
        evaluator._eval_one_target(payload)
