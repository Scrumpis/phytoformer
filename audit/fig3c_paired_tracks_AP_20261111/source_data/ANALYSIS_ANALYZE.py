"""Single fixed-policy analysis: interval denominators, positional controls and genes."""
import gzip,csv
from scipy.stats import rankdata
from common import *

def weighted_corr(x,y,w):
    a=x-np.average(x,weights=w);b=y-np.average(y,weights=w)
    den=np.sqrt(np.dot(w,a*a)*np.dot(w,b*b))
    return float(np.dot(w,a*b)/den) if den else None

def main():
    assert json.loads((H/'inputs/PREPARATION.json').read_text())['policy_sha256']==sha(H/'POLICY.json')
    out=H/'results';out.mkdir(exist_ok=False);(out/'curves').mkdir();(out/'baseline_bins').mkdir()
    policy=json.loads((H/'POLICY.json').read_text());coords=np.load(H/'inputs/coords.npy');runs=np.load(H/'inputs/runs.npy')
    eligible=np.load(BIN/'inputs/eligible.npy');bins=np.c_[coords,coords+128]
    genes=read(H/'inputs/GENE_UNITS.tsv');masks={'all':runs}
    for p in (H/'inputs/masks').glob('*.npy'):masks[p.stem]=np.load(p)
    weights={n:covered(bins,m) for n,m in masks.items()};regions={p.stem:np.load(p) for p in (H/'inputs/regions').glob('*.npy')}
    regbp={n:covered(ar,runs) for n,ar in regions.items()}
    multiplicity=np.load(PRE/'covariates/multiplicity.npy');nonunique=multiplicity>1
    proxy=calls(coords,nonunique);tracks=[r for r in read(H/'inputs/TRACK_INVENTORY.tsv') if r['eligible']=='true']
    thresholds={(r['mark'],int(r['channel_index'])):r for r in read(GW/'results/PREDICTION_THRESHOLDS.tsv') if float(r['threshold_pct'])==5}
    intervalrows=[];binrows=[];generows=[];scaffoldrows=[];technical=[];composition=[];paired=[];curvegrid=[]
    scorefile=gzip.open(out/'GENE_SCORES.tsv.gz','wt');writer=None
    for m in MARKS:
        ref=np.load(GW/'inputs/references'/f'{m}.{PRIMARY}.npy');refmask=clipped(ref,runs);refbp=int(covered(ref,runs).sum())
        pos=np.load(H/'inputs'/f'position_{m}.npy');observed=np.load(BIN/'inputs'/f'observed_{m}.npy')[eligible]
        assert np.isfinite(observed).all()
        quality=np.load(PRE/'covariates'/f'{m}.read_start_counts.npy');qprefix=np.c_[np.zeros(4,dtype=np.uint64),np.cumsum(quality,axis=1,dtype=np.uint64)]
        qknown=quality[:3].sum(0)
        cached={};gene_cached={}
        for n in ['all']+policy['regions'][m]:
            w=weights[n];ix=np.flatnonzero(w);inside=w[ix];core=covered(bins,clipped(refmask,masks[n]))[ix];labels=2*core>=inside
            cached[n]=(ix,labels,rankdata(observed[ix]),rankdata(pos[ix]))
            known=float(np.dot(qknown,w/128));low=float(np.dot(quality[0],w/128))
            composition.append(dict(mark=m,region=n,eligible_bp=int(w.sum()),nonunique40mer_fraction=float(w[nonunique].sum()/w.sum()),
                MAPQ0_fraction_fractional_bin_proxy=low/known if known else None,
                known_MAPQ_fractional_starts_proxy=known,experimental_bin_prevalence=float(np.average(labels,weights=inside))))
            if n=='all':continue
            ar=regions[n];bp=regbp[n];keep=bp>=128
            y=covered(ar,refmask)>=128
            pmean,pmax,_=gene_summaries(coords,pos,ar,runs)
            gene_cached[n]=(keep,y,pmean,pmax)
        for tr in [r for r in tracks if r['histone_mark']==m]:
            ch=int(tr['channel_index']);group=tr['independent_group'];meta=dict(mark=m,channel_index=ch,independent_group=group)
            pred=bedread(GW/'results/predicted_beds'/f'{m}.ch{ch}.top5.bed')
            v=np.load(BIN/'inputs'/f'prediction_{ch}.npy')[eligible];assert np.isfinite(v).all()
            raw=float(thresholds[(m,ch)]['min_selected_signal'])
            np.testing.assert_array_equal(calls(coords,v>=raw),pred)
            pred_base_bp=int(np.diff(pred,axis=1).sum())
            parent_repeat=covered(pred,proxy)/np.diff(pred,axis=1).ravel()
            lo=np.searchsorted(coords,pred[:,0]);hi=np.searchsorted(coords,pred[:,1]);qc=qprefix[:,hi]-qprefix[:,lo]
            known=qc[:3].sum(0);q0=np.divide(qc[0],known,out=np.full(len(pred),np.nan),where=known>0)
            for n in ['all']+policy['regions'][m]:
                mask=masks[n];w=weights[n];ix,y,orank,prank=cached[n];ww=w[ix]
                retained_bp=int(covered(pred,mask).sum())
                bsel_local=budget_selection(pos[ix],ww,retained_bp,coords[ix]);bsel=np.zeros(len(coords),bool);bsel[ix]=bsel_local
                baseline=calls(coords,bsel);np.savez_compressed(out/'baseline_bins'/f'{m}.ch{ch}.{n}.npz',indices=np.flatnonzero(bsel))
                bymethod={}
                for method,p in [('phytoformer',pred),('position_only',baseline)]:
                    rows,flags=masked_stats(p,ref,mask);bymethod[method]=rows
                    for rr in rows:
                        intervalrows.append(dict(meta,region=n,method=method,reference=PRIMARY,threshold_pct=5,
                            raw_signal_cutoff=raw if method=='phytoformer' else None,
                            eligible_bp=int(w.sum()),eligible_sequence_retained_fraction=float(w.sum()/172359936),
                            genomewide_experimental_intervals=len(ref),genomewide_experimental_bp=refbp,
                            original_model_predicted_intervals=len(pred),original_model_predicted_bp=pred_base_bp,
                            predicted_parent_retention=rr['predicted_intervals']/len(pred) if method=='phytoformer' else None,
                            predicted_bp_retention=rr['predicted_bp']/pred_base_bp if method=='phytoformer' else None,
                            experimental_parent_retention=rr['experimental_intervals']/len(ref),experimental_bp_retention=rr['experimental_bp']/refbp,
                            global_experimental_recall=rr['recovered_experimental']/len(ref),global_experimental_bp_recall=rr['intersection_bp']/refbp,
                            coverage_budget_difference_bp=rr['predicted_bp']-retained_bp,**rr))
                    if method=='phytoformer':
                        ids,ph,_,_=flags['any'];rep=parent_repeat[ids];qq=q0[ids]
                        for cl,sel in [('all',np.ones(len(ids),bool)),('supported',ph),('unsupported',~ph),('proxy_clean',rep==0),('proxy_touch',rep>0)]:
                            defined=np.isfinite(qq[sel]);qv=qq[sel][defined]
                            technical.append(dict(meta,region=n,peak_class=cl,n_parents=int(sel.sum()),
                                precision=float(ph[sel].mean()) if sel.any() else None,
                                fraction_touching_nonunique40mer=float((rep[sel]>0).mean()) if sel.any() else None,
                                mean_parent_nonunique40mer_fraction=float(rep[sel].mean()) if sel.any() else None,
                                mean_parent_MAPQ0_fraction=float(qv.mean()) if len(qv) else None,
                                fraction_known_MAPQ=float(defined.mean()) if len(defined) else None))
                for a,b in zip(bymethod['phytoformer'],bymethod['position_only']):
                    paired.append(dict(meta,region=n,comparison='model_minus_position',overlap_rule=a['overlap_rule'],
                        **{k:a[k]-b[k] if a[k] is not None and b[k] is not None else None for k in ['precision','recall','bp_precision','bp_recall']},
                        global_recall_difference=(a['recovered_experimental']-b['recovered_experimental'])/len(ref)))
                for method,s in [('phytoformer',v),('position_only',pos)]:
                    ap,_,_,_=pr_curve(y,s[ix],ww)
                    unique=~nonunique[ix];uap,*_=pr_curve(y[unique],s[ix][unique],ww[unique])
                    rank=rankdata(s[ix]) if method=='phytoformer' else prank
                    binrows.append(dict(meta,region=n,method=method,eligible_bins=len(ix),eligible_bp=int(ww.sum()),
                        positive_prevalence=float(np.average(y,weights=ww)),average_precision=ap,unique40mer_average_precision=uap,
                        unique40mer_prevalence=float(np.average(y[unique],weights=ww[unique])),
                        signal_Pearson=weighted_corr(s[ix],observed[ix],ww),signal_Spearman=weighted_corr(rank,orank,ww)))
                if n=='all':continue
                ar=regions[n];keep,gy,gposmean,gposmax=gene_cached[n];bp=regbp[n]
                mean,maxv,_=gene_summaries(coords,v,ar,runs)
                top5bp=covered(ar,clipped(pred,mask));K=int(((top5bp>=128)&keep).sum())
                n_genes=int(keep.sum());gix=np.flatnonzero(keep);yy=gy[keep];curve_data={}
                scoremap={'model_mean':mean[keep],'model_max':maxv[keep],'position_mean':gposmean[keep],
                    'position_max':gposmax[keep],'annotation_length':np.log1p(bp[keep]),'prevalence':np.zeros(n_genes)}
                resultmap={}
                for scoring,score in scoremap.items():
                    ap,rec,prec,cut=pr_curve(yy,score);curve_data[scoring+'_recall']=rec;curve_data[scoring+'_precision']=prec;curve_data[scoring+'_threshold']=cut
                    precision_k,recall_k=expected_topk(yy,score,K)
                    coverage80=bp[keep]>=.8*np.diff(ar[keep],axis=1).ravel();ap80,*_=pr_curve(yy[coverage80],score[coverage80])
                    d=dict(meta,region=n,scoring=scoring,eligible_genes=n_genes,positive_genes=int(yy.sum()),
                        prevalence=float(yy.mean()),average_precision=ap,coverage80_average_precision=ap80,coverage80_genes=int(coverage80.sum()),
                        matched_positive_genes=K,precision_at_matched_K=precision_k,recall_at_matched_K=recall_k,
                        score_distinct_values=len(np.unique(score)))
                    generows.append(d);resultmap[scoring]=d
                    # Fixed recall grid summarizes full tie-aware PR curves; full curves remain in NPZ.
                    envelope=np.maximum.accumulate(prec[::-1])[::-1] if len(prec) else np.array([])
                    for rgrid in np.linspace(0,1,101):
                        j=np.searchsorted(rec,rgrid,side='left');pgrid=float(envelope[min(j,len(envelope)-1)]) if len(envelope) else None
                        curvegrid.append(dict(meta,region=n,scoring=scoring,recall_grid=float(rgrid),precision_envelope=pgrid))
                    if n==policy['primary'][m]:
                        for chrom in range(1,9):
                            sel=ar[keep,0]//STRIDE==chrom
                            if not sel.any():continue
                            sap,*_=pr_curve(yy[sel],score[sel])
                            scaffoldrows.append(dict(meta,region=n,scoring=scoring,scaffold=f'scaffold_{chrom}',eligible_genes=int(sel.sum()),
                                prevalence=float(yy[sel].mean()),average_precision=sap))
                np.savez_compressed(out/'curves'/f'{m}.ch{ch}.{n}.npz',**curve_data)
                for scoring in ['model_mean','model_max']:
                    for control in ['position_mean','position_max','annotation_length','prevalence']:
                        a=resultmap[scoring];b=resultmap[control]
                        paired.append(dict(meta,region=n,comparison=scoring+'_minus_'+control,overlap_rule='gene',
                            AP_difference=a['average_precision']-b['average_precision'],
                            precision_difference=a['precision_at_matched_K']-b['precision_at_matched_K'] if K else None,
                            recall_difference=a['recall_at_matched_K']-b['recall_at_matched_K']))
                for local,gindex in enumerate(gix):
                    g=genes[gindex];s,e=ar[gindex]
                    d=dict(meta,region=n,unit_id=g['unit_id'],gene_ids=g['gene_ids'],chrom=g['chrom'],strand=g['strand'],
                        region_start=int(s%STRIDE),region_end=int(e%STRIDE),eligible_bp=int(bp[gindex]),eligible_fraction=float(bp[gindex]/(e-s)),
                        experimental_positive=bool(gy[gindex]),experimental_overlap_bp=int(covered(ar[gindex:gindex+1],refmask)[0]),
                        original_top5_overlap_bp=int(top5bp[gindex]),**{key:float(sc[local]) for key,sc in scoremap.items() if key!='prevalence'})
                    if writer is None:writer=csv.DictWriter(scorefile,list(d),delimiter='\t');writer.writeheader()
                    writer.writerow(d)
            print(m,'channel',ch,'complete',flush=True)
    scorefile.close()
    table(out/'INTERVAL_BY_TRACK.tsv',intervalrows)
    imetrics=['precision','recall','global_experimental_recall','unsupported_fraction','bp_precision','bp_recall','bp_iou','global_experimental_bp_recall',
        'predicted_parent_retention','predicted_bp_retention','experimental_parent_retention','experimental_bp_retention','predicted_intervals','predicted_bp',
        'matched_predicted','recovered_experimental','coverage_budget_difference_bp','predicted_partially_observed','experimental_partially_observed']
    aggregate(intervalrows,['mark','region','method','overlap_rule'],imetrics,'INTERVAL')
    for rows,name,keys,metrics_ in [
        (binrows,'BIN',['mark','region','method'],['average_precision','positive_prevalence','unique40mer_average_precision','unique40mer_prevalence','signal_Pearson','signal_Spearman']),
        (generows,'GENE',['mark','region','scoring'],['average_precision','prevalence','precision_at_matched_K','recall_at_matched_K','coverage80_average_precision','matched_positive_genes']),
        (scaffoldrows,'GENE_SCAFFOLD',['mark','region','scoring','scaffold'],['average_precision','prevalence']),
        (technical,'TECHNICAL',['mark','region','peak_class'],['n_parents','precision','fraction_touching_nonunique40mer','mean_parent_nonunique40mer_fraction','mean_parent_MAPQ0_fraction','fraction_known_MAPQ']),
        (paired,'PAIRED',['mark','region','comparison','overlap_rule'],['precision','recall','bp_precision','bp_recall','global_recall_difference','AP_difference','precision_difference','recall_difference']),
        (curvegrid,'GENE_PR_GRID',['mark','region','scoring','recall_grid'],['precision_envelope'])]:
        table(out/f'{name}_BY_TRACK.tsv',rows);aggregate(rows,keys,metrics_,name)
    table(out/'REGION_TECHNICAL_COMPOSITION.tsv',composition)
    dump(out/'ANALYSIS_COMPLETE.json',dict(status='PASS',policy_sha256=sha(H/'POLICY.json'),tracks=len(tracks),interval_rows=len(intervalrows),gene_rows=len(generows)))

if __name__=='__main__':main()
