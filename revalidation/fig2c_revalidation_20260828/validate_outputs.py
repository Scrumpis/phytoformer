#!/usr/bin/env python3
"""Independent structural and arithmetic validation of Figure 2C/A-B outputs."""

import csv
import json
import sys
from pathlib import Path

import numpy as np


def rows(path):
    with open(path, newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main():
    root = Path(sys.argv[1]).resolve()
    primary = rows(root / "joined_per_track_metrics.tsv")
    matched = rows(root / "joined_per_track_metrics_protocol_matched.tsv")
    assert len(primary) == len(matched) == 176
    for table in (primary, matched):
        assert [int(row["index"]) for row in table] == list(range(176))
        assert len({row["identifier"] for row in table}) == 176
        for row in table:
            assert np.isclose(
                float(row["delta_pearson"]),
                float(row["new_pearson"]) - float(row["historical_pearson"]),
                rtol=0, atol=1e-15,
            )
            assert np.isclose(
                float(row["delta_spearman"]),
                float(row["new_spearman"]) - float(row["historical_spearman"]),
                rtol=0, atol=1e-15,
            )
    assert [(r["index"], r["identifier"]) for r in primary] == [
        (r["index"], r["identifier"]) for r in matched
    ]
    summary = rows(root / "overall_summary.tsv")
    assert len(summary) == 2
    for table, result in zip((primary, matched), summary):
        dp = np.array([float(r["delta_pearson"]) for r in table])
        ds = np.array([float(r["delta_spearman"]) for r in table])
        assert int(result["pearson_improved"]) == int((dp > 0).sum())
        assert int(result["spearman_improved"]) == int((ds > 0).sum())
        assert np.isclose(float(result["mean_delta_pearson"]), dp.mean())
        assert np.isclose(float(result["mean_delta_spearman"]), ds.mean())
    assays = rows(root / "assay_summary.tsv")
    assert len(assays) == 6
    assert {(r["comparison"], r["assay"]) for r in assays} == {
        (comparison, assay) for comparison in (
            "canonical_bf16_vs_new_fp16", "historical_fp16_vs_new_fp16"
        ) for assay in ("ATAC", "CAGE", "ChIP")
    }
    assert len(rows(root / "fig2c_track_values.tsv")) == 12 * 119 + 4 * 118
    correlations = rows(root / "fig2c_displayed_region_correlations.tsv")
    assert len(correlations) == 8
    diagnostics = rows(root / "chip_target_diagnostics.tsv")
    assert len(diagnostics) == 6
    old_strong = next(r for r in diagnostics if r["regime"] == "Historical hard clip"
                      and r["scope"] == "strong_chIP")
    new_strong = next(r for r in diagnostics if r["regime"] == "New soft clip"
                      and r["scope"] == "strong_chIP")
    assert int(old_strong["longest_run_at_maximum_bins"]) > 1
    assert int(new_strong["longest_run_at_maximum_bins"]) == 1
    for stem in ("fig2c_revalidated_checkpoint", "fig2c_old_vs_new_comparison",
                 "strong_chip_old_vs_new_comparison", "ab_metric_summary"):
        for suffix in ("svg", "png", "pdf"):
            assert (root / f"{stem}.{suffix}").stat().st_size > 1000
    provenance = json.load(open(root / "provenance.json"))
    assert provenance["record_type"] == "fig2c_and_full176_preprocessing_ab_revalidation"
    print("OUTPUT VALIDATION: PASS")


if __name__ == "__main__":
    main()
