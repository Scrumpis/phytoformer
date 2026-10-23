#!/usr/bin/env python3
"""Track influence and fixed-pair genomic-window sensitivity, no fitted model."""
from pathlib import Path
import argparse,json
import numpy as np
import pandas as pd
from analysis import ZERO, DONORS, ROOT, matrix_from_pairs, class_maxima, sha

def moment_r(n,sx,sy,sxx,syy,sxy):
    den=np.sqrt(np.maximum(0,sxx-sx*sx/n)*np.maximum(0,syy-sy*sy/n))
    return np.divide(sxy-sx*sy/n,den,out=np.full_like(den,np.nan),where=den>0)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
    h=pd.read_csv(a.source/'human_annotations.tsv',sep='\t');p=pd.read_csv(a.source/'plant_annotations.tsv',sep='\t')
    obs=matrix_from_pairs(pd.read_csv(ROOT/'manuscript/figure1_canonical_20261004/source_data/fig1_pairwise_metrics.tsv',sep='\t'),5313,176)
    null=matrix_from_pairs(pd.read_csv(ROOT/'manuscript/figure1_canonical_20261004/source_data/fig1_shuffled_pairwise_metrics.tsv',sep='\t'),5313,176)
    inf=pd.read_csv(a.source/'individual_donor_influence.tsv',sep='\t');remove=inf.head(5)['index'].to_numpy()
    groups={c:np.flatnonzero(h['class'].eq(c)) for c in DONORS};reduced={c:ix[~np.isin(ix,remove)] for c,ix in groups.items()}
    om=class_maxima(obs,groups);nm=class_maxima(null,groups);rm=class_maxima(obs,reduced);rn=class_maxima(null,reduced)
    rows=[]
    for pc in p['class'].unique():
        ix=p['class'].eq(pc).to_numpy()
        for k,c in enumerate(DONORS):rows.append(dict(plant_class=pc,human_class=c,observed_median=np.median(om[ix,k]),removed5_observed_median=np.median(rm[ix,k]),paired_delta_median=np.median((om-nm)[ix,k]),removed5_paired_delta_median=np.median((rm-rn)[ix,k]),remaining_human_outputs=len(reduced[c])))
    pd.DataFrame(rows).to_csv(a.out/'remove_five_influential_outputs.tsv',sep='\t',index=False)
    # Fine recipient marks provide a sensitivity view without assuming every
    # track is an independent biological replicate.
    rows=[]
    for mark in p.exact_target.unique():
        ix=p.exact_target.eq(mark).to_numpy()
        for k,c in enumerate(DONORS):rows.append(dict(plant_mark=mark,n=int(sum(ix)),human_class=c,observed_median=np.median(om[ix,k]),paired_delta_median=np.median((om-nm)[ix,k])))
    pd.DataFrame(rows).to_csv(a.out/'fine_plant_mark_sensitivity.tsv',sep='\t',index=False)
    pred=np.load(ZERO/'human_test_predictions.float32.npy',mmap_mode='r')
    manifest=json.loads((ROOT/'manuscript/figure1_canonical_20261004/source_data/figure1_source_manifest.json').read_text())
    with np.load(manifest['canonical_dataset_files']['canonical_target_archive']['path']) as z:tar=z['targets']
    rows=[];summ=[]
    for hc,pc in [('H2A.Z','Repressive histone'),('Accessibility','H2A.Z'),('Active histone','Accessibility'),('Chromatin regulators','Active histone')]:
        jj=np.flatnonzero(p['class'].eq(pc));ii=groups[hc][obs[groups[hc]][:,jj].argmax(0)]
        x=pred[:,:,ii].astype(float);y=tar[:,:,jj].astype(float)
        sx=x.sum(1);sy=y.sum(1);sxx=(x*x).sum(1);syy=(y*y).sum(1);sxy=(x*y).sum(1)
        within=moment_r(896,sx,sy,sxx,syy,sxy)
        loo=moment_r(45*896,sx.sum(0)-sx,sy.sum(0)-sy,sxx.sum(0)-sxx,syy.sum(0)-syy,sxy.sum(0)-sxy)
        pooled=moment_r(46*896,sx.sum(0),sy.sum(0),sxx.sum(0),syy.sum(0),sxy.sum(0))
        assert np.allclose(pooled,obs[ii,jj],rtol=0,atol=5e-12)
        for t,j in enumerate(jj):rows.append(dict(human_class=hc,plant_class=pc,plant_index=int(j),human_index=int(ii[t]),pooled_r=pooled[t],loo_min_r=np.nanmin(loo[:,t]),loo_max_r=np.nanmax(loo[:,t]),finite_within_window_correlations=int(np.isfinite(within[:,t]).sum()),positive_window_fraction=np.mean(within[np.isfinite(within[:,t]),t]>0),median_within_window_r=np.nanmedian(within[:,t])))
        summ.append(dict(human_class=hc,plant_class=pc,targets=len(jj),pooled_median_r=np.median(pooled),min_leave_one_window_out_median_r=np.min(np.median(loo,axis=1)),max_leave_one_window_out_median_r=np.max(np.median(loo,axis=1)),median_target_positive_window_fraction=np.nanmedian([r['positive_window_fraction'] for r in rows if r['human_class']==hc and r['plant_class']==pc]),note='Global class-specific winners held fixed; descriptive leave-one-window-out sensitivity, not independent test or reselection-adjusted CI'))
    pd.DataFrame(rows).to_csv(a.out/'window_sensitivity_per_target.tsv',sep='\t',index=False)
    pd.DataFrame(summ).to_csv(a.out/'window_sensitivity_summary.tsv',sep='\t',index=False)
    (a.out/'provenance.json').write_text(json.dumps({'source':str(a.source.resolve()),'removed_human_indices':remove.tolist(),'script_sha256':sha(Path(__file__)),'nulls':1,'genomic_sampling_unit':'one entire 114688-bp output window','winner_selection':'fixed pooled observed class-specific winner; no reselection or fitted classifier'},indent=2)+'\n')
    print(pd.DataFrame(summ).to_string(index=False))

if __name__=='__main__':main()
