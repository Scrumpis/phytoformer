import math

import pytest

from reproducibility.protocols.finalize_frozen_subset_finetunes import aggregate


def row(size, replicate, median):
    return {"subset_size": size, "replicate": replicate,
            "median_pearson": median}


def test_aggregate_uses_replicate_medians_and_subset_level_se():
    result = aggregate([
        row(2, 1, 0.6), row(2, 2, 0.7), row(2, 3, 0.8)
    ])[0]
    assert result["mean_of_replicate_median_pearson"] == pytest.approx(0.7)
    assert result["se_of_replicate_median_pearson"] == pytest.approx(
        0.1 / math.sqrt(3)
    )
    assert result["plotted_statistic"] == (
        "mean of replicate median Pearson R +/- SE across 3 replicates"
    )


def test_aggregate_refuses_missing_replicate():
    with pytest.raises(ValueError, match="replicates 1,2,3"):
        aggregate([row(2, 1, 0.6), row(2, 3, 0.8)])


def test_aggregate_keeps_finetuned_and_probe_series_separate():
    rows = []
    for model_type, offset in (("finetuned", 0.4), ("linear_probe", 0.1)):
        for replicate in (1, 2, 3):
            value = row(2, replicate, offset + replicate / 10)
            value["model_type"] = model_type
            rows.append(value)
    result = aggregate(rows)
    assert [item["model_type"] for item in result] == [
        "finetuned", "linear_probe"
    ]
    assert result[0]["mean_of_replicate_median_pearson"] == pytest.approx(0.6)
    assert result[1]["mean_of_replicate_median_pearson"] == pytest.approx(0.3)
