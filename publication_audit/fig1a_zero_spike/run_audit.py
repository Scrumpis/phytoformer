#!/usr/bin/env python3
"""Independent, read-only audit of the canonical Figure 1a Pearson distribution."""
from pathlib import Path
import csv, hashlib, json
import numpy as np
import pandas as pd
from scipy.stats import skew
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
F1=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2/source_data')
ZERO=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826')
ARCH=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400/predictions_and_targets.npz')
HUM=REPO/'preprocess/targets_human.txt'
PLANT=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt')

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(16<<20),b''): h.update(b)
 return h.hexdigest()

def corr_matrix(x,y,block=128):
 """Pearson from definition; constant/nonfinite columns remain NaN."""
 x=np.asarray(x).reshape(-1,x.shape[-1]); y=np.asarray(y).reshape(-1,y.shape[-1])
 if not np.isfinite(x).all() or not np.isfinite(y).all(): raise ValueError('nonfinite input')
 yc=y.astype(np.float64)-y.mean(axis=0,dtype=np.float64); yn=np.sqrt(np.einsum('ij,ij->j',yc,yc))
 out=np.full((x.shape[1],y.shape[1]),np.nan,np.float64)
 for a in range(0,x.shape[1],block):
  z=x[:,a:a+block].astype(np.float64); z-=z.mean(axis=0,keepdims=True)
  zn=np.sqrt(np.einsum('ij,ij->j',z,z)); ok=(zn>0)&np.isfinite(zn)
  v=z.T@yc; v[ok]=v[ok]/zn[ok,None]/yn[None,:]; v[~ok]=np.nan; v[:,yn<=0]=np.nan
  out[a:a+block]=np.clip(v,-1,1)
 return out

def catplant(s):
 u=s.upper(); assay=u.split(':',1)[0]
 if assay=='ATAC': return 'ATAC'
 if assay=='CAGE': return 'CAGE'
 if any(x in u for x in ('H3K27ME3','H3K9ME2','H3K9ME3')): return 'ChIP repressive'
 if any(x in u for x in ('H3K27AC','H3K36ME3','H3K4ME3','H3K9AC','H3K4ME1','H3K79ME2')): return 'ChIP active'
 if any(x in u for x in ('H2AZ','H2A.Z','H2AFZ')): return 'ChIP H2A.Z'
 return 'ChIP other'

def basic(v):
 qs=[.001,.01,.025,.05,.25,.5,.75,.95,.975,.99,.999]
 d={'n':int(v.size),'minimum':float(v.min()),'maximum':float(v.max()),'mean':float(v.mean()),'median':float(np.median(v)),'standard_deviation':float(v.std()),'skewness':float(skew(v,bias=False))}
 d.update({f'q_{q:g}':float(x) for q,x in zip(qs,np.quantile(v,qs))}); return d

def distrow(name,v):
 d={'group':name,'n':len(v),'mean':np.mean(v),'median':np.median(v),'fraction_r_gt_0':np.mean(v>0),'fraction_r_gt_0.1':np.mean(v>.1),'fraction_r_gt_0.2':np.mean(v>.2),'fraction_r_gt_0.3':np.mean(v>.3),'fraction_r_lt_0':np.mean(v<0),'fraction_abs_r_lt_0.01':np.mean(np.abs(v)<.01)}
 return d

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 humans=pd.read_csv(HUM,sep='\t'); plants=pd.read_csv(PLANT,sep='\t')
 pred=np.load(ZERO/'human_test_predictions.float32.npy',mmap_mode='r')
 with np.load(ARCH) as a: targ=np.array(a['targets'],copy=True)
 assert pred.shape==(46,896,5313) and targ.shape==(46,896,176)
 stored=np.load(F1/'fig1_pearson_matrix.npy')
 independent=corr_matrix(pred,targ)
 assert np.isfinite(independent).all()
 delta=np.max(np.abs(independent-stored)); assert delta<5e-13,delta
 pair=pd.read_csv(F1/'fig1_pairwise_metrics.tsv',sep='\t').pearson.to_numpy().reshape(5313,176)
 assert np.max(np.abs(pair-stored))<5e-13
 v=independent.ravel(); summary=basic(v)
 thresholds=[0,.001,.005,.01,.025,.05,.10]
 central=[]
 for t in thresholds:
  mask=v==0 if t==0 else np.abs(v)<t
  central.append({'criterion':'r == 0' if t==0 else f'abs(r) < {t:g}','count':int(mask.sum()),'fraction':float(mask.mean())})
 c=v[np.abs(v)<.01]; su=np.unique(c)
 precision={'central_count':len(c),'central_unique_values':len(su),'unique_fraction':len(su)/len(c),'minimum_positive_spacing':float(np.min(np.diff(su))) if len(su)>1 else None,'exact_zero_count':int(np.sum(v==0)),'storage_dtype':str(stored.dtype),'tsv_decimal_examples':[repr(float(x)) for x in pair.ravel()[:5]]}

 px=np.asarray(pred).reshape(-1,5313); ty=np.asarray(targ).reshape(-1,176)
 def trackstats(a,meta,side):
  mean=a.mean(0,dtype=np.float64); var=a.var(0,dtype=np.float64); sd=np.sqrt(var)
  return pd.DataFrame({'side':side,'index':np.arange(a.shape[1]),'identifier':meta.identifier,'assay':meta.description.str.split(':',n=1).str[0].str.upper(),'category':meta.description.map(catplant) if side=='plant' else meta.description.str.split(':',n=1).str[0].str.upper(),'mean':mean,'variance':var,'sd':sd,'maximum':a.max(0),'zero_fraction':np.mean(a==0,axis=0),'below_0.003_fraction':np.mean(a<.003,axis=0),'nonzero_bins':np.count_nonzero(a,axis=0)})
 hs=trackstats(px,humans,'human'); ps=trackstats(ty,plants,'plant'); pd.concat([hs,ps],ignore_index=True).to_csv(OUT/'track_signal_statistics.tsv',sep='\t',index=False)
 invalid={'input_nan_or_inf_predictions':int((~np.isfinite(px)).sum()),'input_nan_or_inf_targets':int((~np.isfinite(ty)).sum()),'zero_variance_human_tracks':int((hs.variance==0).sum()),'zero_variance_plant_tracks':int((ps.variance==0).sum()),'undefined_pairwise_correlations':int((~np.isfinite(independent)).sum()),'undefined_converted_to_zero':0,'near_zero_variance_definition':'sd <= max(1e-8, median(side sd)*1e-6)','near_zero_variance_human_tracks':int((hs.sd<=max(1e-8,hs.sd.median()*1e-6)).sum()),'near_zero_variance_plant_tracks':int((ps.sd<=max(1e-8,ps.sd.median()*1e-6)).sum())}

 groups=[]
 pc=np.array(plants.description.map(catplant)); ha=humans.description.str.split(':',n=1).str[0].str.upper().to_numpy()
 for g in sorted(set(pc)): groups.append({'dimension':'plant_category',**distrow(g,v.reshape(5313,176)[:,pc==g].ravel())})
 for g in sorted(set(ha)): groups.append({'dimension':'human_assay',**distrow(g,v.reshape(5313,176)[ha==g].ravel())})
 pd.DataFrame(groups).to_csv(OUT/'assay_decomposition.tsv',sep='\t',index=False)

 bins=[('abs(r)<0.01',np.abs(v)<.01),('0.01<=r<0.10',(v>=.01)&(v<.10)),('0.10<=r<0.20',(v>=.10)&(v<.20)),('0.20<=r<0.30',(v>=.20)&(v<.30)),('r>=0.30',v>=.30)]
 pair_rows=[]; H=np.repeat(np.arange(5313),176); P=np.tile(np.arange(176),5313)
 for name,m in bins:
  for side,stats,idx in [('human',hs,H),('plant',ps,P)]:
   pair_rows.append({'correlation_group':name,'side':side,'n_pairs':int(m.sum()),'median_variance':float(np.median(stats.variance.to_numpy()[idx[m]])),'median_zero_fraction':float(np.median(stats.zero_fraction.to_numpy()[idx[m]])),'median_below_0.003_fraction':float(np.median(stats['below_0.003_fraction'].to_numpy()[idx[m]])),'median_mean':float(np.median(stats['mean'].to_numpy()[idx[m]])),'median_maximum':float(np.median(stats.maximum.to_numpy()[idx[m]])),'median_nonzero_bins':float(np.median(stats.nonzero_bins.to_numpy()[idx[m]]))})
 pd.DataFrame(pair_rows).to_csv(OUT/'signal_properties_by_correlation_group.tsv',sep='\t',index=False)

 sign=[]
 for t in [0,.05,.10,.20,.30]: sign.append({'threshold':t,'positive_count':int((v>t).sum()),'positive_fraction':float(np.mean(v>t)),'negative_count':int((v<(-t if t else 0)).sum()),'negative_fraction':float(np.mean(v<(-t if t else 0))),'positive_to_negative_count_ratio':float((v>t).sum()/max(1,(v<(-t if t else 0)).sum()))})
 for q in [.90,.95,.975,.99,.999]: sign.append({'threshold':f'tail_q_{q}','positive_count':'','positive_fraction':float(np.quantile(v,q)),'negative_count':'','negative_fraction':float(-np.quantile(v,1-q)),'positive_to_negative_count_ratio':float(np.quantile(v,q)/max(1e-300,-np.quantile(v,1-q)))})
 pd.DataFrame(sign).to_csv(OUT/'sign_asymmetry.tsv',sep='\t',index=False)

 lowh=hs.sd<=hs.sd.quantile(.01); lowp=ps.sd<=ps.sd.quantile(.01); sparseh=hs.zero_fraction>=.99; sparsep=ps.zero_fraction>=.99
 qc=~(lowh.to_numpy()[:,None]|lowp.to_numpy()[None,:]|sparseh.to_numpy()[:,None]|sparsep.to_numpy()[None,:]); qv=independent[qc]
 qc_summary={'definition':'exclude bottom 1% SD on either side and tracks >=99% zero bins','retained_pairs':int(qv.size),'retained_fraction':float(qv.size/v.size),'r_gt_0.1':float(np.mean(qv>.1)),'r_gt_0.2':float(np.mean(qv>.2)),'r_gt_0.3':float(np.mean(qv>.3)),'r_lt_minus_0.1':float(np.mean(qv<-.1)),'median':float(np.median(qv))}

 # Empirical null: deterministic nonidentity shuffle of whole 896-bin windows.
 rng=np.random.default_rng(20260903); perm=rng.permutation(46)
 while np.any(perm==np.arange(46)): perm=rng.permutation(46)
 null=corr_matrix(pred,targ[perm]); nv=null.ravel()
 null_summary={'seed':20260903,'method':'permute 46 whole target windows; preserve within-window structure and all marginal values','permutation':perm.tolist(),'real':basic(v),'null':basic(nv)}
 for t in [.1,.2,.3]: null_summary[f'fraction_gt_{t}']={'real':float(np.mean(v>t)),'null':float(np.mean(nv>t))}
 np.save(OUT/'empirical_null_pearson_matrix.npy',null)

 best=independent.max(0); best_info={'all_pairs_median':float(np.median(v)),'best_match_median':float(np.median(best)),'difference':float(np.median(best)-np.median(v)),'ratio':float(np.median(best)/np.median(v)),'thresholds':{str(t):{'plant_targets':int(np.sum(best>t)),'fraction':float(np.mean(best>t))} for t in [.1,.2,.3,.4]},'best_min':float(best.min()),'best_max':float(best.max()),'best_quantiles':{str(q):float(x) for q,x in zip([0,.1,.25,.5,.75,.9,1],np.quantile(best,[0,.1,.25,.5,.75,.9,1]))}}
 pd.DataFrame({'plant_index':range(176),'plant_identifier':plants.identifier,'plant_category':pc,'best_human_index':independent.argmax(0),'best_pearson':best,'best_rank':1}).to_csv(OUT/'best_matches_audit.tsv',sep='\t',index=False)

 suppression={'operation_location':'upstream bam_cov BigWig writing, before 128-bp sum; values below 0.003 are written as zero','canonical_plant_bin_fraction_zero':float(np.mean(ty==0)),'canonical_plant_bin_fraction_positive_below_0.003':float(np.mean((ty>0)&(ty<.003))),'human_prediction_fraction_below_0.003':float(np.mean(px<.003)),'presuppression_arrays_available':False,'conclusion':'Direct before/after reconstruction is not possible from the retained averaged BigWigs because suppressed values were irreversibly written as zero. No exact-zero correlations or constant tracks are present, so suppression does not create an exact-zero Pearson pile-up; its contribution to peak width remains unquantified.'}

 for name,obj in [('summary_statistics.json',summary),('central_spike_counts.json',{'counts':central,'precision':precision}),('invalid_variance_audit.json',invalid),('qc_exclusion_summary.json',qc_summary),('empirical_null_summary.json',null_summary),('best_match_summary.json',best_info),('suppression_audit.json',suppression)]: (OUT/name).write_text(json.dumps(obj,indent=2)+'\n')

 fig,ax=plt.subplots(2,2,figsize=(10,7)); ax=ax.ravel()
 ax[0].hist(v,bins=400,color='#3B6C8E'); ax[0].set(xlabel='Pearson r',ylabel='Pairs',title='All pairs (400 bins)')
 ax[1].hist(v[(v>=-.05)&(v<=.05)],bins=200,color='#3B6C8E'); ax[1].set(xlabel='Pearson r',ylabel='Pairs',title='Central ±0.05')
 for g in sorted(set(pc)): ax[2].hist(independent[:,pc==g].ravel(),bins=160,histtype='step',density=True,label=g)
 ax[2].legend(fontsize=6); ax[2].set(xlabel='Pearson r',ylabel='Density',title='Plant category')
 ax[3].hist(v,bins=220,density=True,histtype='step',label='real'); ax[3].hist(nv,bins=220,density=True,histtype='step',label='window-shuffled null'); ax[3].legend(); ax[3].set(xlabel='Pearson r',ylabel='Density',title='Genomic-alignment null')
 fig.tight_layout(); fig.savefig(OUT/'fig1a_zero_spike_diagnostics.png',dpi=250); fig.savefig(OUT/'fig1a_zero_spike_diagnostics.pdf'); plt.close(fig)
 print(json.dumps({'status':'PASS','matrix_max_abs_difference':delta,'summary':summary,'invalid':invalid,'qc':qc_summary,'best':best_info,'suppression':suppression,'null_fraction_gt_0.2':null_summary['fraction_gt_0.2']},indent=2))

if __name__=='__main__': main()
