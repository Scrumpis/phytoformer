import math

import pytest

from reproducibility.protocols.summarize_publication_subsets import aggregate


def run(replicate, pearson, spearman):
    return {
        "model_type": "finetuned",
        "subset_size": 2,
        "replicate": replicate,
        "mean_pearson": pearson,
        "mean_spearman": spearman,
    }


def test_error_bar_unit_is_replicate_subset_not_track_or_bin():
    rows = aggregate([
        run(1, 0.6, 0.3), run(2, 0.7, 0.4), run(3, 0.8, 0.5)
    ])
    assert rows[0]["central_mean_pearson"] == pytest.approx(0.7)
    assert rows[0]["se_mean_pearson_across_subsets"] == pytest.approx(
        0.1 / math.sqrt(3)
    )
    assert rows[0]["statistical_unit"] == "independently selected target subset"


def test_missing_replicate_fails_instead_of_silently_aggregating():
    with pytest.raises(ValueError, match="exactly replicates"):
        aggregate([run(1, 0.6, 0.3), run(3, 0.8, 0.5)])
