"""Audit frozen tables and the annotation-only profile; no new performance analysis."""
from pathlib import Path
import csv,json,hashlib,shutil
from collections import defaultdict
import numpy as np

H=Path(__file__).resolve().parents[1];R=H.parents[1]
AP=R/'audit/fig3c_annotation_final_scientific_audit_20261109'
AN=R/'audit/fig3c_annotation_aware_evaluation_20261109'
GW=R/'audit/fig3c_peak_precision_recall_20261108'
PRE=R/'audit/fig3c_tss_window_repeat_assessment_20261108'
MARKS=['H3K4me3','H3K27me3'];PRIMARY={'H3K4me3':'tss_pm2kb','H3K27me3':'gene_body'};STRIDE=10**9

def read(p):
    with Path(p).open() as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def table(p,rows):
    with Path(p).open('w') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)),delimiter='\t');w.writeheader();w.writerows(rows)
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def seal(p):
    n=0
    for l in (p/'SHA256SUMS').read_text().splitlines():
        h,name=l.split('  ',1);assert sha(p/name)==h,(p,name);n+=1
    return dict(path=str(p),entries=n,sha256=sha(p/'SHA256SUMS'))

def main():
    out=H/'source_data';assert not (out/'PLOT_DATA.tsv').exists()
    protected=[seal(p) for p in [AP,AN,GW,PRE,R/'manuscript/figure3c_annotation_AP_final_candidate_20261109']]
    sources=[]
    def record(p,role):sources.append(dict(path=str(p),role=role,sha256=sha(p),bytes=p.stat().st_size))
    copies=[(AP/'results/PRIMARY_SUMMARY.tsv','AP_PRIMARY_SUMMARY.tsv'),(AP/'results/PRIMARY_BY_GROUP.tsv','AP_PRIMARY_BY_GROUP.tsv'),
        (GW/'results/PRIMARY_THRESHOLD_SUMMARY.tsv','INTERVAL_PRIMARY_THRESHOLDS.tsv'),(GW/'results/PEAK_METRICS_BY_STUDY_GROUP.tsv','INTERVAL_BY_STUDY_GROUP.tsv'),
        (GW/'results/SHIFT_BASELINE_SUMMARY.tsv','INTERVAL_SHIFT_SUMMARY.tsv'),(AN/'inputs/REGION_INVENTORY.tsv','REGION_INVENTORY.tsv'),
        (AN/'results/GENE_COMPARISON.tsv','REGION_SENSITIVITY.tsv'),(GW/'results/PREDICTION_THRESHOLDS.tsv','PREDICTION_THRESHOLDS.tsv'),
        (GW/'inputs/REFERENCE_INVENTORY.tsv','REFERENCE_INVENTORY.tsv')]
    for p,name in copies:shutil.copy2(p,out/name);record(p,'frozen results or evaluation inventory')
    # Rebuild nearest-ANY-TSS positional scores without opening model values or ChIP labels.
    genes=read(AN/'inputs/GENE_UNITS.tsv');coords=np.load(AN/'inputs/coords.npy');regions=np.load(AN/'inputs/regions/tss_pm2kb.npy')
    tss=np.array(sorted({int(g['chrom'].split('_')[1])*STRIDE+int(g['tss']) for g in genes}),dtype=np.int64)
    np.testing.assert_array_equal(tss,np.load(PRE/'inputs/tss.npy'))
    mids=coords+63.5;j=np.searchsorted(tss,mids)
    rebuilt=-np.minimum(abs(mids-tss[np.maximum(j-1,0)]),abs(mids-tss[np.minimum(j,len(tss)-1)]))
    np.testing.assert_array_equal(rebuilt,np.load(AN/'inputs/position_H3K4me3.npy'))
    cov=[];pmean=[];pmax=[];neighbors2=[];neighbors4=[];focal_covered=[]
    own=np.array([int(g['chrom'].split('_')[1])*STRIDE+int(g['tss']) for g in genes])
    for i,(s,e) in enumerate(regions):
        lo=np.searchsorted(coords,s-127);hi=np.searchsorted(coords,e);x=coords[lo:hi]
        w=np.minimum(x+128,e)-np.maximum(x,s);bp=int(w.sum());cov.append(bp)
        pmean.append(float(np.dot(rebuilt[lo:hi],w)/bp) if bp else None);pmax.append(float(rebuilt[lo:hi].max()) if bp else None)
        neighbors2.append(int(np.searchsorted(tss,own[i]+2000)-np.searchsorted(tss,own[i]-2000))-1)
        neighbors4.append(int(np.searchsorted(tss,own[i]+4000)-np.searchsorted(tss,own[i]-4000))-1)
        k=np.searchsorted(coords,own[i],side='right')-1;focal_covered.append(bool(k>=0 and own[i]<coords[k]+128))
    cov=np.array(cov);n2=np.array(neighbors2);n4=np.array(neighbors4);fc=np.array(focal_covered);eligible=cov>=128
    isolated=np.flatnonzero((cov==4000)&(n4==0));crowded=np.flatnonzero((cov==4000)&(n2>=3));partial=np.flatnonzero(eligible&(cov<4000)&~fc)
    assert len(isolated) and len(crowded) and len(partial)
    first=int(isolated[0]);phase=own[first]%128
    second=next(int(k) for k in isolated if own[k]%128!=phase)
    selected=[('isolated_full',first),('isolated_different_bin_phase',second),('neighbor_TSSs_full',int(crowded[0])),('partial_focal_TSS_unscored',int(partial[0]))]
    examples=[]
    for label,i in selected:
        examples.append(dict(case=label,gene_id=genes[i]['unit_id'],chrom=genes[i]['chrom'],strand=genes[i]['strand'],
            TSS_0based=int(own[i]%STRIDE),eligible_bp=int(cov[i]),other_TSS_within2kb=int(n2[i]),other_TSS_within4kb=int(n4[i]),
            focal_TSS_covered=bool(fc[i]),TSS_bin_phase=int(own[i]%128),position_mean=pmean[i],position_max=pmax[i]))
    table(out/'POSITIONAL_CONTROL_EXAMPLES.tsv',examples)
    x=np.arange(-2000,2000)+.5
    assert float((-abs(x)).mean())==-1000.
    assert float((-np.minimum(abs(x),abs(x-1000))).mean())==-687.5
    dump(H/'verification/POSITIONAL_CONTROL_AUDIT.json',dict(status='PASS',all_native_bin_profile_values_rebuilt=len(coords),
        model_or_experimental_values_used_to_construct_profile=False,eligible_promoter_units=int(eligible.sum()),
        full_4000bp_promoters=int((cov==4000).sum()),eligible_partial_promoters=int((eligible&(cov<4000)).sum()),
        fully_covered_isolated_no_other_TSS_4kb=len(isolated),fully_covered_at_least3_other_TSS_2kb=len(crowded),
        mean_profile_varies_with_nearest_any_TSS_geometry=True,max_profile_sensitive_to_bin_phase_and_coverage=True,
        synthetic_isolated_mean=-1000.,synthetic_neighbor_at1000bp_mean=-687.5,
        interpretation='Annotation-position/coverage control; not an invariant profile centered solely on each focal gene. No fitting or ChIP labels.'))
    for p in [AN/'inputs/GENE_UNITS.tsv',AN/'inputs/coords.npy',AN/'inputs/regions/tss_pm2kb.npy',AN/'inputs/position_H3K4me3.npy',PRE/'inputs/tss.npy',AN/'code/prepare.py',AN/'code/common.py']:
        record(p,'positional baseline construction input or implementation')
    primary=read(out/'AP_PRIMARY_SUMMARY.tsv');apgroups=read(out/'AP_PRIMARY_BY_GROUP.tsv')
    intsum=read(out/'INTERVAL_PRIMARY_THRESHOLDS.tsv');intgroups=read(out/'INTERVAL_BY_STUDY_GROUP.tsv')
    # Verify selected values against their original per-study aggregation, never pool tasks.
    plot=[]
    for mark in MARKS:
        for score in ['model_mean','model_max','position_mean','position_max','prevalence']:
            row=next(r for r in primary if r['mark']==mark and r['scoring']==score)
            gg=[g for g in apgroups if g['mark']==mark and g['scoring']==score]
            assert len(gg)==(15 if mark=='H3K4me3' else 28)
            assert abs(np.mean([float(g['AP']) for g in gg])-float(row['AP']))<1e-12
            plot.append(dict(task='region_AP',mark=mark,population=PRIMARY[mark],metric=score,value=float(row['AP']),
                genes=int(row['genes']),positives=int(row['positives']),groups=int(row['n_groups']),
                source_file=str(AP/'results/PRIMARY_SUMMARY.tsv'),source_selector=f'mark={mark};scoring={score}'))
        for rule in ['any','reciprocal50']:
            row=next(r for r in intsum if r['mark']==mark and float(r['threshold_pct'])==5 and r['overlap_rule']==rule)
            gg=[r for r in intgroups if r['mark']==mark and r['reference']=='mapq30_controlled_cores' and float(r['threshold_pct'])==5 and r['overlap_rule']==rule]
            assert len(gg)==(15 if mark=='H3K4me3' else 28)
            for metric in ['precision','recall']:
                value=float(row[metric+'_mean']);assert abs(np.mean([float(g[metric]) for g in gg])-value)<1e-12
                # Later masked evaluations must reproduce the genome-wide unfiltered rows.
                later=[r for r in read(AN/'results/INTERVAL_SUMMARY.tsv') if r['mark']==mark and r['region']=='all' and r['method']=='phytoformer' and r['overlap_rule']==rule and r['metric']==metric]
                assert len(later)==1 and abs(float(later[0]['mean'])-value)<1e-12
                plot.append(dict(task='genomewide_interval',mark=mark,population='172359936 eligible bp;scaffolds1-8',metric=metric+'_'+rule,
                    value=value,genes=None,positives=None,groups=len(gg),source_file=str(GW/'results/PRIMARY_THRESHOLD_SUMMARY.tsv'),
                    source_selector=f'mark={mark};threshold_pct=5;reference=mapq30_controlled_cores;rule={rule};metric={metric}'))
    table(out/'PLOT_DATA.tsv',plot)
    tables=[AP/'REPORT.md',AN/'REPORT.md',GW/'METHODS.md',GW/'REPORT.md',GW/'verification/FINAL_VALIDATION.json',
        R/'manuscript/figure3c_chromatin_recovery_draft_20261029/PROVENANCE.md',
        R/'manuscript/figure3c_chromatin_recovery_draft_20261029/source_data/summary.tsv',
        R/'revalidation/target_independent_h3k4me3_20261029/DECISION_REPORT.md',PRE/'REPORT.md',R/'plots/fig1_theme.R']
    for p in tables:record(p,'reviewed protocol/history or style authority')
    table(out/'SOURCE_PROVENANCE.tsv',sources)
    dump(H/'verification/PREPARATION.json',dict(status='PASS',protected=protected,plot_rows=len(plot),
        unchanged_scientific_evaluation=True,independently_verified_group_means=True,baseline_feature_audit_only=True))
    print('Frozen-source and baseline audit PASS; wrote plot-source table',len(plot),'rows',flush=True)

if __name__=='__main__':main()
