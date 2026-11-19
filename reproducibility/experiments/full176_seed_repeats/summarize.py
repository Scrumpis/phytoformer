#!/usr/bin/env python3
"""Keep every seed outcome and compare held-out results only after identity checks."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

REPO = next(p for p in Path(__file__).resolve().parents if (p / 'finetune/finetune_enformer.py').is_file())
REFERENCE = Path('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100')


def validate_alignment(reference_ids, candidate_ids, reference_targets, candidate_targets):
    if reference_ids != candidate_ids:
        raise ValueError('Track identity/order differs; do not pool seeds')
    if reference_targets.shape != candidate_targets.shape or not np.array_equal(reference_targets, candidate_targets):
        raise ValueError('Held-out targets differ; do not pool seeds')


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    design = json.loads((REPO / 'reproducibility/experiments/full176_seed_repeats/seed_runs.json').read_text())
    protocol = json.loads((REPO / 'reproducibility/protocols/full_176_protocol_comparison/canonical_fp16_lr2e-4.json').read_text())
    expected = json.loads((REPO / 'reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json').read_text())['files']
    records = [dict(seed=42, status='complete', role='existing canonical reference',
                    root=str(REFERENCE / 'seed42'), evaluation=str(REFERENCE / 'test_evaluation_rc_tta.20260828T093011-0400'),
                    checkpoint_sha256=protocol['artifacts']['checkpoint_sha256'],
                    checkpoint_epoch=protocol['checkpoint_epoch_one_based'],
                    skipped_training_batches=2, skipped_validation_batches=0)]
    for r in design['runs']:
        root = REPO / 'reproducibility' / r['path']
        state_path = root / 'execution.json'
        state = json.loads(state_path.read_text()) if state_path.exists() else {'state': 'prepared/queued'}
        training = json.loads((root / 'training_summary.json').read_text()) if (root / 'training_summary.json').exists() else {}
        records.append(dict(seed=r['seed'], status=state['state'], role='new matched repeat', root=str(root),
                            evaluation=str(root / 'evaluation'), checkpoint_sha256=training.get('checkpoint_sha256', ''),
                            error=state.get('error', ''), training_launcher_wall_seconds=training.get('training_launcher_wall_seconds', ''),
                            checkpoint_epoch=training.get('checkpoint_epoch_one_based', ''),
                            skipped_training_batches=training.get('skipped_nonfinite_training_batches', ''),
                            skipped_validation_batches=training.get('skipped_nonfinite_validation_batches', '')))
    keys = list(dict.fromkeys(k for r in records for k in r))
    with (out / 'all_seed_status.tsv').open('x', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, delimiter='\t'); w.writeheader(); w.writerows(records)
    if not all(r['status'] == 'complete' for r in records):
        (out / 'summary.json').write_text(json.dumps(dict(status='incomplete_or_failed_seeds', seeds=records,
                interpretation='No successful-seed-only stability aggregate generated; retain every outcome'), indent=2) + '\n')
        return
    reference_ids, reference_targets = None, None
    per_seed, per_track, hashes = [], [], {}
    for r in records:
        root = Path(r['evaluation'])
        for filename in ['provenance.json', 'summary.json', 'per_track_metrics.tsv', 'predictions_and_targets.npz']:
            p = root / filename
            h = hashlib.sha256()
            with p.open('rb') as f:
                for block in iter(lambda: f.read(8 << 20), b''): h.update(block)
            hashes[str(p)] = h.hexdigest()
        provenance = json.loads((root / 'provenance.json').read_text())
        if provenance['checkpoint_sha256'] != r['checkpoint_sha256'] or provenance['final_exit_status'] != 0:
            raise ValueError('Evaluation checkpoint identity/status differs')
        dataset = provenance['dataset']
        actual = {'targets.txt': dataset['targets']['sha256'], 'sequences.bed': dataset['sequences_bed']['sha256'],
                  'statistics.json': dataset['statistics']['sha256']}
        actual.update({'tfrecords/' + Path(x['path']).name: x['sha256'] for x in dataset['test_files']})
        if any(actual.get(k) != expected[k] for k in ['targets.txt', 'sequences.bed', 'statistics.json', 'tfrecords/test-0.tfr']):
            raise ValueError('Old or incompatible held-out dataset')
        with (root / 'per_track_metrics.tsv').open() as f:
            tracks = list(csv.DictReader(f, delimiter='\t'))
        ids = [t['identifier'] for t in tracks]
        with np.load(root / 'predictions_and_targets.npz') as arrays:
            targets = arrays['targets']
            if targets.shape != (46, 896, 176): raise ValueError('Unexpected held-out target geometry')
            if reference_ids is None:
                reference_ids, reference_targets = ids, targets.copy()
            else:
                validate_alignment(reference_ids, ids, reference_targets, targets)
        summary = json.loads((root / 'summary.json').read_text())
        per_seed.append(dict(seed=r['seed'], role=r['role'], checkpoint_sha256=r['checkpoint_sha256'],
                             mean_pearson=summary['mean_pearson'], median_pearson=summary['median_pearson'],
                             mean_spearman=summary['mean_spearman'], mean_poisson_nll=summary['mean_poisson_nll_full']))
        for track in tracks:
            per_track.append(dict(seed=r['seed'], identifier=track['identifier'], pearson_r=track['pearson_r'], spearman_rho=track['spearman_rho']))
    for filename, rows in [('seed_metrics.tsv', per_seed), ('per_track_seed_metrics.tsv', per_track)]:
        with (out / filename).open('x', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t'); w.writeheader(); w.writerows(rows)
    (out / 'summary.json').write_text(json.dumps(dict(status='complete', seeds=[r['seed'] for r in records],
        source_sha256=hashes, target_arrays_equal=True, source_track_order_equal=True,
        interpretation='Matched training-seed repeats41/42/43; canonical model/figures unchanged; no model selected using test performance'), indent=2) + '\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--out', required=True, type=Path)
    main(p.parse_args().out.resolve())
