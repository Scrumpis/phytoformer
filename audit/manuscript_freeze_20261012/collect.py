"""Read-only scientific reconciliation; writes only this audit and the manifest.

No inference, plotting, checkpoint loading, source/result modification, or jobs.
Run with the existing Enformer Python environment (numpy/pandas/pyBigWig).
"""
from pathlib import Path
import csv
import hashlib
import json
import math
import re
import statistics
from collections import Counter, defaultdict

import numpy as np
import pandas as pd
import pyBigWig

REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
AT = Path('/mnt/gs21/scratch/john7932/enformer/athaliana')
AL = Path('/mnt/gs21/scratch/john7932/enformer/alyrata')
F3 = AL / 'revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2'
TARGET = AL / 'revalidation/figure3_target_preprocessing_20260831'
F1 = REPO / 'manuscript/figure1_canonical_20261004'
F2 = REPO / 'manuscript/figure2_canonical_20261004'
ED = REPO / 'manuscript/extended_data_figure2_canonical_20261004'
inventory = {}
checks = []


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(8 << 20), b''):
            h.update(block)
    return h.hexdigest()


def asset(path, expected=None):
    path = Path(path).resolve()
    key = str(path.relative_to(REPO)) if path.is_relative_to(REPO) else str(path)
    if key not in inventory:
        inventory[key] = {'path': key, 'sha256': sha(path), 'bytes': path.stat().st_size}
    if expected is not None:
        assert inventory[key]['sha256'] == expected, key
    return inventory[key]


def rows(path, delimiter='\t'):
    with Path(path).open() as handle:
        return list(csv.DictReader(handle, delimiter=delimiter))


def write_table(name, data):
    with (OUT / name).open('w') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(data[0]), delimiter='\t')
        writer.writeheader()
        writer.writerows(data)


def bed(path):
    return [(p[0], int(p[1]), int(p[2]), *p[3:])
            for p in (line.split() for line in Path(path).read_text().splitlines())]


def package(root):
    for line in (root / 'SHA256SUMS').read_text().splitlines():
        expected, name = line.split('  ', 1)
        asset(root / name, expected)
    checks.append(f'package hashes: {root}')


for root in [F1, F2, ED, F3 / 'figure']:
    package(root)
contract1 = json.loads((REPO / 'CANONICAL_MANUSCRIPT_FIG1.json').read_text())
contract2 = json.loads((REPO / 'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text())
model = asset(contract2['full_model']['checkpoint'], contract2['full_model']['checkpoint_sha256'])
training_root = Path(contract2['full_model']['run_root'])
training_records = [asset(p) for p in [training_root / 'seed42.provenance.20260828T082502-0400.txt',
                                      training_root / 'seed42.training.20260828T082502-0400.log',
                                      REPO / 'revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json']]
original_fig2_script = asset(AT / 'revalidation/nature_plants_figure2_source_files_20260831_v3/plotting_code/assemble_fig2_vector.R',
                            contract2['generation_code']['plots/assemble_fig2_vector.R'])
source1 = json.loads((F1 / 'source_data/figure1_source_manifest.json').read_text())
source2 = json.loads((F2 / 'figure2_source_manifest.json').read_text())
for source in [source1['canonical_dataset_files'], source1['source_identity']]:
    for value in source.values():
        if isinstance(value, dict) and 'path' in value and 'sha256' in value:
            # Large tensor/checkpoint identities were previously independently verified.
            # Avoid repeating large reads; retain the hash and its evidence explicitly.
            if Path(value['path']).stat().st_size < 10_000_000:
                asset(value['path'], value['sha256'])
for root in [F1 / 'code', F3 / 'provenance']:
    for path in sorted(root.iterdir()):
        if path.is_file():
            asset(path)
for path in ['plots/assemble_fig3_vector.R', 'plots/fig3a_alyrata_transfer_violin.R',
             'plots/fig3b_genomic_tracks.R', 'plots/fig3c_threshold_recovery.R',
             'revalidation/run_fig3_final_canonical_checkpoint.sh',
             'revalidation/select_fig3c_channels.py', 'revalidation/run_retrieval_threshold_grid.py',
             'annotation/regulatory_retrieval_metrics.py', 'zero_shot/run_zero_shot.py',
             'zero_shot/eval_zero_shot.py']:
    asset(REPO / path)
for filename in ['input_checksums.sha256', 'final_analysis_code_checksums.sha256']:
    for line in (F3 / 'provenance' / filename).read_text().splitlines():
        expected, name = line.split('  ', 1)
        if name in [str(REPO / k) for k in inventory if not k.startswith('/')] or name == model['path']:
            asset(name, expected)
checks.append('sealed Figure 3 analysis-code hashes match current scripts')

# Expected: exact full frozen test population, distinct 114688-bp target windows,
# disjoint 196608-bp sequence inputs, rather than merely disjoint target centres.
windows = bed(TARGET / 'canonical_dataset/sequences.bed')
initial = bed(TARGET / 'initial_geometry/sequences.bed')
test = bed(F3 / 'partitions/test_windows.bed')
valid = bed(F3 / 'partitions/validation_windows.bed')
assert test == [w[:3] for w in windows if w[3] == 'test']
assert test == [w[:3] for w in initial if w[3] == 'test']
assert valid == [w[:3] for w in windows if w[3] == 'valid']
assert len(test) == len(set(test)) == 95 and len(valid) == 92
assert all(e - s == 114688 for c, s, e, *rest in windows)
overlaps = Counter()
by_chrom = defaultdict(list)
for c, s, e, split in windows:
    by_chrom[c].append((s - 40960, e + 40960, split))
for chrom, entries in by_chrom.items():
    entries.sort()
    for i, (s, e, split) in enumerate(entries):
        for s2, e2, split2 in entries[i + 1:]:
            if s2 >= e:
                break
            overlaps['-'.join(sorted([split, split2]))] += 1
assert not overlaps, overlaps
write_table('test_window_coordinates.tsv', [
    {'test_index_zero_based': i, 'chromosome': c, 'target_start_0based': s,
     'target_end_exclusive': e, 'input_start_0based': s - 40960,
     'input_end_exclusive': e + 40960, 'evaluated_bins': 896}
    for i, (c, s, e) in enumerate(test)])
write_table('test_coverage_by_scaffold.tsv', [
    {'scaffold': c, 'windows': n, 'nonredundant_evaluated_bp': n * 114688}
    for c, n in sorted(Counter(w[0] for w in test).items())])
coverage = {'test_windows': 95, 'validation_windows': 92, 'test_bins': 85120,
            'nonredundant_evaluated_bp': 95 * 114688,
            'nonredundant_test_input_bp': 95 * 196608,
            'test_scaffolds': sorted({w[0] for w in test}),
            'all_frozen_test_windows_used': True, 'full_input_overlap_pairs': 0,
            'initial_counts': dict(Counter(w[3] for w in initial)),
            'final_counts': dict(Counter(w[3] for w in windows))}
checks.append('95 distinct unchanged test windows; all full inputs disjoint across/within splits')

validation = pd.read_csv(F3 / 'evaluation_validation/pairwise_metrics.csv', float_precision='round_trip')
selection = rows(F3 / 'channel_selection_validation.tsv')
for row in selection:
    candidates = validation[(validation.targ_identifier == row['target_identifier']) &
                            validation.pred_description.str.upper().str.startswith('CHIP:' + row['mark'].upper() + ':')]
    best = candidates.sort_values(['pearson', 'pred_index'], ascending=[False, True]).iloc[0]
    assert int(best.pred_index) == int(row['prediction_index'])
    assert len(candidates) == int(row['n_candidates'])
assert [int(r['prediction_index']) for r in selection] == [42, 81]
asset(F3 / 'channel_selection_validation.tsv')
checks.append('independent validation-only selector reproduces channels 42/81')
prediction_inventory = {}
for line in (F3 / 'provenance/prediction_bigwigs.sha256').read_text().splitlines():
    digest, path = line.split('  ', 1)
    prediction_inventory[path] = digest
assert len(prediction_inventory) == 176
observed_validation = json.loads((TARGET / 'TARGET_VALIDATION.json').read_text())
observed_files = []
for p in (TARGET / 'canonical_observed_bigwigs_exact_extremeclip').glob('*.bw'):
    observed_files.append(asset(p, observed_validation['hashes'][p.name]))
browser = rows(F3 / 'figure/Fig3b_window_correlations.tsv')
for r in browser:
    asset(r['prediction_path'], prediction_inventory[r['prediction_path']])
    vals = []
    for path in [r['prediction_path'], r['observed_path']]:
        with pyBigWig.open(path) as bw:
            values = np.asarray(bw.values('scaffold_4', 21899999, 21950000, numpy=True), dtype=float)
        vals.append(np.array([np.nanmean(v) if np.isfinite(v).any() else 0
                              for v in [values[i:i+25] for i in range(0, len(values), 25)]]))
    assert len(vals[0]) == len(vals[1]) == 2001
    assert math.isclose(float(np.corrcoef(*vals)[0, 1]), float(r['window_r']), abs_tol=1e-12)
for r in selection:
    asset(r['prediction_path'], prediction_inventory[r['prediction_path']])
checks.append('all seven Figure 3b local correlations independently recomputed from exact-coordinate BigWigs; used BWs rehashed')

retrieval = []
for path in sorted((F3 / 'retrieval_test').glob('*.summary.tsv')):
    r = rows(path)[0]
    asset(path)
    n, nt, npred, k = [int(r[key]) for key in
                       ['n_bins_total', 'n_true_peak_bins', 'n_predicted_peak_bins', 'n_overlap_bins']]
    assert n == 85120
    for key, expected in [('precision', k / npred), ('recall', k / nt),
                          ('fraction_peaks_recovered', k / nt),
                          ('expected_overlap_random', npred * nt / n),
                          ('fold_enrichment_over_random', k * n / (nt * npred))]:
        assert math.isclose(float(r[key]), expected, abs_tol=1e-12), (path, key)
    prefix = str(path).removesuffix('.summary.tsv')
    sets = {}
    for suffix in ['predicted_peak_bins', 'true_peak_bins', 'overlapping_peak_bins']:
        p = Path(prefix + '.' + suffix + '.bed')
        sets[suffix] = set(bed(p))
        asset(p)
    assert len(sets['predicted_peak_bins']) == npred
    assert len(sets['true_peak_bins']) == nt
    assert sets['predicted_peak_bins'] & sets['true_peak_bins'] == sets['overlapping_peak_bins']
    assert len(sets['overlapping_peak_bins']) == k
    hits = Counter()
    for c, s, e in sets['overlapping_peak_bins']:
        matching = [i for i, (wc, ws, we) in enumerate(test) if c == wc and ws <= s < e <= we]
        assert len(matching) == 1
        hits[matching[0]] += 1
    retrieval.append({'mark': path.name.split('_')[0], 'top_percent': float(r['peak_top_percent']),
                      'N': n, 'observed_bins': nt, 'predicted_bins': npred, 'overlap_bins': k,
                      'precision': k / npred, 'recall': k / nt, 'expected_random_overlap': nt * npred / n,
                      'fold_enrichment': k * n / (nt * npred), 'windows_with_overlap': len(hits),
                      'maximum_overlap_bins_in_one_window': max(hits.values(), default=0)})
assert len(retrieval) == 24
retrieval.sort(key=lambda r: (r['mark'], r['top_percent']))
write_table('retrieval_count_reconciliation.tsv', retrieval)
checks.append('24 retrieval summary formulas and exact saved BED intersections verified')

# Figure 3a: independently summarize named channels, keeping local/global scope separate.
metrics = pd.read_csv(F3 / 'evaluation_whole_genome/pairwise_metrics.csv', float_precision='round_trip')
assert len(metrics) == 352 and not metrics.duplicated(['pred_idx', 'targ_idx']).any()
metrics['mark'] = [desc.split(':')[1] if desc.upper().startswith('CHIP:') else desc.split(':')[0]
                   for desc in metrics.pred_description]
groups = []
for (target, mark), data in metrics.groupby(['targ_idx', 'mark']):
    groups.append({'target_index': int(target), 'prediction_assay': mark, 'n_tracks': len(data),
                   'median_global_pearson': float(data.pearson_raw.median()),
                   'maximum_global_pearson': float(data.pearson_raw.max())})
assert all(sum(g['n_tracks'] for g in groups if g['target_index'] == target) == 176 for target in [0, 1])
assert all(sum(g['n_tracks'] for g in groups if g['target_index'] == target and g['n_tracks'] >= 3) == 175 for target in [0, 1])
write_table('figure3_global_group_statistics.tsv', groups)
asset(F3 / 'evaluation_whole_genome/pairwise_metrics.csv')
asset(F3 / 'evaluation_validation/pairwise_metrics.csv')
for p in (F3 / 'evaluation_whole_genome/per_target').glob('*/rankings.tsv'):
    asset(p)

# Figures 1/2/Extended Data: use existing scientific tests plus independent aggregation.
b = pd.read_csv(F1 / 'source_data/fig1_best_matches_by_plant_category.tsv', sep='\t', float_precision='round_trip')
z = pd.read_csv(F1 / 'source_data/fig1_shuffled_best_matches.tsv', sep='\t', float_precision='round_trip')
assert len(b) == len(z) == 176
fig1_summary = {'observed_best_median': float(b.best_pearson.median()),
                'shuffled_best_median': float(z.shuffled_best_pearson.median()),
                'all_pair_median': source1['panel_a']['median_pearson'],
                'category_permutation_P': 5 / 100001,
                'category_P_scope': '175 observed recipient maxima across five classes; not observed-vs-null'}
a = pd.read_csv(F2 / 'source_data/fig2a_per_track_metrics.tsv', sep='\t')
assert len(a) == 176
assert sha(F2 / 'source_data/fig2a_per_track_metrics.tsv') == sha(Path(contract2['full_model']['evaluation']) / 'per_track_metrics.tsv')
pearson_col = next(c for c in ['pearson', 'pearson_r'] if c in a)
fig2_summary = {'n_tracks': 176, 'windows': 46, 'bins_per_window': 896,
                'mean_pearson': float(a[pearson_col].mean()), 'median_pearson': float(a[pearson_col].median()),
                'min_pearson': float(a[pearson_col].min()), 'max_pearson': float(a[pearson_col].max())}
local2 = pd.read_csv(F2 / 'source_data/fig2c_track_values.tsv', sep='\t')
for assay, identity in contract2['panel_c']['tracks'].items():
    t = local2[local2.assay == assay]
    values = {kind: d.sort_values('start').score.to_numpy() for kind, d in t.groupby('signal_type')}
    assert all(len(v) == 119 for v in values.values())
    for kind, key in [('prediction', 'local_fine_tuned_pearson_r'), ('zero_shot', 'local_zero_shot_pearson_r')]:
        assert math.isclose(float(np.corrcoef(values[kind], values['truth'])[0, 1]), identity[key], abs_tol=1e-12)
local1 = pd.read_csv(F1 / 'source_data/fig1d_track_values.tsv', sep='\t')
fixed_prediction = local1[local1.signal_type == 'zero_shot'].sort_values('bin_index').score.to_numpy()
for i, t in local1.groupby('example_order'):
    observed = t[t.signal_type.str.startswith('observed_')].sort_values('bin_index').score.to_numpy()
    assert len(fixed_prediction) == len(observed) == 196
    assert math.isclose(float(np.corrcoef(fixed_prediction, observed)[0, 1]), float(t.display_pearson.iloc[0]), abs_tol=1e-12)
checks.append('Figure 1d and Figure 2c local correlations independently reproduced from plotted arrays')
cells = rows(F2 / 'source_data/fig2b_subset_cell_metrics.tsv')
aggregate = rows(F2 / 'source_data/fig2b_subset_aggregate_metrics.tsv')
subset_models = []
for r in cells:
    p = json.loads(Path(r['evaluation_provenance']).read_text())
    if r['model_type'] == 'linear_probe':
        run_root = Path(r['evaluation_provenance']).parents[1]
        completion = json.loads((run_root / 'training_completion.json').read_text())
        assert completion['best_head_sha256'] == r['checkpoint_sha256']
        assert not completion['test_used'] and p['test_used_only_after_protocol_frozen']
        checkpoint_path = str(run_root / 'best_head.pt')
        asset(checkpoint_path, r['checkpoint_sha256'])
        asset(run_root / 'training_completion.json')
        chosen = REPO / 'revalidation/subset_finetune_frozen_preprocessing/subsets' / (r['subset'] + '.txt')
        evidence = 'head checkpoint rehashed; frozen-probe training/evaluation completion records'
    else:
        assert p['checkpoint_sha256'] == r['checkpoint_sha256']
        assert p['checkpoint_strict_load']['succeeded']
        checkpoint_path = p['checkpoint']
        chosen = Path(p['command'][p['command'].index('--selected-targets') + 1])
        evidence = 'archived strict-load/evaluation provenance; full subset checkpoint not rehashed in this audit'
    subset_models.append({'model_type': r['model_type'], 'subset': r['subset'], 'run_id': r['run_id'],
                          'checkpoint': checkpoint_path, 'checkpoint_sha256': r['checkpoint_sha256'],
                          'verification': evidence,
                          'evaluation_provenance': asset(r['evaluation_provenance'])})
    asset(chosen)
    assert len(rows(chosen)) == int(r['subset_size'])
for r in aggregate:
    values = [float(c['median_pearson']) for c in cells
              if c['model_type'] == r['model_type'] and c['subset_size'] == r['subset_size']]
    assert len(values) == 3
    assert math.isclose(statistics.mean(values), float(r['mean_of_replicate_median_pearson']), abs_tol=1e-14)
    assert math.isclose(statistics.stdev(values) / math.sqrt(3), float(r['se_of_replicate_median_pearson']), abs_tol=1e-14)
checks.append('Figure 2b all 42 subset runs/provenance and 14 mean/SE aggregates verified')
ed = rows(ED / 'source_data/paired_176_tracks.tsv')
assert len(ed) == 176 and all(float(r['delta_r']) > 0 for r in ed)
assert math.isclose(statistics.mean(float(r['delta_r']) for r in ed), 0.11473504860292781, abs_tol=1e-14)
for r in ed:
    assert math.isclose(float(r['delta_r']), float(r['finetuned_pearson']) - float(r['scratch_pearson']), abs_tol=1e-14)
tables = REPO / 'publication_tables_20260910'
supplementary_sources = json.loads((tables / 'source_files.json').read_text())
historical_contract = asset(F2 / 'previous_canonical_manifest.json',
    supplementary_sources[str(REPO / 'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json')]['sha256'])
for name, count in [('Supplementary_Table_At_targets_176', 176), ('Supplementary_Table_Alyrata_targets', 2),
                    ('Supplementary_Table_At176_scratch_vs_pretrained', 176)]:
    t = rows(tables / (name + '.tsv'))
    assert len(t) == count and t == rows(tables / (name + '.csv'), ',')
    asset(tables / (name + '.tsv'))
    asset(tables / (name + '.csv'))
atmeta = rows(AT / 'preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt')
suppmeta = rows(tables / 'Supplementary_Table_At_targets_176.tsv')
for m, s in zip(atmeta, suppmeta):
    assert m['identifier'] == s['identifier'] and m['description'] == s['description']
paired_supp = rows(tables / 'Supplementary_Table_At176_scratch_vs_pretrained.tsv')
for original, frozen in zip(paired_supp, ed):
    assert original['identifier'] == frozen['identifier']
    for sk, ek in [('random_initialization_pearson_r', 'scratch_pearson'),
                   ('mammalian_pretrained_fine_tuned_pearson_r', 'finetuned_pearson'),
                   ('delta_pearson_r', 'delta_r')]:
        assert float(original[sk]) == float(frozen[ek])
    for metric in ['pearson_r', 'spearman_rho', 'poisson_nll']:
        assert math.isclose(float(original['delta_' + metric]),
                            float(original['mammalian_pretrained_fine_tuned_' + metric]) -
                            float(original['random_initialization_' + metric]), abs_tol=1e-14)
almeta = rows(tables / 'Supplementary_Table_Alyrata_targets.tsv')
observed_meta = rows(TARGET / 'canonical_observed_bigwigs_exact_extremeclip/canonical_observed_targets.tsv')
for s, m in zip(almeta, observed_meta):
    assert s['identifier'] == m['identifier']
    assert s['observed_file'] == m['file']
    assert s['observed_derived_bigwig_sha256'] == m['derived_bigwig_sha256']
checks.append('supplementary metadata/CSV identity and Extended Data paired differences verified')

logs = []
historical44 = [AT / 'revalidation/subset_frozen_preprocessing' / sub / run / 'training.log'
                for sub, run in [('tair10_targets_16_rep1', 'run_d2ed4e90023e71d5'),
                                 ('tair10_targets_64_rep1', 'run_ee922fec5b1a2008')]]
for path in sorted((AT / 'finetune').glob('stdout*')) + historical44 + [Path(contract2['full_model']['run_root']) / 'seed42.training.20260828T082502-0400.log']:
    text = path.read_text(errors='replace')
    vals = [(int(e), float(v)) for e, v in re.findall(r'\[Valid\] Epoch (\d+) - Avg Loss: ([0-9.]+)', text)]
    if vals:
        logs.append({'path': str(path), 'minimum_logged_validation_epoch': min(vals, key=lambda x: x[1])[0],
                     'last_logged_epoch': vals[-1][0], 'early_stop_message': 'Early stopping triggered' in text,
                     'sha256': asset(path)['sha256']})
assert logs[-1]['minimum_logged_validation_epoch'] == 66 and logs[-1]['last_logged_epoch'] == 74
write_table('training_log_reconciliation.tsv', logs)

def files(root, names):
    return [asset(root / n) for n in names]


base_model = {'identifier': 'EleutherAI/enformer-official-rough',
              'revision': 'affe5713ae9017460706a44108289b13c5fee16c',
              'weights_sha256': '99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c',
              'verification': 'pinned recorded identity; prior verification, not rehashed this audit'}
common_at = {'assembly': 'TAIR10', 'dataset_id': 'dataset_403c3e65774b1253',
             'split': '46 held-out test windows; 896 x 128 bp per window',
             'input_bp': 196608, 'target_bp': 114688, 'crop_each_side_bp': 40960,
             'preprocessing': source2['preprocessing'], 'dataset_manifest': source1['canonical_dataset_files']}
common_al = {'assembly': 'A. lyrata MN47 / Alyrata_384_v1_scaffolds1_15.fa',
             'input_bp': 196608, 'target_bins': 896, 'bin_bp': 128,
             'preprocessing': 'float16 base read -> float32 sum128 -> scale1 -> softclip192 -> extreme quantile cap0.9999999 -> float16; training-region-derived threshold',
             'source_validation': asset(TARGET / 'TARGET_VALIDATION.json'),
             'observed_bigwigs': observed_files,
             'dataset_files': files(TARGET / 'canonical_dataset', ['targets.txt', 'statistics.json', 'sequences.bed']),
             'observed_manifest': asset(TARGET / 'canonical_observed_bigwigs_exact_extremeclip/canonical_observed_targets.tsv'),
             'model_weights_trained_on_alyrata': False,
             'target_species_information': 'observed training-partition signals set preprocessing threshold; validation observations select c channels'}
panels = {}
f1_inputs = {'1a': ['fig1_pairwise_metrics.tsv', 'fig1_shuffled_pairwise_metrics.tsv'],
             '1b': ['fig1_best_matches_by_plant_category.tsv', 'fig1_shuffled_best_matches.tsv'],
             '1c': ['fig1_best_matches_by_plant_category.tsv', 'fig1_shuffled_best_matches.tsv'],
             '1d': ['fig1d_selection.tsv', 'fig1d_track_values.tsv', 'fig1d_ranked_candidates.tsv']}
f1_scripts = ['fig1a_overall_distribution_histogram.R', 'fig1b_best_match_histogram.R',
              'fig1c_best_match_categories.R', 'fig1d_genomic_tracks.R']
f1_descriptions = ['All 5313 human outputs x 176 plant targets; observed and shuffled pairwise correlations',
                   'Maximum human-output correlation per plant target, with max-selected shuffled control',
                   '175 recipient best matches across five classes; Total H3 excluded; observed and shuffled maxima',
                   'Illustrative selected local profiles, human output550; not representative performance estimates']
for i, key in enumerate(f1_inputs):
    panels[key] = {'analysis': f1_descriptions[i], 'model': base_model, 'dataset': common_at,
                   'script': asset(F1 / 'code' / f1_scripts[i]),
                   'assembly_script': asset(F1 / 'code/assemble_fig1_vector.R'),
                   'input_results': files(F1 / 'source_data', f1_inputs[key]),
                   'final_figure': files(F1, ['Fig1.svg', 'Fig1.pdf', 'panels/Fig' + key + '.svg']),
                   'statistics': source1.get('panel_' + key[1], {}),
                   'manuscript_alignment': 'current editable manuscript unavailable; proposed text in MANUSCRIPT_CORRECTIONS.md',
                   'provenance_evidence': 'CANONICAL_MANUSCRIPT_FIG1.json and frozen source manifest/audit/checksums'}
    panels[key]['historical_superseded'] = 'Earlier Figure1 artwork/candidates are historical; v7 scientific tables retained in October4 frozen package; approved v8 artwork exact-copy freeze'
for key, inputs, script in [('2a', ['fig2a_per_track_metrics.tsv'], 'prepare_figure2.py'),
                             ('2b', ['fig2b_subset_aggregate_metrics.tsv', 'fig2b_subset_cell_metrics.tsv'], 'prepare_figure2.py'),
                             ('2c', ['fig2c_track_values.tsv'], 'prepare_figure2.py')]:
    panels[key] = {'analysis': {'2a': 'Per-track full-model held-out Pearson distribution',
                               '2b': 'Fine-tuning vs converged frozen-trunk probes; mean of three subset medians +/- SE',
                               '2c': '119 displayed bins at Chr4:14310000-14325000; test record5; local Pearson'}[key],
                   'model': subset_models if key == '2b' else model,
                   'base_model': base_model, 'dataset': common_at,
                   'script': asset(REPO / 'revalidation/figure2_publication' / script),
                   'assembly_script': original_fig2_script,
                   'current_script_note': 'Current plots/assemble_fig2_vector.R has optional scratch overlay and later label edit; frozen archived generator is authoritative',
                   'generation_script_hashes': contract2['generation_code'],
                   'input_results': files(F2 / 'source_data', inputs),
                   'final_figure': files(F2, ['Fig2.svg', 'Fig2.pdf']),
                   'statistics': fig2_summary if key == '2a' else contract2['panel_c'] if key == '2c' else aggregate,
                   'provenance_evidence': 'Figure2 frozen source manifest plus legacy-named contract; artwork label update preserved',
                   'historical_superseded': contract2['historical_noncanonical_outputs'],
                   'manuscript_alignment': 'current editable manuscript unavailable'}
for key, description, split, scripts, inputs in [
    ('3a', '176-output x two measured-target global Pearson distributions', 'whole shared genome:14 scaffolds,1546078 anchored bins',
     ['plots/fig3a_alyrata_transfer_violin.R'], [F3 / 'evaluation_whole_genome/pairwise_metrics.csv',
       F3 / 'evaluation_whole_genome/per_target/idx1__SRR1162929_avg2/rankings.tsv',
       F3 / 'evaluation_whole_genome/per_target/idx0__SRR1162931_avg2/rankings.tsv']),
    ('3b', 'Selected browser profiles and local Pearson at scaffold_4:21900000-21950000 (1-based inclusive)',
     'illustrative locus;2001 overlap-weighted25bp display bins including terminal1bp',
     ['plots/fig3b_genomic_tracks.R'], [F3 / 'figure/Fig3b_window_correlations.tsv',
                                      F3 / 'evaluation_whole_genome/pairwise_metrics.csv']),
    ('3c', 'Cumulative top-q predicted/observed128bp-bin overlap enrichment; validation-guided same-mark output selection',
     'all95 frozen test windows;85120bins;selection uses92 disjoint validation windows',
     ['annotation/regulatory_retrieval_metrics.py', 'revalidation/run_retrieval_threshold_grid.py',
      'revalidation/select_fig3c_channels.py', 'plots/fig3c_threshold_recovery.R'],
     sorted((F3 / 'retrieval_test').glob('*.summary.tsv')) + [F3 / 'channel_selection_validation.tsv',
       F3 / 'evaluation_validation/pairwise_metrics.csv', F3 / 'partitions/test_windows.bed',
       F3 / 'partitions/validation_windows.bed'])]:
    panels[key] = {'analysis': description, 'model': model, 'base_model': base_model,
                   'dataset': dict(common_al, evaluated_population=split),
                   'prediction_channel_metadata': asset(AT / 'preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt'),
                   'prediction_bigwigs': [{'path': p, 'sha256': h,
                                            'verification': 'sealed inference inventory; used b/c files rehashed in this audit'}
                                           for p, h in prediction_inventory.items()],
                   'scripts': [asset(REPO / p) for p in scripts],
                   'entrypoint': asset(REPO / 'revalidation/run_fig3_final_canonical_checkpoint.sh'),
                   'input_results': [asset(p) for p in inputs],
                   'final_figure': files(F3 / 'figure', ['Fig3.svg', 'Fig3.pdf', 'Fig3.png']),
                   'statistics': groups if key == '3a' else rows(F3 / 'figure/Fig3b_window_correlations.tsv') if key == '3b' else retrieval,
                   'provenance_evidence': [asset(F3 / 'provenance/run_identity.tsv'), asset(F3 / 'provenance/FINAL_CHAIN_AUDIT.tsv')],
                   'historical_superseded': ['revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831',
                                             str(AL / 'revalidation/figure3_canonical_targets_20260831')],
                   'limitations': 'No functional validation or genome-wide peak annotation benchmark; adjacent bins dependent; target-informed preprocessing and c output selection',
                   'display_rule': '3a violin excludes groups with fewer than3 outputs: TotalH3n1 excluded,175 plotted per target; all176 retained in source matrix' if key == '3a' else 'see analysis',
                   'manuscript_alignment': 'current editable manuscript unavailable; proposed precise wording retained'}
manifest = {'authority': 'Sole submission scientific-lineage index; component contracts are evidence, not competing choices',
            'submission_target': 'Nature Genetics', 'decision_date': '2026-10-12',
            'branch': 'publication-audit-hpc', 'starting_commit': 'a69088b7f81d1bbd3f5e78b30092ac2d95b20f46',
            'approval': 'User explicitly accepted recommendation B from audit/figure3_canonical_choice_20261005/REPORT.md',
            'final_model_training': {'checkpoint': model, 'selected_epoch_one_based': 66,
                                     'training_stopped_epoch_one_based': 74, 'records': training_records,
                                     'architecture': 'HeadAdapterWrapper176 tracks, post_transformer_embed=False, Softplus; full fine-tuning of mammalian Enformer'},
            'figure3_artwork_decision': 'Use unchanged sealed September4v2 violin artwork; heatmap v15 remains an unpromoted presentation candidate',
            'current_manuscript': {'path': None, 'status': 'not found in repository/adjacent project roots; obsolete NP PDF excluded'},
            'panels': panels,
            'supplementary': {'extended_data_figure2': {'root': str(ED.relative_to(REPO)),
                             'statistics': json.loads((ED / 'statistics.json').read_text()),
                             'source_table': asset(ED / 'source_data/paired_176_tracks.tsv'),
                             'component_contract': asset(REPO / 'CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json')},
                             'tables': [asset(p) for p in tables.glob('Supplementary*.tsv')],
                             'legacy_figure2_authority_snapshot': historical_contract,
                             'snapshot_note': 'Supplementary generation-time Figure2 contract hash is preserved exactly here; current authority alias has since been updated without changing scientific tables',
                             'remaining': 'Other supplementary text/artwork not established as current submission material'},
            'freeze_status': 'Existing analyses can freeze with constrained claims; manuscript-wide prose reconciliation pending current editable draft',
            'verification': 'audit/manuscript_freeze_20261012/verification.json',
            'artifact_inventory': inventory}
(REPO / 'CANONICAL_SCIENTIFIC_MANIFEST.json').write_text(json.dumps(manifest, indent=2) + '\n')
(OUT / 'verification.json').write_text(json.dumps({'status': 'PASS', 'checks': checks, 'coverage': coverage,
    'fig1': fig1_summary, 'fig2': fig2_summary, 'hashed_artifacts': len(inventory),
    'limitations': ['no current editable manuscript', 'epoch44 attribution unresolved',
                   'no model execution; prior strict-loading evidence retained', 'no homology or genome representativeness test']}, indent=2) + '\n')
print(json.dumps({'status': 'PASS', 'checks': checks, 'coverage': coverage, 'fig2': fig2_summary,
                  'hashed_artifacts': len(inventory)}, indent=2))
