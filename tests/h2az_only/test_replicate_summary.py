"""Synthetic temporary records test aggregation, never representing trained runs."""
import json
import os
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import numpy as np
import pandas as pd

from reproducibility.experiments.h2az_only.summarize_replicates import common_population, main


class ReplicateSummary(unittest.TestCase):
    def test_reordered_evaluation_bins_cannot_be_silently_pooled(self):
        frame = pd.DataFrame(dict(chrom=['s', 's'], start=[0, 128], end=[128, 256], category=[0, 1]))
        common_population([frame, frame.copy(), frame.copy()])
        with self.assertRaises(ValueError):
            common_population([frame, frame.iloc[::-1]])

    # Explicit synthetic-test font already bundled with Matplotlib; no manuscript typography change.
    @mock.patch.dict(os.environ, {"PHYTOFORMER_PLOT_FONT": "DejaVu Sans"})
    def test_synthetic_three_run_tables_and_vector_figure(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            runs = []
            for i, source in enumerate([139, 38, 99], start=1):
                run = root / f'fixture_run_{i}'
                (run / 'analysis').mkdir(parents=True)
                (run / 'ath_test').mkdir()
                identifier = f'synthetic_fixture_assay_{i}'
                (run / 'run_manifest.json').write_text(json.dumps(dict(config=dict(identifier=identifier, source_index=source,
                    replicates=[f'synthetic_srr_{i}'], analysis=dict(primary_mark_fraction=.1)))))
                (run / 'execution.json').write_text(json.dumps(dict(state='complete')))
                (run / 'checkpoint_metadata.json').write_text(json.dumps(dict(checkpoint_epoch_one_based=1,
                    validation_poisson_nll=2., checkpoint_sha256='synthetic_fixture_no_checkpoint')))
                (run / 'training_summary.json').write_text(json.dumps(dict(termination_epoch_one_based=2)))
                (run / 'ath_test/summary.json').write_text(json.dumps(dict(mean_pearson=.5, mean_spearman=.4)))
                pd.DataFrame(dict(chrom=['s'] * 4, start=np.arange(4) * 128, end=np.arange(1, 5) * 128,
                                  category=np.arange(4))).to_csv(run / 'analysis/bins.tsv.gz', sep='\t', index=False)
                metric, enrich = [], []
                for model in ['H2A.Z-only', 'Full 176-track reference']:
                    for mark in ['h3k4me3', 'h3k27me3']:
                        metric.append(dict(model=model, observed=mark, association='cross-feature association', pearson=.5 + i * .01))
                    for category in ['H3K4me3 only', 'H3K27me3 only', 'Both']:
                        enrich.append(dict(model=model, mark_fraction=.1, matching='promoter_distance_gc', category=category,
                            high_enrichment=2., high_enrichment_low=1.2, high_enrichment_high=2.8, mean_difference_low=.5, matched_fraction=1.))
                pd.DataFrame(metric).to_csv(run / 'analysis/metrics.tsv', sep='\t', index=False)
                pd.DataFrame(enrich).to_csv(run / 'analysis/enrichment.tsv', sep='\t', index=False)
                pd.DataFrame(dict(chrom=['scaffold_4'] * 8, start=21900000 + np.arange(8) * 128,
                    prediction=np.arange(8) + i, full=np.arange(8) + i + 1,
                    h3k4me3=np.arange(8), h3k27me3=np.arange(8)[::-1], valid=[True] * 8)).to_csv(run / 'analysis/illustrative_locus.tsv', sep='\t', index=False)
                (run / 'analysis/analysis_provenance.json').write_text('{}\n')
                runs.append(dict(replicate=i, source_index=source, identifier=identifier, job_id='synthetic', path=str(run)))
            design = root / 'synthetic_design.json'
            design.write_text(json.dumps(dict(runs=runs)))
            out = root / 'aggregate'
            main(design, out)
            report = json.loads((out / 'summary.json').read_text())
            self.assertEqual(report['datasets_passing'], 3)
            self.assertEqual(report['n_common_bins'], 4)
            self.assertEqual(len(pd.read_csv(out / 'cross_species_metrics.csv')), 12)
            self.assertGreater((out / 'Supplement_H2AZ_three_single_track.pdf').stat().st_size, 1000)

    def test_failed_replicate_is_reported_not_dropped(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            runs = []
            for i, source in enumerate([139, 38, 99], start=1):
                run = root / f'fixture_{i}'; run.mkdir()
                identifier = f'synthetic_fixture_{i}'
                (run / 'run_manifest.json').write_text(json.dumps(dict(config=dict(identifier=identifier, source_index=source,
                    replicates=[f'synthetic_srr_{i}']))))
                (run / 'execution.json').write_text(json.dumps(dict(state='failed' if i == 2 else 'complete')))
                runs.append(dict(replicate=i, source_index=source, identifier=identifier, job_id='synthetic', path=str(run)))
            design = root / 'synthetic_design.json'; design.write_text(json.dumps(dict(runs=runs)))
            main(design, root / 'aggregate')
            report = json.loads((root / 'aggregate/summary.json').read_text())
            self.assertEqual(report['status'], 'incomplete_or_failed_sources')
            self.assertEqual(len(report['runs']), 3)
            self.assertFalse((root / 'aggregate/Supplement_H2AZ_three_single_track.pdf').exists())


if __name__ == '__main__':
    unittest.main()
