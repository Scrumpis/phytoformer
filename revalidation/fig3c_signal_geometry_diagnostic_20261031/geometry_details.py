#!/usr/bin/env python3
"""Overlap-edge accounting and paired uncertainty for the unchanged binary promoter baseline."""
import numpy as np
import audit as u
import metrics
e=u.e;a=u.a;P=u.P;OLD=u.OLD

def main():
    run=P/'run';ref=a.bed(OLD/'run/beds/reference_cores.bed');edges=[];summary=[];failures=[]
    for tag in ['q01','q05','q10']:
        pred=a.bed(OLD/f'run/beds/phytoformer_ch11_{tag}.bed');adj=a.graph(pred,ref)
        for i,js in enumerate(adj):
            for j in js:
                p,r=pred[i],ref[j];ov=a.ov(p,r)
                edges.append(dict(budget=tag,pred_index=i,ref_index=j,chrom=p.ch,pred_start=p.s,pred_end=p.e,
                                  ref_start=r.s,ref_end=r.e,pred_width=p.width,ref_width=r.width,overlap_bp=ov,
                                  predicted_fraction=ov/p.width,reference_fraction=ov/r.width,
                                  reciprocal50=ov>=.5*p.width and ov>=.5*r.width))
        for group,pp in [('all',pred),('overlaps_reference',[p for p,js in zip(pred,adj) if js]),('no_reference_overlap',[p for p,js in zip(pred,adj) if not js])]:
            summary.append(dict(budget=tag,group=group,n=len(pp),selected_bp=e.bp(pp),**e.width_stats(pp)))
        ee=[r for r in edges if r['budget']==tag]
        hit=sum(bool(js) for js in adj);recovered=len({j for js in adj for j in js})
        failures.append(dict(budget=tag,positive_overlap_edges=len(ee),reciprocal50_edges=sum(r['reciprocal50'] for r in ee),
                             edges_fully_inside_reference=sum(r['predicted_fraction']==1 for r in ee),
                             edges_fully_inside_reference_but_less_than_half_reference=sum(r['predicted_fraction']==1 and r['reference_fraction']<.5 for r in ee),
                             unrestricted_prediction_precision=hit/len(pred),unrestricted_reference_recall=recovered/len(ref),
                             references_missed_even_with_unrestricted_matching=len(ref)-recovered))
    e.table(run/'overlap_edges.tsv',edges);e.table(run/'widths_by_reference_overlap.tsv',summary)
    e.table(run/'geometry_failure_summary.tsv',failures)
    d=np.load(run/'bins.npz');clusters,ci=np.unique(d['chrom'],return_inverse=True);g=len(clusters)
    bootstrap=np.random.default_rng(20261031).multinomial(g,[1/g]*g,size=1000)
    p=np.column_stack([np.bincount(ci,weights=d['promoter500_positive_bp'],minlength=g),np.bincount(ci,weights=d['positive_bp']-d['promoter500_positive_bp'],minlength=g)])
    n=np.column_stack([np.bincount(ci,weights=d['promoter500_bp']-d['promoter500_positive_bp'],minlength=g),np.bincount(ci,weights=d['total_bp']-d['positive_bp']-(d['promoter500_bp']-d['promoter500_positive_bp']),minlength=g)])
    point=metrics.from_counts(p.sum(0),n.sum(0));boot=[]
    for counts in bootstrap:
        z=metrics.from_counts(counts@p,counts@n);boot.append([z['auroc'],z['ap']])
    boot=np.array(boot);model,mb,_=metrics.summarize(d['prediction'],d['positive_bp'],d['total_bp'],d['chrom'],bootstrap)
    rows=[]
    for k,name in enumerate(['auroc','ap']):
        lo,hi=np.nanquantile(boot[:,k],[.025,.975]);dl,dh=np.nanquantile(mb[:,k]-boot[:,k],[.025,.975])
        rows.append(dict(metric=name,promoter_binary=point[name],promoter_lo=lo,promoter_hi=hi,model=model[name],model_minus_promoter=model[name]-point[name],difference_lo=dl,difference_hi=dh))
    e.table(run/'paired_binary_promoter_comparison.tsv',rows)
    print('PASS: fixed overlap-edge accounting and paired binary-promoter uncertainty complete')

if __name__=='__main__':main()
