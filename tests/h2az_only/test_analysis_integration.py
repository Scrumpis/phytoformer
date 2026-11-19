"""Tiny synthetic BigWig-to-figure pipeline; all outputs live in a temporary directory."""
import json
import os
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import numpy as np
import pandas as pd
import pyBigWig

from reproducibility.experiments.h2az_only.analysis import analyse
from reproducibility.experiments.h2az_only.prepare import sha
from reproducibility.experiments.h2az_only.figure import style, figure


class AnalysisIntegration(unittest.TestCase):
    # Explicit synthetic-test font already bundled with Matplotlib; no manuscript typography change.
    @mock.patch.dict(os.environ, {"PHYTOFORMER_PLOT_FONT": "DejaVu Sans"})
    def test_mask_labels_matching_and_vector_figure_exchange(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp)
            chrom, n = "scaffold_4", 1536
            x = np.arange(n)
            a = np.where(x % 32 < 4, 10., 0.)
            r = np.where((x + 2) % 64 < 8, 20., 0.)
            pred = 1 + a + r
            paths = []
            for name, values in [("pred", pred), ("full", pred * 2), ("active", a), ("repressive", r)]:
                path = run / (name + ".bw")
                bw = pyBigWig.open(str(path), "w")
                bw.addHeader([(chrom, n * 128)])
                keep = x != 200
                ends = (x + 1) * 128
                ends[201] -= 64  # Deliberately partial coverage must also be excluded.
                bw.addEntries([chrom] * int(keep.sum()), (x[keep] * 128).tolist(), ends=ends[keep].tolist(), values=values[keep].astype(float).tolist())
                bw.close()
                paths.append(str(path))
            (run / "prediction").mkdir()
            (run / "prediction/preds_list.tsv").write_text("index\tfile\tdescription\n0\t" + paths[0] + "\tH2AZ\n")
            (run / "observed.tsv").write_text("index\tfile\tdescription\n0\t" + paths[2] + "\tH3K4me3\n1\t" + paths[3] + "\tH3K27me3\n")
            (run / "aly_test.bed").write_text(f"{chrom}\t0\t{n * 128}\n")
            (run / "fixture.fa").write_text(f">{chrom}\n" + "ACGT" * (n * 32) + "\n")
            (run / "fixture.gff").write_text("".join(f"{chrom}\tfixture\tgene\t{t+1}\t{t+1500}\t.\t{strand}\t.\tID=g{t}\n" for t, strand in [(10000, "+"), (50000, "-"), (90000, "+"), (130000, "-")]))
            settings = dict(primary_mark_fraction=.1, sensitivity_mark_fractions=[.05, .2], high_prediction_fraction=.1,
                            distance_edges_bp=[500, 1000, 2000, 5000, 10000], gc_edges=[.3, .4, .5],
                            block_bp=16384, bootstrap_replicates=3, seed=42, locus=[chrom, 0, 50000])
            cfg = dict(analysis=settings, observed_manifest=str(run / "observed.tsv"), full_prediction=paths[1],
                       aly_gff=str(run / "fixture.gff"), aly_fasta=str(run / "fixture.fa"))
            (run / "run_manifest.json").write_text(json.dumps(dict(config=cfg, smoke_only=False, input_and_code_sha256={p: sha(p) for p in paths})))
            analyse(run)
            bins = pd.read_csv(run / "analysis/bins.tsv.gz", sep="\t")
            self.assertEqual(len(bins), n - 2)
            self.assertFalse(bins.start.isin([200 * 128, 201 * 128]).any())
            self.assertEqual(set(bins.category), {0, 1, 2, 3})
            metrics = pd.read_csv(run / "analysis/metrics.tsv", sep="\t")
            agreement = metrics.loc[metrics.observed == "full-model H2A.Z"].iloc[0]
            self.assertAlmostEqual(agreement.pearson, 1)
            self.assertAlmostEqual(agreement.spearman, 1)
            style()
            figure(run)
            for suffix in ("svg", "pdf"):
                self.assertGreater((run / f"analysis/Supplement_H2AZ.{suffix}").stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
