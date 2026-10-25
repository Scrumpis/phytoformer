"""Read-only pre-calculation audit; write evidence only into this new package."""
from pathlib import Path
import csv
import hashlib
import json
import math
import subprocess
import xml.etree.ElementTree as ET

import numpy as np

OUT = Path(__file__).resolve().parents[1]
REPO = OUT.parents[1]
CAN = Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
OLD = CAN.parent / 'figure3_canonical_targets_20260831/retrieval'
TICKS = [0.1, 0.2, 0.5, 1, 2, 4, 8, 16, 32]
MARKS = ['H3K4me3', 'H3K27me3']

def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def read(path):
    with Path(path).open() as f:
        return list(csv.DictReader(f, delimiter='\t'))

def write(path, rows):
    with Path(path).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t')
        w.writeheader()
        w.writerows(rows)

def main():
    evidence = OUT / 'audit'
    evidence.mkdir(exist_ok=False)
    manifest = json.loads((REPO/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    panel = manifest['panels']['3c']
    (evidence/'manifest_panel3c.json').write_text(json.dumps(panel, indent=2)+'\n')
    protected = {}
    def bind(path, expected=None):
        path = Path(path).resolve()
        digest = sha(path)
        if expected:
            assert digest == expected, path
        protected[str(path)] = digest
    for record in panel['input_results']:
        bind(record['path'], record['sha256'])
    selection = read(CAN/'channel_selection_validation.tsv')
    expected_hashes = {v['path']: v['sha256'] for v in panel['prediction_bigwigs'] + panel['dataset']['observed_bigwigs']}
    for row in selection:
        for key in ['prediction_path', 'target_path']:
            bind(row[key], expected_hashes[row[key]])
    for directory in [CAN/'retrieval_test', REPO/'manuscript/figure3_candidate_v16']:
        for path in directory.rglob('*'):
            if path.is_file():
                bind(path)
    for path in ['annotation/regulatory_retrieval_metrics.py', 'revalidation/run_retrieval_threshold_grid.py', 'revalidation/select_fig3c_channels.py', 'plots/fig3c_threshold_recovery.R', 'plots/assemble_fig3_vector.R', 'plots/fig1_theme.R', 'CANONICAL_SCIENTIFIC_MANIFEST.json']:
        bind(REPO/path)
    for path in (CAN/'provenance').glob('*'):
        if path.is_file():
            bind(path)
    existing, comparison, completeness, residuals = [], [], [], {}
    svg = ET.parse(REPO/'manuscript/figure3_candidate_v16/inputs/current_Fig3.svg')
    for mark, color in zip(MARKS, ['#2E8B57', '#7B3294']):
        rows = []
        for path in (CAN/'retrieval_test').glob(mark+'_*summary.tsv'):
            row = read(path)[0]
            row.update(chromatin_mark=mark, data_source=str(path))
            rows.append(row)
            old = OLD/path.name.replace('_test_', '_genome_')
            bind(old)
            historic = read(old)[0]
            comparison.append(dict(chromatin_mark=mark, threshold_pct=row['peak_top_percent'], current_fold=row['fold_enrichment_over_random'], historical_fold=historic['fold_enrichment_over_random'], current_source=str(path), historical_source=str(old), current_prediction=row['pred_bw'], historical_prediction=historic['pred_bw'], current_n=row['n_bins_total'], historical_n=historic['n_bins_total']))
            n, nt, npred, k = (int(row[c]) for c in ['n_bins_total', 'n_true_peak_bins', 'n_predicted_peak_bins', 'n_overlap_bins'])
            assert math.isclose(k*n/(nt*npred), float(row['fold_enrichment_over_random']), abs_tol=1e-12)
        rows.sort(key=lambda r: float(r['peak_top_percent']))
        existing.extend(rows)
        percents = [float(r['peak_top_percent']) for r in rows]
        curves = [el for el in svg.iter() if el.tag.endswith('}polyline') and color in el.get('style', '') and len(el.get('points', '').split()) == len(rows)]
        assert len(curves) == 1
        xy = np.array([[float(x) for x in pair.split(',')] for pair in curves[0].get('points').split()])
        residual = []
        for v, axis in [(np.log2(percents), 0), (np.array([float(r['fold_enrichment_over_random']) for r in rows]), 1)]:
            coef = np.polyfit(v, xy[:, axis], 1)
            residual.append(float(np.max(np.abs(np.polyval(coef, v)-xy[:, axis]))))
        assert max(residual) < 0.01
        residuals[mark] = residual
        for q in TICKS:
            completeness.append(dict(chromatin_mark=mark, threshold_pct=q, before='computed' if q in percents else 'missing', before_display='measured_vertex' if q in percents else ('line_segment_only' if q < max(percents) else 'beyond_curve_endpoint')))
    write(evidence/'existing_results.tsv', existing)
    write(evidence/'lineage_comparison.tsv', comparison)
    write(evidence/'completeness_before.tsv', completeness)
    (evidence/'protected_sha256.json').write_text(json.dumps(protected, indent=2)+'\n')
    (evidence/'audit_validation.json').write_text(json.dumps(dict(branch=subprocess.check_output(['git','branch','--show-current'],cwd=REPO,text=True).strip(), commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip(), protected_files=len(protected), svg_residual_pt=residuals, existing_rows=len(existing), missing_rows=sum(r['before']=='missing' for r in completeness), authoritative_lineage='September4v2, accepted scientific manifest; v16 artwork'),indent=2)+'\n')
    print(json.dumps(dict(existing=len(existing), missing=sum(r['before']=='missing' for r in completeness), residuals=residuals)))

if __name__ == '__main__':
    main()
