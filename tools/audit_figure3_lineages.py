"""Read-only comparison of the named August31 and September4 Figure3 records.

Requires retained HPC inputs and numpy/pyBigWig. No prediction, threshold generation,
or source-artifact writes. The new report is evidence, not scientific promotion.
"""
import argparse
import hashlib
import json
from pathlib import Path
import statistics
import xml.etree.ElementTree as ET

import numpy as np
import pyBigWig

from audit_figure3_sources import ROOT, read


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(4 * 1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def bed(path):
    rows = [tuple(line.split()[:3]) for line in Path(path).read_text().splitlines() if line.strip()]
    assert len(set(rows)) == len(rows), path
    assert all(int(e) - int(s) == 128 for _, s, e in rows), path
    return set(rows)


def display_bins(path):
    with pyBigWig.open(str(path)) as bw:
        a = np.asarray(bw.values('scaffold_4', 21899999, 21950000, numpy=True), dtype=float)
    return np.array([np.nanmean(a[i:i+25]) if np.isfinite(a[i:i+25]).any() else 0.
                     for i in range(0, len(a), 25)])


def audit(output):
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((ROOT/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    prior = json.loads((ROOT/'docs/integration_audit/historical_figure3_fingerprint.json').read_text())
    old_matrix = Path(prior['historical_matrix'])
    assert digest(old_matrix) == prior['sha256']
    current_matrix = Path(manifest['panels']['3a']['input_results'][0]['path'])
    assert digest(current_matrix) == manifest['panels']['3a']['input_results'][0]['sha256']
    historical_hashes = {r['path']: r['sha256'] for r in
                         read(ROOT/'audit/figure3_provenance_20261005/file_inventory.tsv')}
    result = {'matrix_statistics': {}, 'retrieval': [], 'local_correlations': [], 'input_hashes': {}}
    for label, path in [('August31', old_matrix), ('September4', current_matrix)]:
        rows = read(path)
        assert len(rows) == 352
        result['input_hashes'][str(path)] = digest(path)
        groups = {}
        for row in rows:
            target = 'H3K4me3' if int(row['targ_idx']) == 1 else 'H3K27me3'
            assay = row['pred_desc'].split(':')[1]
            groups.setdefault((target, assay), []).append(float(row['pearson']))
        result['matrix_statistics'][label] = [
            {'target': t, 'assay': a, 'n': len(v), 'median': statistics.median(v), 'maximum': max(v)}
            for (t, a), v in sorted(groups.items())]
    old_root = Path(prior['retrieval'][0]['path']).parent
    for record in manifest['panels']['3c']['input_results']:
        current = Path(record['path'])
        if not current.name.endswith('_retrieval.summary.tsv'):
            continue
        assert digest(current) == record['sha256']
        old = old_root/current.name.replace('_test_', '_genome_')
        assert digest(old) == historical_hashes[str(old)]
        entry = {'mark': current.name.split('_')[0], 'source_current': str(current), 'source_old': str(old)}
        for label, path in [('August31', old), ('September4', current)]:
            row = read(path)[0]
            n, nt, npred, k = [int(row[c]) for c in ('n_bins_total', 'n_true_peak_bins', 'n_predicted_peak_bins', 'n_overlap_bins')]
            fold = k * n / (nt * npred)
            assert abs(fold-float(row['fold_enrichment_over_random'])) < 1e-10
            entry[label] = {'N': n, 'n_true': nt, 'n_predicted': npred, 'overlap': k, 'fold': fold,
                            'prediction': row['pred_bw'], 'observed': row['true_bw']}
            result['input_hashes'][str(path)] = digest(path)
            entry['top_percent'] = float(row['peak_top_percent'])
        prefix = str(current).removesuffix('.summary.tsv')
        true = bed(prefix+'.true_peak_bins.bed')
        pred = bed(prefix+'.predicted_peak_bins.bed')
        overlap = bed(prefix+'.overlapping_peak_bins.bed')
        assert true & pred == overlap
        assert (len(true), len(pred), len(overlap)) == tuple(entry['September4'][c] for c in ('n_true', 'n_predicted', 'overlap'))
        assert entry['August31']['observed'] == entry['September4']['observed']
        result['retrieval'].append(entry)
    result['retrieval'].sort(key=lambda r: (r['mark'], r['top_percent']))
    # Match all twelve points per state to the actual inherited SVG curve, allowing
    # only its two-decimal device-coordinate rounding. Fit axes, not scientific values.
    svg = ROOT/'manuscript/figure3_candidate_v16/inputs/current_Fig3.svg'
    result['svg_curve_max_residual_pt'] = {}
    for mark, color in [('H3K4me3', '#2E8B57'), ('H3K27me3', '#7B3294')]:
        curves = [el for el in ET.parse(svg).iter() if el.tag.endswith('}polyline')
                  and color in el.get('style', '') and len(el.get('points', '').split()) == 12]
        assert len(curves) == 1
        points = np.array([[float(v) for v in xy.split(',')] for xy in curves[0].get('points').split()])
        rows = [r for r in result['retrieval'] if r['mark'] == mark]
        errors = []
        for vals, observed, sign in [(np.log2([r['top_percent'] for r in rows]), points[:, 0], 1),
                                     (np.array([r['September4']['fold'] for r in rows]), points[:, 1], -1)]:
            slope, offset = np.polyfit(vals, observed, 1)
            assert slope * sign > 0
            errors.append(float(np.max(np.abs(slope*vals + offset-observed))))
        assert max(errors) < .01
        result['svg_curve_max_residual_pt'][mark] = max(errors)
    local = Path(manifest['panels']['3b']['input_results'][0]['path'])
    for row in read(local):
        pred, true = display_bins(row['prediction_path']), display_bins(row['observed_path'])
        assert len(pred) == len(true) == 2001
        r = float(np.corrcoef(pred, true)[0, 1])
        assert abs(r-float(row['window_r'])) < 2e-8
        result['local_correlations'].append({'assay': row['assay'], 'target_index': int(row['target_index']), 'r': r})
        for name in ['prediction_path', 'observed_path']:
            if row[name] not in result['input_hashes']:
                result['input_hashes'][row[name]] = digest(row[name])
    result['limits'] = 'Saved counts/BED sets, actual SVG coordinates and local BigWig extraction; no inference or full global bin reranking. Differences confound checkpoint, selection and population.'
    output.write_text(json.dumps(result, indent=2)+'\n')
    print('PASS: 48 lineage count formulas, 24 held-out BED intersections, 24 SVG points, 7 local correlations')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    audit(parser.parse_args().output)
