#!/usr/bin/env python3
"""Audit statistical thresholds versus prospective soft training clips.

All target transformations are audit-only arrays. No canonical artifact is
accepted as an output path, and no model inference or training is performed.
"""
from __future__ import annotations
import argparse, hashlib, json, math, os, platform, re, subprocess, sys, time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy import stats

CHIP_T=[32,64,96,128,160,192,256,320,384,448,512,576,608,640,768,1024,2048,math.inf]
CHIP_PRIMARY=[64,128,256,384,512,608,math.inf]
ATAC_T=[64,128,192,256,320,384,512,768,math.inf]
CAGE_T=[32,64,128,256,384,math.inf]
SEED=20260827

def sha256(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(16<<20),b""): h.update(b)
 return h.hexdigest()
def label(t): return "unclipped" if not np.isfinite(t) else str(int(t))
def soft(x,t):
 x=np.asarray(x); 
 if not np.isfinite(t): return x.astype(np.float64,copy=True)
 y=x.astype(np.float64,copy=True); m=y>t; y[m]=t-1+np.sqrt(y[m]-t+1); return y
def hard(x,t): return np.minimum(np.asarray(x,dtype=np.float64),t)
def mark(desc):
 u=str(desc).upper()
 for x in ("H3K27ME3","H3K4ME3","H3K36ME3","H3K27AC","H3K9AC","H3K4ME1","H2AZ","H2A.Z"):
  if x in u:return "H2AZ" if x=="H2A.Z" else x
 return "OTHER"
def corr(a,b,rank=False):
 a=np.asarray(a,dtype=np.float64).ravel(); b=np.asarray(b,dtype=np.float64).ravel()
 if rank: a=stats.rankdata(a); b=stats.rankdata(b)
 if a.std()==0 or b.std()==0:return np.nan
 return float(np.corrcoef(a,b)[0,1])
def threshold_row(x,t,assay,scope,track="ALL",transform="soft"):
 x=np.asarray(x,dtype=np.float64).ravel(); y=soft(x,t) if transform=="soft" else (hard(x,t) if np.isfinite(t) else x.copy())
 pos=x>0; affected=(x>t) if np.isfinite(t) else np.zeros(len(x),bool); mass=x.sum(); compressed=(x-y).sum()
 q=np.quantile(y,[.5,.9,.95,.99,.995,.999,1]); yp=y[y>0]
 return dict(assay=assay,scope=scope,track=track,threshold=label(t),transform=transform,n=x.size,n_positive=int(pos.sum()),
  mean=y.mean(),mean_positive=yp.mean() if len(yp) else 0,median_positive=np.median(yp) if len(yp) else 0,sd=y.std(),variance=y.var(),
  p50=q[0],p90=q[1],p95=q[2],p99=q[3],p99_5=q[4],p99_9=q[5],maximum=q[6],fraction_zero=np.mean(y==0),
  bins_affected=int(affected.sum()),fraction_all_affected=affected.mean(),fraction_positive_affected=affected.sum()/max(1,pos.sum()),
  pretransform_signal_mass=mass,posttransform_signal_mass=y.sum(),signal_mass_above_threshold=x[affected].sum(),
  fraction_signal_mass_above_threshold=x[affected].sum()/mass if mass else 0,signal_mass_compressed=compressed,
  fraction_signal_mass_compressed=compressed/mass if mass else 0)
def neighbor_metrics(a,t):
 a=np.asarray(a); m=a>t; left=np.zeros_like(m); right=np.zeros_like(m); left[:,1:]=a[:,:-1]>0; right[:,:-1]=a[:,1:]>0
 strongleft=np.zeros_like(m); strongright=np.zeros_like(m); strongleft[:,1:]=a[:,:-1]>t/2; strongright[:,:-1]=a[:,1:]>t/2
 n=m.sum(); return (float(np.sum(m&(left|right))/n) if n else np.nan,float(np.sum(m&(strongleft|strongright))/n) if n else np.nan,float(np.sum(m&~(left|right))/n) if n else np.nan)
def poisson_full(pred,target):
 """Exact PyTorch PoissonNLLLoss(full=True, log_input=False) element formula."""
 p=np.maximum(np.asarray(pred,dtype=np.float64),1e-8); y=np.asarray(target,dtype=np.float64); z=p-y*np.log(p); m=y>1
 z[m]+=y[m]*np.log(y[m])-y[m]+.5*np.log(2*np.pi*y[m]); return z
def metric_cols(pred,targ,idx):
 rows=[]
 for ti in idx:
  rows.append((ti,corr(pred[:,:,ti],targ[:,:,ti]),corr(pred[:,:,ti],targ[:,:,ti],True)))
 return rows
def parse_tss(gff):
 d={}
 with open(gff) as f:
  for line in f:
   if line.startswith('#'):continue
   a=line.rstrip().split('\t')
   if len(a)==9 and a[2]=='gene': d.setdefault(a[0],[]).append(int(a[3])-1 if a[6]=='+' else int(a[4])-1)
 return {k:np.sort(v) for k,v in d.items()}
def dist_tss(chrom,pos,d):
 s=d.get(chrom,np.array([],dtype=int));
 if not len(s):return np.full(len(pos),np.inf)
 j=np.searchsorted(s,pos); return np.minimum(np.abs(pos-s[np.maximum(j-1,0)]),np.abs(pos-s[np.minimum(j,len(s)-1)]))
def git_info(repo):
 def g(*x):return subprocess.check_output(["git",*x],cwd=repo,text=True).strip()
 return {"branch":g("branch","--show-current"),"commit":g("rev-parse","HEAD"),"status":g("status","--short")}

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--new-manifest',required=True); ap.add_argument('--old-manifest',required=True); ap.add_argument('--training-new',required=True); ap.add_argument('--training-old',required=True); ap.add_argument('--test-old-preclip',required=True); ap.add_argument('--splits',required=True); ap.add_argument('--gff',required=True); ap.add_argument('--finetune-npz',required=True); ap.add_argument('--human-predictions',required=True); ap.add_argument('--human-metadata',required=True); ap.add_argument('--outdir',required=True); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
 out=Path(a.outdir); out.mkdir(parents=True,exist_ok=True); logf=open(out/'audit.log','a'); log=lambda s:(print(s,flush=True),print(f'[{time.strftime("%F %T %z")}] {s}',file=logf,flush=True))
 log('COMMAND '+' '.join(sys.argv)); new=pd.read_csv(a.new_manifest,sep='\t'); old=pd.read_csv(a.old_manifest,sep='\t');
 assert new['index'].tolist()==old['index'].tolist()==list(range(176)); assert new.identifier.tolist()==old.identifier.tolist(); new['assay']=new.description.str.split(':').str[0].str.upper(); new['mark']=new.description.map(mark)
 assert set(new.assay)=={'ATAC','CHIP','CAGE'}; idx={q:np.where(new.assay.to_numpy()==q)[0] for q in ('ATAC','CHIP','CAGE')}; assert tuple(map(len,(idx['ATAC'],idx['CHIP'],idx['CAGE'])))==(64,109,3)
 if a.dry_run: log('DRY RUN PASS: manifests/order/assays validated; no arrays opened'); return
 xnew=np.load(a.training_new,mmap_mode='r'); xold=np.load(a.training_old,mmap_mode='r'); assert xnew.shape==xold.shape==(473,896,176)
 rel=np.asarray(xnew[:,:,idx['CHIP']],dtype=np.float64)-64*np.asarray(xold[:,:,idx['CHIP']],dtype=np.float64); maxerr=float(np.max(np.abs(rel))); maxrel=float(np.max(np.abs(rel)/(np.abs(np.asarray(xnew[:,:,idx['CHIP']]))+1e-12))); assert maxerr<1e-4
 assert np.array_equal(xnew[:,:,idx['ATAC']],xold[:,:,idx['ATAC']]); assert np.array_equal(xnew[:,:,idx['CAGE']],xold[:,:,idx['CAGE']]); log(f'Validated all training bins: new ChIP=64*old ChIP max_abs_error={maxerr:g}; ATAC/CAGE identical')
 # Old-new relationship summaries.
 eq=[]; ox=np.asarray(xold[:,:,idx['CHIP']],dtype=np.float64); nx=np.asarray(xnew[:,:,idx['CHIP']],dtype=np.float64); op=ox.ravel(); npv=nx.ravel(); positive=op>0
 groups={'all_positive':positive}
 for pct in (90,95,99,99.9): groups[f'top_{100-pct:g}pct_old']=positive&(op>=np.percentile(op[positive],pct))
 for name,m in groups.items():
  ratio=npv[m]/op[m]; q=np.quantile(ratio,[.01,.05,.25,.5,.75,.95,.99,.999]); eq.append(dict(scope=name,n=int(m.sum()),pearson=corr(op[m],npv[m]),spearman=corr(op[m],npv[m],True),regression_slope=float(np.dot(op[m],npv[m])/np.dot(op[m],op[m])),regression_intercept=0,new_old_ratio_mean=ratio.mean(),new_old_ratio_sd=ratio.std(),ratio_p1=q[0],ratio_p5=q[1],ratio_p25=q[2],ratio_p50=q[3],ratio_p75=q[4],ratio_p95=q[5],ratio_p99=q[6],ratio_p99_9=q[7]))
 for mk,tracks in new.iloc[idx['CHIP']].groupby('mark').groups.items():
  local=[np.where(idx['CHIP']==t)[0][0] for t in tracks]; aa=ox[:,:,local].ravel(); bb=nx[:,:,local].ravel(); m=aa>0; ratio=bb[m]/aa[m]; eq.append(dict(scope=f'mark_{mk}',n=m.sum(),pearson=corr(aa[m],bb[m]),spearman=corr(aa[m],bb[m],True),regression_slope=np.dot(aa[m],bb[m])/np.dot(aa[m],aa[m]),regression_intercept=0,new_old_ratio_mean=ratio.mean(),new_old_ratio_sd=ratio.std(),**{f'ratio_{n}':v for n,v in zip(['p1','p5','p25','p50','p75','p95','p99','p99_9'],np.quantile(ratio,[.01,.05,.25,.5,.75,.95,.99,.999]))}))
 pd.DataFrame(eq).to_csv(out/'chip_old_vs_new_equivalence.tsv',sep='\t',index=False)
 # Historical hard clip and corrected soft threshold sensitivity, including per-track rows.
 chiprows=[]; oldhist=threshold_row(op,32,'CHIP','historical_all_tracks',transform='hard'); chiprows.append(oldhist)
 for t in CHIP_T:
  chiprows.append(threshold_row(npv,t,'CHIP','all_tracks'))
  for local,ti in enumerate(idx['CHIP']):
   r=threshold_row(nx[:,:,local],t,'CHIP','track',new.iloc[ti].identifier); ns,hs,iso=neighbor_metrics(nx[:,:,local],t) if np.isfinite(t) else (np.nan,np.nan,np.nan); r.update(track_index=ti,mark=new.iloc[ti]['mark'],neighbor_positive_support=ns,neighbor_half_threshold_support=hs,isolated_fraction=iso); chiprows.append(r)
 chipdf=pd.DataFrame(chiprows); chipdf.to_csv(out/'chip_threshold_sensitivity.tsv',sep='\t',index=False)
 # Historical equivalence: exact affected-rank boundary 2048; solve soft T matching old hard mass compression.
 targetfrac=oldhist['fraction_signal_mass_compressed']; lo,hi=0.,float(npv.max())
 for _ in range(60):
  mid=(lo+hi)/2; frac=(npv-soft(npv,mid)).sum()/npv.sum()
  if frac>targetfrac:lo=mid
  else:hi=mid
 mass_equiv=(lo+hi)/2
 eqsum=pd.DataFrame([dict(criterion='same_fraction_positive_bins_affected',new_threshold=2048.,note='exact from new=64*old'),dict(criterion='same_percentile_rank',new_threshold=2048.,note='exact from new=64*old'),dict(criterion='same_peak_bin_boundary',new_threshold=2048.,note='exact from new=64*old'),dict(criterion='same_fraction_signal_mass_compressed_soft_vs_historical_hard',new_threshold=mass_equiv,note='numerical bisection; soft cannot reproduce hard plateau'),dict(criterion='exact_hard_transform_equivalence',new_threshold=2048.,note='min(new,2048)=64*min(old,32)')]); eqsum.to_csv(out/'chip_historical_equivalence_criteria.tsv',sep='\t',index=False)
 # ATAC and CAGE, per assay and per track; morphology and recurrence.
 for assay,ts,fname in [('ATAC',ATAC_T,'atac_threshold_sensitivity.tsv'),('CAGE',CAGE_T,'cage_threshold_sensitivity.tsv')]:
  z=np.asarray(xnew[:,:,idx[assay]],dtype=np.float64); rows=[]
  for t in ts:
   rr=threshold_row(z,t,assay,'all_tracks'); rr['tracks_affected']=int(np.sum(np.max(z,axis=(0,1))>t)) if np.isfinite(t) else 0; rr['fraction_tracks_affected']=rr['tracks_affected']/len(idx[assay]); rows.append(rr)
   for local,ti in enumerate(idx[assay]):
    r=threshold_row(z[:,:,local],t,assay,'track',new.iloc[ti].identifier); ns,hs,iso=neighbor_metrics(z[:,:,local],t) if np.isfinite(t) else (np.nan,np.nan,np.nan); m=z[:,:,local]>t if np.isfinite(t) else np.zeros(z.shape[:2],bool); other=np.max(np.delete(z,local,axis=2),axis=2)>t if np.isfinite(t) and z.shape[2]>1 else np.zeros_like(m); r.update(track_index=ti,neighbor_positive_support=ns,neighbor_half_threshold_support=hs,isolated_fraction=iso,recurs_above_threshold_other_track=float(np.sum(m&other)/m.sum()) if m.sum() else np.nan); rows.append(r)
  pd.DataFrame(rows).to_csv(out/fname,sep='\t',index=False)
 # CAGE TSS distances for affected bins.
 windows=pd.read_csv(a.splits,sep='\t',header=None,names=['chrom','start','end','split']); tr=windows[windows.split.eq('train')].reset_index(drop=True); tss=parse_tss(a.gff); cage=np.asarray(xnew[:,:,idx['CAGE']],dtype=np.float64); cage_tss=[]
 for t in CAGE_T:
  if not np.isfinite(t):continue
  wi,bi,ti=np.where(cage>t); centers=np.array([int(tr.iloc[w].start)+int(b)*128+64 for w,b in zip(wi,bi)]); chrom=np.array([tr.iloc[w].chrom for w in wi]); dist=np.empty(len(wi))
  for c in np.unique(chrom):dist[chrom==c]=dist_tss(c,centers[chrom==c],tss)
  cage_tss.append(dict(threshold=int(t),n_affected=len(wi),within_250bp=np.mean(dist<=250) if len(dist) else np.nan,within_500bp=np.mean(dist<=500) if len(dist) else np.nan,within_1kb=np.mean(dist<=1000) if len(dist) else np.nan))
 pd.DataFrame(cage_tss).to_csv(out/'cage_tss_support.tsv',sep='\t',index=False)
 # Fixed ATAC256/CAGE64 assay balance while ChIP varies.
 fixed={'ATAC':soft(np.asarray(xnew[:,:,idx['ATAC']]),256),'CAGE':soft(np.asarray(xnew[:,:,idx['CAGE']]),64)}; bal=[]
 for t in CHIP_PRIMARY:
  vals={'ATAC':fixed['ATAC'],'CHIP':soft(nx,t),'CAGE':fixed['CAGE']}; grand=sum(v.sum() for v in vals.values())
  for ass,v in vals.items():
   means=v.mean(axis=(0,1)); bal.append(dict(chip_threshold=label(t),assay=ass,n_tracks=v.shape[2],total_target_mass=v.sum(),fraction_total_mass=v.sum()/grand,mean_target=v.mean(),mean_positive=v[v>0].mean(),variance=v.var(),fraction_zero=np.mean(v==0),mean_mass_per_track=v.sum()/v.shape[2],per_track_mean_median=np.median(means),per_track_mean_p95=np.percentile(means,95),per_track_mean_max=means.max()))
 pd.DataFrame(bal).to_csv(out/'assay_balance_sensitivity.tsv',sep='\t',index=False)
 # Test tensors and evaluation-only prediction/loss diagnostics.
 testold=np.load(a.test_old_preclip,mmap_mode='r'); assert testold.shape==(46,896,176); testnew=np.asarray(testold,dtype=np.float64); testnew[:,:,idx['CHIP']]*=64
 fine=np.load(a.finetune_npz); pred=np.asarray(fine['predictions'],dtype=np.float64); canonical=np.asarray(fine['targets'],dtype=np.float64); assert pred.shape==testnew.shape
 predrows=[]; lossrows=[]
 for t in CHIP_PRIMARY:
  targ=np.empty_like(testnew); targ[:,:,idx['ATAC']]=soft(testnew[:,:,idx['ATAC']],256); targ[:,:,idx['CAGE']]=soft(testnew[:,:,idx['CAGE']],64); targ[:,:,idx['CHIP']]=soft(testnew[:,:,idx['CHIP']],t)
  losses=poisson_full(pred,targ); total=losses.sum()
  for ass in ('ATAC','CHIP','CAGE'):
   li=losses[:,:,idx[ass]]; per=li.mean(axis=(0,1)); lossrows.append(dict(condition_source='existing_old_scale_model_predictions',chip_threshold=label(t),assay=ass,n_tracks=len(idx[ass]),mean_loss=li.mean(),total_loss=li.sum(),fraction_total_loss=li.sum()/total,median_per_track_loss=np.median(per),p95_per_track_loss=np.percentile(per,95),maximum_per_track_loss=per.max(),interpretation_limit='model was trained/predicted on historical scale; diagnostic is not prospective retraining'))
  for ti,pv,sv in metric_cols(pred,targ,idx['CHIP']):
   x=testnew[:,:,ti]; affected=x>64; high=x>608; predrows.append(dict(threshold=label(t),scope='all_bins',track_index=ti,identifier=new.iloc[ti].identifier,mark=new.iloc[ti]['mark'],pearson=pv,spearman=sv,n_bins=x.size));
   for scope,m in [('unaffected_at_64',~affected),('values_above_64',affected),('values_above_608',high)]:
    predrows.append(dict(threshold=label(t),scope=scope,track_index=ti,identifier=new.iloc[ti].identifier,mark=new.iloc[ti]['mark'],pearson=corr(pred[:,:,ti][m],targ[:,:,ti][m]) if m.sum()>2 else np.nan,spearman=corr(pred[:,:,ti][m],targ[:,:,ti][m],True) if m.sum()>2 else np.nan,n_bins=m.sum()))
 # canonical old representation positive control
 for ti,pv,sv in metric_cols(pred,canonical,idx['CHIP']): predrows.append(dict(threshold='historical_canonical_hard32_old_scale',scope='all_bins',track_index=ti,identifier=new.iloc[ti].identifier,mark=new.iloc[ti]['mark'],pearson=pv,spearman=sv,n_bins=canonical[:,:,ti].size))
 pdf=pd.DataFrame(predrows); base=pdf[(pdf.threshold=='64')&(pdf.scope=='all_bins')][['track_index','pearson','spearman']].rename(columns={'pearson':'pearson_at64','spearman':'spearman_at64'}); pdf=pdf.merge(base,on='track_index',how='left'); pdf['delta_pearson_vs64']=pdf.pearson-pdf.pearson_at64; pdf['delta_spearman_vs64']=pdf.spearman-pdf.spearman_at64; pdf.to_csv(out/'chip_prediction_sensitivity.tsv',sep='\t',index=False); pd.DataFrame(lossrows).to_csv(out/'chip_loss_sensitivity.tsv',sep='\t',index=False)
 # ATAC prediction sensitivity.
 ar=[]
 for t in ATAC_T:
  y=soft(testnew[:,:,idx['ATAC']],t)
  for local,ti in enumerate(idx['ATAC']): ar.append(dict(threshold=label(t),track_index=ti,identifier=new.iloc[ti].identifier,pearson=corr(pred[:,:,ti],y[:,:,local]),spearman=corr(pred[:,:,ti],y[:,:,local],True)))
 ad=pd.DataFrame(ar); ab=ad[ad.threshold=='256'][['track_index','pearson','spearman']].rename(columns={'pearson':'pearson_at256','spearman':'spearman_at256'}); ad=ad.merge(ab,on='track_index'); ad['delta_pearson_vs256']=ad.pearson-ad.pearson_at256; ad['delta_spearman_vs256']=ad.spearman-ad.spearman_at256; ad.to_csv(out/'atac_prediction_sensitivity.tsv',sep='\t',index=False)
 # Human zero-shot, ChIP tracks only, exact same cached predictions.
 hp=np.load(a.human_predictions,mmap_mode='r'); hm=pd.read_csv(a.human_metadata,sep='\t'); plant_idx=idx['CHIP']; nplant=len(plant_idx); conditions={label(t):soft(testnew[:,:,plant_idx],t).reshape(-1,nplant).astype(np.float32) for t in CHIP_PRIMARY}; ys={}; yn={}
 for k,y in conditions.items(): y-=y.mean(0); yn[k]=np.sqrt(np.sum(y*y,axis=0)); ys[k]=y
 allstats={k:[] for k in conditions}; bestv={k:np.full(nplant,-np.inf) for k in conditions}; besti={k:np.full(nplant,-1,int) for k in conditions}
 flat=hp.reshape(-1,hp.shape[-1]); chunk=256
 for st in range(0,flat.shape[1],chunk):
  # Explicit copy: slices of the read-only prediction memmap cannot be centered
  # in place. This is audit-only working memory and never alters the cache.
  xx=np.array(flat[:,st:st+chunk],dtype=np.float32,copy=True); xx-=xx.mean(0); xn=np.sqrt(np.sum(xx*xx,axis=0))
  for k,y in ys.items():
   mat=(xx.T@y)/(xn[:,None]*yn[k][None,:]); allstats[k].append(mat.ravel()); loc=np.argmax(mat,axis=0); val=mat[loc,np.arange(nplant)]; take=val>bestv[k]; bestv[k][take]=val[take]; besti[k][take]=st+loc[take]
  if st%(chunk*5)==0:log(f'zero-shot human tracks {min(st+chunk,flat.shape[1])}/{flat.shape[1]}')
 zr=[]; zbasei=besti['64']; zbasev=bestv['64']
 for k in conditions:
  vals=np.concatenate(allstats[k]);
  zr.append(dict(row_type='headline',threshold=k,plant_track_index='ALL_CHIP',identifier='ALL_CHIP',mark='ALL',all_pairs_mean=vals.mean(),all_pairs_median=np.median(vals),best_match_mean=bestv[k].mean(),best_match_median=np.median(bestv[k]),best_match_max=bestv[k].max(),best_identity_changed_vs64=np.sum(besti[k]!=zbasei),best_identity_changed_fraction_vs64=np.mean(besti[k]!=zbasei)))
  for j,ti in enumerate(plant_idx): zr.append(dict(row_type='track',threshold=k,plant_track_index=ti,identifier=new.iloc[ti].identifier,mark=new.iloc[ti]['mark'],best_match_pearson=bestv[k][j],best_human_index=besti[k][j],best_human_identifier=hm.iloc[besti[k][j]].identifier,delta_best_match_vs64=bestv[k][j]-zbasev[j],identity_changed_vs64=besti[k][j]!=zbasei[j]))
 pd.DataFrame(zr).to_csv(out/'chip_zero_shot_sensitivity.tsv',sep='\t',index=False)
 # Figures.
 agg=chipdf[chipdf.scope.eq('all_tracks')].copy(); agg['threshold_num']=agg.threshold.replace('unclipped',np.nan).astype(float)
 fig,ax=plt.subplots(1,3,figsize=(13,4)); ax[0].plot(agg.threshold_num,agg.fraction_all_affected,'o-'); ax[0].set(xlabel='soft threshold',ylabel='fraction bins entering nonlinear region'); ax[1].plot(agg.threshold_num,agg.fraction_signal_mass_compressed,'o-'); ax[1].set(xlabel='soft threshold',ylabel='fraction mass compressed'); ax[2].plot(agg.threshold_num,agg.variance,'o-'); ax[2].set(xlabel='soft threshold',ylabel='post-transform variance'); [a.axvline(64,color='grey',ls='--') for a in ax]; [a.axvline(608,color='red',ls=':') for a in ax]; fig.tight_layout(); fig.savefig(out/'chip_64_vs_608_diagnostics.svg'); fig.savefig(out/'chip_64_vs_608_diagnostics.pdf'); plt.close(fig)
 fig,ax=plt.subplots(figsize=(7,4)); b=pd.DataFrame(bal); [ax.plot(b[b.assay.eq(q)].chip_threshold.replace('unclipped',np.nan).astype(float),b[b.assay.eq(q)].fraction_total_mass,'o-',label=q) for q in ('ATAC','CHIP','CAGE')]; ax.set(xlabel='ChIP soft threshold',ylabel='fraction total target mass'); ax.legend(); fig.tight_layout(); fig.savefig(out/'assay_balance_by_chip_threshold.svg'); fig.savefig(out/'assay_balance_by_chip_threshold.pdf'); plt.close(fig)
 # Provenance.
 repo=Path(__file__).resolve().parents[2]; paths={'new_manifest':a.new_manifest,'old_manifest':a.old_manifest,'training_new':a.training_new,'training_old':a.training_old,'test_old_preclip':a.test_old_preclip,'splits':a.splits,'gff':a.gff,'finetune_npz':a.finetune_npz,'human_predictions':a.human_predictions,'human_metadata':a.human_metadata}
 prov={'command':sys.argv,'git':git_info(repo),'seed':SEED,'python':sys.version,'platform':platform.platform(),'packages':{'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'matplotlib':matplotlib.__version__},'inputs':{k:{'path':str(Path(v).resolve()),'size':Path(v).stat().st_size,'sha256':sha256(v) if Path(v).stat().st_size<100_000_000 else 'NOT_HASHED_LARGE_INPUT'} for k,v in paths.items()},'representation_validation':{'new_equals_64_times_old_max_abs_error':maxerr,'max_relative_error':maxrel},'historical_equivalence':{'hard_threshold_exact':2048,'soft_mass_compression_match':mass_equiv},'limitations':['No called-peak manifest with proven averaged-track mapping was used.','Existing predictions are from the historical-scale trained model; evaluation-only target changes do not predict retraining.','No model inference or training performed.']}; (out/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n'); log('ANALYSIS COMPLETE'); logf.close()
if __name__=='__main__':main()
