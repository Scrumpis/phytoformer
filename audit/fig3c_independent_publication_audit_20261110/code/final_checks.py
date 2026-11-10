"""Final completeness, numerical, source-preservation and narrow regression checks."""
from reconstruct import *
import pandas as pd
import ast

def main():
    numerical=json.loads((H/'verification/NUMERICAL_CHECK.json').read_text())
    assert numerical['displayed_verification_rows']==21 and not numerical['failed']
    assert numerical['independent_channel_AP_comparisons']==294 and numerical['max_channel_AP_difference']<1e-12
    assert numerical['independent_interval_comparisons']==294 and numerical['interval_count_differences']==0
    assert numerical['max_interval_precision_difference']==numerical['max_interval_recall_difference']==0
    for p in ['FIXTURES','PROVENANCE_CHECK','SERIALIZED_SOURCE_CHECK','ARTWORK']:
        assert json.loads((H/f'verification/{p}.json').read_text())['status']=='PASS'
    # Verify reciprocal metrics and raw cutoffs as well as previously checked any-overlap counts.
    iv=pd.read_csv(H/'results/CHANNEL_INTERVALS.tsv',sep='\t')
    old=pd.read_csv(R/'audit/fig3c_peak_precision_recall_20261108/results/PEAK_METRICS_BY_TRACK.tsv',sep='\t')
    old=old[(old.reference=='mapq30_controlled_cores')&(old.overlap_rule=='reciprocal50')]
    c=iv.merge(old,left_on=['mark','channel','threshold_pct'],right_on=['mark','channel_index','threshold_pct'])
    assert len(c)==294
    for new,prior in [('precision_reciprocal50','precision'),('recall_reciprocal50','recall')]:
        np.testing.assert_allclose(c[new],c[prior+'_y'],rtol=0,atol=1e-12)
    thresholds=pd.read_csv(R/'audit/fig3c_peak_precision_recall_20261108/results/PREDICTION_THRESHOLDS.tsv',sep='\t')
    t=iv.merge(thresholds,left_on=['mark','channel','threshold_pct'],right_on=['mark','channel_index','threshold_pct'],suffixes=('_new','_old'))
    assert len(t)==294
    np.testing.assert_array_equal(t.selected_bins_new,t.selected_bins_old)
    np.testing.assert_array_equal(t.boundary_tied_bins_new,t.boundary_tied_bins_old)
    np.testing.assert_allclose(t.raw_cutoff,t.min_selected_signal,rtol=0,atol=1e-12)
    gr=pd.read_csv(H/'GROUP_LEVEL_RESULTS.tsv',sep='\t')
    assert len(gr)==516 and set(gr.task)=={'region_AP','genomewide_intervals'}
    # No accidental removal of the weak source groups.
    assert gr[(gr.task=='region_AP')&(gr.scoring=='model_mean')].groupby('mark').size().to_dict()=={'H3K27me3':28,'H3K4me3':15}
    for p in H.glob('code/*.py'):ast.parse(p.read_text(),filename=str(p))
    mandatory=['REPORT.md','PROVENANCE.md','METRIC_VERIFICATION.tsv','GROUP_LEVEL_RESULTS.tsv','METHODS_RECONSTRUCTION.md','MANUSCRIPT_TEXT.md','ISSUES_AND_DECISIONS.md','README.md','COMMANDS.md']
    assert all((H/p).stat().st_size for p in mandatory)
    sealrows=[]
    for folder in [R/'audit'/s for s in ['fig3c_lollipop_redesign_20261110','fig3c_annotation_final_scientific_audit_20261109','fig3c_annotation_aware_evaluation_20261109','fig3c_genomewide_metadata_matched_20261108','fig3c_peak_precision_recall_20261108','fig3c_tss_window_repeat_assessment_20261108']]+[R/'manuscript/figure3_candidate_v22']:
        n=0;fail=[]
        for l in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=l.split('  ',1);p=folder/name;digest=hashlib.sha256(p.read_bytes()).hexdigest()
            if digest!=expected:fail.append(name)
            n+=1
        sealrows.append(dict(folder=str(folder),files=n,mismatches=fail,status='PASS' if not fail else 'FAIL'))
        print('Protected seal',folder.name,n,'mismatches',len(fail),flush=True)
    dump('verification/PRESERVATION.json',dict(packages=sealrows));assert all(x['status']=='PASS' for x in sealrows)
    dump('verification/FINAL_CHECK.json',dict(status='PASS',displayed_checks=21,channel_AP=294,interval_any=294,interval_reciprocal50=294,
        raw_thresholds_and_counts=294,combined_group_rows=516,protected_packages=len(sealrows),protected_files=sum(x['files'] for x in sealrows),
        numerical_tolerance=1e-12,integer_counts_exact=True,source_inference_reads_not_reexecuted=True))
    print('Final checks PASS')

if __name__=='__main__':main()
