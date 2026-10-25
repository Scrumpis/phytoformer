"""Complete only absent Figure 3c thresholds using the unchanged retrieval functions."""
import json
import os
from pathlib import Path
import platform
import sys
import time

import numpy as np
import pandas as pd
import pyBigWig
import sklearn

from audit import OUT, REPO, CAN, TICKS, MARKS, read, write, sha
sys.path.insert(0, str(REPO))
from annotation import regulatory_retrieval_metrics as retrieval
from revalidation import run_retrieval_threshold_grid as grid
from revalidation.select_fig3c_channels import select

def independent_counts(df, q):
    """Count sets independently, retaining ties and the empirical-set denominator."""
    masks = []
    for col in ['true_scaled', 'pred_scaled']:
        v = np.asarray(df[col], dtype=np.float64)
        assert np.isfinite(v).all()
        masks.append(v >= np.quantile(v, 1-q, method='linear'))
    true, pred = masks
    n, nt, npred, k = len(df), int(true.sum()), int(pred.sum()), int((true & pred).sum())
    expected = nt*npred/n
    return (n, nt, npred, k, expected, k/expected), masks

def bed_set(path):
    return {tuple(line.split()[:3]) for line in Path(path).read_text().splitlines()}

def check_splits():
    dataset = CAN.parent/'figure3_target_preprocessing_20260831/canonical_dataset/sequences.bed'
    rows = [line.split() for line in dataset.read_text().splitlines()]
    assert {s: sum(r[3] == s for r in rows) for s in ['train','valid','test']} == {'train':761,'valid':92,'test':95}
    for label, name in [('test','test'), ('valid','validation')]:
        actual = {tuple(r[:3]) for r in rows if r[3] == label}
        assert actual == bed_set(CAN/f'partitions/{name}_windows.bed')
    # Dataset BED contains target regions; extend each flank by 40,960 bp.
    full = sorted((c, int(s)-40960, int(e)+40960, split) for c,s,e,split in rows)
    assert all(e-s == 196608 for c,s,e,split in full)
    assert all(a[0] != b[0] or a[2] <= b[1] for a,b in zip(full,full[1:]))
    return dict(full_context_overlap_count=0, train=761, valid=92, test=95)

def main():
    started = time.time()
    protected = json.loads((OUT/'audit/protected_sha256.json').read_text())
    for p, digest in protected.items():
        assert sha(p) == digest, p
    output = OUT/'results'
    output.mkdir(exist_ok=False)
    (output/'missing_thresholds').mkdir()
    (output/'cache').mkdir()
    job = os.environ.get('SLURM_JOB_ID')
    assert job, 'Run the real-data computation in the authorized short Slurm job.'
    selected = select(pd.read_csv(CAN/'evaluation_validation/pairwise_metrics.csv'))
    recorded_selection = read(CAN/'channel_selection_validation.tsv')
    assert selected.prediction_index.tolist() == [42,81]
    for new, old in zip(selected.to_dict('records'), recorded_selection):
        assert new['prediction_identifier'] == old['prediction_identifier']
        assert new['target_identifier'] == old['target_identifier']
    validation = dict(splits=check_splits(), job_id=job, python=sys.version, executable=sys.executable, host=platform.node(), versions=dict(numpy=np.__version__,pandas=pd.__version__,pyBigWig=pyBigWig.__version__,sklearn=sklearn.__version__), marks={})
    unified, reproduced = [], []
    for selection in recorded_selection:
        mark = selection['mark']
        print('Loading saved BigWigs:', mark, flush=True)
        pred_path, true_path = selection['prediction_path'], selection['target_path']
        with pyBigWig.open(pred_path) as p, pyBigWig.open(true_path) as t:
            ps, ts = p.chroms(), t.chroms()
            shared = {c:min(ps[c],ts[c]) for c in ps if c in ts}
        bed = CAN/'partitions/test_windows.bed'
        intervals = retrieval.read_bed_intervals(bed, shared)
        assert len(intervals) == 95
        assert set(intervals) == {(c,int(s),int(e)) for c,s,e in bed_set(bed)}
        df = retrieval.load_bins(pred_path, true_path, intervals, 128)
        assert len(df) == 85120 and not df.duplicated(['chrom','start','end']).any()
        # Independent extraction in whole-window blocks checks bin origins, order,
        # missing-as-zero policy and absence of dropped nonfinite bins.
        missing = {}
        for name, path in [('pred',pred_path), ('true',true_path)]:
            arrays, all_nan, partial_nan, inf = [], 0, 0, 0
            with pyBigWig.open(path) as bw:
                for chrom,start,end in intervals:
                    a = np.asarray(bw.values(chrom,start,end,numpy=True),dtype=np.float64).reshape(-1,128)
                    counts = (~np.isnan(a)).sum(axis=1)
                    all_nan += int((counts==0).sum())
                    partial_nan += int(((counts>0)&(counts<128)).sum())
                    inf += int(np.isinf(a).sum())
                    arrays.append(np.divide(np.nansum(a,axis=1),counts,out=np.zeros(len(a)),where=counts>0))
            np.testing.assert_array_equal(np.concatenate(arrays),df[name].to_numpy())
            assert inf == 0
            missing[name] = dict(all_nan_bins_mapped_to_zero=all_nan, partially_missing_bins=partial_nan, infinite_bases=inf)
        df = retrieval.add_scaled_columns(df,'rank')
        cache = output/'cache'/f'{mark}_test_ranked_bins.tsv.gz'
        df.to_csv(cache,sep='\t',index=False,float_format='%.17g')
        np.savez_compressed(output/'cache'/f'{mark}_test_ranked_arrays.npz', pred=df.pred.to_numpy(), true=df.true.to_numpy(), pred_scaled=df.pred_scaled.to_numpy(), true_scaled=df.true_scaled.to_numpy(), start=df.start.to_numpy(), end=df.end.to_numpy(), chrom=df.chrom.to_numpy(dtype=str))
        previous = {float(r['peak_top_percent']):(p,r) for p in (CAN/'retrieval_test').glob(mark+'_*summary.tsv') for r in read(p)}
        missing_q = sorted(set(TICKS)-set(previous))
        assert missing_q == [0.2,4,8,16,32]
        metadata = dict(region_mode='bed',region_bed=str(bed),region_label='test',bin_size=128,scale='rank',pred_bw=pred_path,true_bw=true_path)
        max_error = 0.0
        for pct in sorted(set(previous)|set(TICKS)):
            counts, masks = independent_counts(df,pct/100)
            n,nt,npred,k,expected,fold = counts
            if pct in previous:
                path, summary = previous[pct]
                _, fresh, _, _ = retrieval.compute_peak_metrics(df,pct/100)
                for key,value in fresh.items():
                    old = float(summary[key])
                    np.testing.assert_allclose(value,old,rtol=1e-10,atol=1e-12,equal_nan=True,err_msg=f'{mark}/{pct}/{key}')
                max_error=max(max_error,abs(fold-float(summary['fold_enrichment_over_random'])))
                prefix = str(path).removesuffix('.summary.tsv')
                status, source_job = 'existing_reproduced', 'historical_not_recorded'
                reproduced.append(dict(chromatin_mark=mark,threshold_pct=pct,old_fold=summary['fold_enrichment_over_random'],recomputed_fold=fold,absolute_difference=abs(fold-float(summary['fold_enrichment_over_random'])),all_summary_metrics='PASS',job_id=job))
            else:
                prefix = grid.output_prefix(output/'missing_thresholds',mark,format(pct,'g'),'test')
                grid.write_threshold(df,prefix,pct/100,metadata,True)
                path = Path(f'{prefix}.summary.tsv')
                summary = read(path)[0]
                status, source_job = 'new_computed', job
            true_mask,pred_mask=masks
            for suffix,mask in [('true_peak_bins',true_mask),('predicted_peak_bins',pred_mask),('overlapping_peak_bins',true_mask&pred_mask)]:
                actual = {tuple(map(str,row)) for row in df.loc[mask,['chrom','start','end']].itertuples(index=False,name=None)}
                assert actual == bed_set(f'{prefix}.{suffix}.bed'), (mark,pct,suffix)
            assert (n,nt,npred,k) == tuple(int(summary[key]) for key in ['n_bins_total','n_true_peak_bins','n_predicted_peak_bins','n_overlap_bins'])
            np.testing.assert_allclose(fold,float(summary['fold_enrichment_over_random']),rtol=1e-12,atol=1e-12)
            unified.append(dict(chromatin_mark=mark,threshold_pct=pct,enrichment_fold=float(summary['fold_enrichment_over_random']),data_source=str(path),computation_status=status,job_id=source_job,validation_job_id=job,labeled_tick=pct in TICKS,n_bins_total=n,n_true_peak_bins=nt,n_predicted_peak_bins=npred,n_overlap_bins=k,expected_overlap_random=expected,prediction_index=selection['prediction_index'],prediction_path=pred_path,observed_path=true_path,region_bed=str(bed),bin_size_bp=128,normalization='average percentile ranks; linear quantile cutoff; inclusive ties',background='n_true*n_pred/N within 95 test windows',replicate_aggregation='one selected prediction channel; precomputed replicate-average observed track; pooled test bins',missing_policy='all-NaN base bins become zero; finite pairs retained',data_source_sha256=sha(path)))
            print(mark,pct,'fold=',fold,status,flush=True)
        validation['marks'][mark]=dict(n_bins=len(df),n_windows=len(intervals),scaffolds=sorted(df.chrom.unique()),missing=missing,previous_reproduced=len(previous),new_thresholds=missing_q,maximum_previous_fold_difference=max_error,all_peak_bed_sets_match=True)
    write(output/'enrichment_all_thresholds.tsv',unified)
    write(output/'enrichment_labeled_ticks.tsv',[r for r in unified if r['labeled_tick']])
    write(output/'existing_result_reproduction.tsv',reproduced)
    before=read(OUT/'audit/completeness_before.tsv')
    for row in before:
        row.update(after='computed',after_display='measured_point_and_line_vertex')
    write(output/'completeness_before_after.tsv',before)
    for p,digest in protected.items():
        assert sha(p)==digest,p
    validation.update(protected_inputs_unchanged=len(protected),elapsed_seconds=time.time()-started,status='PASS')
    (output/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
    print('PASS: 24 previous results reproduced; 10 new results computed; 18 labeled ticks complete.',flush=True)

if __name__ == '__main__':
    main()
