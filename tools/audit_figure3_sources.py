"""Recompute manuscript Figure3 summaries from recorded tables; never writes source artifacts."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter='\t' if path.suffix == '.tsv' else ','))


def audit(output):
    manifest = json.loads((ROOT/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    verified = []
    for panel in ['3a', '3b', '3c']:
        for record in manifest['panels'][panel]['input_results']:
            path = Path(record['path'])
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            assert actual == record['sha256'], str(path)
            verified.append({'panel': panel, 'path': str(path), 'sha256': actual})
    pairs = read(Path(manifest['panels']['3a']['input_results'][0]['path']))
    assert len(pairs) == 352
    assert len({(int(x['targ_idx']), int(x['pred_idx'])) for x in pairs}) == 352
    artwork = read(ROOT/'manuscript/figure3_candidate_v16/rows.tsv')
    byindex = {int(x['track_index']): x for x in artwork}
    groups = {}
    for row in pairs:
        target = 'H3K4me3' if int(row['targ_idx']) == 1 else 'H3K27me3'
        mark = row['pred_desc'].split(':')[1] if ':' in row['pred_desc'] else row['pred_desc']
        key = (target, mark)
        groups.setdefault(key, []).append(float(row['pearson']))
        assert abs(float(byindex[int(row['pred_idx'])][target+'_correlation'])-float(row['pearson'])) < 1e-12
        assert byindex[int(row['pred_idx'])]['track_ID'] == row['pred_identifier']
    aggregate = [{'observed_target': k[0], 'prediction_assay': k[1], 'n': len(v), 'median': statistics.median(v), 'maximum': max(v)} for k,v in sorted(groups.items())]
    alltargets = {}
    for t in [0, 1]:
        vals = [float(x['pearson']) for x in pairs if int(x['targ_idx']) == t]
        alltargets[str(t)] = {'n_outputs':len(vals), 'maximum':max(vals), 'outputs_over_0_5':sum(v>0.5 for v in vals)}
    local = read(Path(manifest['panels']['3b']['input_results'][0]['path']))
    retrieval = []
    for record in manifest['panels']['3c']['input_results']:
        path = Path(record['path'])
        if '_retrieval.summary.tsv' not in str(path): continue
        row = read(path)[0]
        n, nt, npred, overlap = [int(row[k]) for k in ['n_bins_total','n_true_peak_bins','n_predicted_peak_bins','n_overlap_bins']]
        expected = nt*npred/n
        fold = overlap/expected
        assert abs(fold-float(row['fold_enrichment_over_random'])) < 1e-10
        retrieval.append({'mark':path.name.split('_')[0], 'top_percent':float(row['peak_top_percent']), 'n_bins':n, 'n_true':nt, 'n_predicted':npred, 'overlap':overlap, 'count_based_fold':fold, 'nominal_quantile_fold':overlap/(npred*float(row['peak_quantile']))})
    output.write_text(json.dumps({'verified_input_tables':verified, 'global_source_rows':len(pairs), 'artwork_cells_verified':352, 'assay_summaries':aggregate, 'all_output_summaries':alltargets, 'local_window_table':local, 'retrieval_count_recalculation':sorted(retrieval,key=lambda x:(x['mark'],x['top_percent'])), 'note':'Saved-bin count/table consistency; no independent inference or raw BigWig metric re-extraction in this command'},indent=2)+'\n')
    print(f'PASS: {len(verified)} source identities; 352 artwork cells and 24 retrieval count calculations')


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    audit(ap.parse_args().output)
