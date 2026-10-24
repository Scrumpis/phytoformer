"""Guards against silently restoring genome-wide annotations in Figure 3b."""
from pathlib import Path

import numpy as np
import pandas as pd
import pyBigWig
import pytest


ROOT = Path(__file__).resolve().parents[2]
AUDIT = (ROOT / "revalidation/figure3_publication" /
         "canonical_figure3_sum1_softclip192_20260831" /
         "Fig3b_window_correlations.tsv")


def _display_bins(path):
    bw = pyBigWig.open(str(path))
    # rtracklayer converts the plotted 1-based inclusive GRanges interval to
    # this 0-based half-open BigWig query.
    values = bw.values("scaffold_4", 21_900_000 - 1, 21_950_000, numpy=True)
    bw.close()
    return np.asarray([
        np.nanmean(values[start:start + 25])
        if np.isfinite(values[start:start + 25]).any() else 0.0
        for start in range(0, len(values), 25)
    ])


@pytest.mark.hpc
@pytest.mark.skipif(not AUDIT.exists(), reason="canonical Figure 3 artifacts unavailable")
def test_fig3b_window_correlations_match_independent_bigwig_calculation():
    """Detect broader-region reuse, geometry shifts, or pair-order changes."""
    audit = pd.read_csv(AUDIT, sep="\t")
    assert len(audit) == 7
    assert set(audit.interval) == {"scaffold_4:21900000-21950000"}
    assert set(audit.n_valid_bins) == {2001}
    for row in audit.itertuples():
        prediction = _display_bins(row.prediction_path)
        observed = _display_bins(row.observed_path)
        valid = np.isfinite(prediction) & np.isfinite(observed)
        independently_calculated = np.corrcoef(
            prediction[valid], observed[valid]
        )[0, 1]
        assert valid.sum() == row.n_valid_bins
        assert independently_calculated == pytest.approx(row.window_r, abs=2e-8)
        assert round(row.window_r, 2) != round(row.previous_genome_wide_r, 2)
