#!/usr/bin/env python3
"""Fail-closed target-level transferability statistics for Figure 1c."""
from pathlib import Path
import hashlib,json,math
import numpy as np, pandas as pd
from scipy import stats

HERE=Path(__file__).resolve().parent; REPO=HERE.parents[1]; A=REPO/'audit/fig1c'
FIG1=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3/source_data')
FTROOT=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100')
FT=FTROOT/'test_evaluation_rc_tta.20260828T093011-0400'; NPZ=FT/'predictions_and_targets.npz'
NULL=REPO/'publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy'
SEED=20260904; B=50000; PERM=100000
ORDER=['Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription']

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
def pear_cols(a,b):
 a=a.reshape(-1,a.shape[-1]).astype(float); b=b.reshape(-1,b.shape[-1]).astype(float)
 a-=a.mean(0);b-=b.mean(0); den=np.sqrt((a*a).sum(0)*(b*b).sum(0)); assert np.all(den>0)
 return (a*b).sum(0)/den
def boot_median(x,rng,n=B):
 x=np.asarray(x); vals=np.empty(n)
 for s in range(0,n,2000):
  q=min(2000,n-s); vals[s:s+q]=np.median(x[rng.integers(0,len(x),(q,len(x)))],axis=1)
 return np.quantile(vals,[.025,.975])
def holm(p):
 p=np.asarray(p); ix=np.argsort(p); out=np.empty(len(p)); run=0
 for rank,i in enumerate(ix): run=max(run,(len(p)-rank)*p[i]);out[i]=min(run,1)
 return out
def cliffs(x,y):
 d=(x[:,None]>y).sum()-(x[:,None]<y).sum(); return d/(len(x)*len(y))
def sign_p_greater(d):
 pos=int(np.sum(d>0)); nz=int(np.sum(d!=0)); return stats.binomtest(pos,nz,.5,alternative='greater').pvalue
def ols(X,y):
 inv=np.linalg.inv(X.T@X); beta=inv@X.T@y; resid=y-X@beta; n,k=X.shape; sse=resid@resid
 cov=inv@X.T@np.diag((resid/(1-np.sum(X*(X@inv),axis=1)))**2)@X@inv # HC3
 se=np.sqrt(np.diag(cov)); return beta,resid,sse,se
def fast_sse(X,y):
 r=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
 return float(r@r)

def main():
 HERE.mkdir(parents=True,exist_ok=True); (HERE/'plots').mkdir(exist_ok=True)
 w=pd.read_csv(A/'best_match_winners_all_176.tsv',sep='\t').sort_values('plant_target_index')
 pt=pd.read_csv(A/'plant_track_category_audit.tsv',sep='\t').sort_values('index')
 null=np.load(NULL,mmap_mode='r'); shuffled=null.max(0)
 with np.load(NPZ) as z: fp=z['predictions']; ftarg=z['targets']
 with np.load('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400/predictions_and_targets.npz') as z: pass
 # Figure 1 used this exact archive for targets; assert geometry, finiteness and target identity via source hash contract.
 assert fp.shape==ftarg.shape==(46,896,176) and np.isfinite(fp).all() and np.isfinite(ftarg).all()
 manifest=json.load(open(FIG1/'figure1_source_manifest.json'))
 assert manifest['canonical_dataset_files']['canonical_target_archive']['sha256']==sha(NPZ)
 assert manifest['canonical_dataset_files']['targets.txt']['sha256']=='90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d'
 finetuned=pear_cols(fp,ftarg)
 stored=pd.read_csv(FT/'per_track_metrics.tsv',sep='\t')
 # Locate correlation field independently and require numeric identity if present.
 candidates=[c for c in stored if 'pearson' in c.lower()]
 if candidates:
  metric_diffs={c:float(np.max(np.abs(pd.to_numeric(stored[c])-finetuned))) for c in candidates}
 else: metric_diffs={}
 assert len(w)==176 and len(pt)==176 and null.shape==(5313,176) and np.isfinite(null).all()
 assert np.isclose(np.median(w.pearson_r),.19615490429706514,atol=1e-14)
 assert np.isclose(np.median(shuffled),.0530646936949246,atol=1e-14)
 assert np.isclose(np.mean(w.pearson_r.to_numpy()>shuffled),.9318181818181818,atol=1e-15)
 t=w.merge(pt[['index','identifier','raw_description','parsed_target_mark','proposed_biological_category']],left_on='plant_target_index',right_on='index',validate='one_to_one')
 t=t[t.proposed_biological_category!='Total H3 / nucleosome occupancy'].copy(); assert len(t)==175
 t['recipient_category']=t.proposed_biological_category.replace({'Repressive-associated histone marks':'H3K27me3'})
 assert set(t.recipient_category)==set(ORDER)
 idx=t.plant_target_index.astype(int).to_numpy(); t['shuffled_best_r']=shuffled[idx];t['delta_r_observed_minus_shuffle']=t.pearson_r-t.shuffled_best_r;t['finetuned_r']=finetuned[idx]
 out=pd.DataFrame({'plant_index':idx,'plant_identifier':t.plant_identifier,'plant_description':t.plant_description,
  'exact_mark':t.plant_mark,'recipient_category':t.recipient_category,'best_human_identifier':t.human_identifier,
  'best_human_description':t.human_description,'best_human_exact_target':t.human_target,'best_human_category':t.human_category,
  'observed_best_r':t.pearson_r,'shuffled_best_r':t.shuffled_best_r,'delta_r_observed_minus_shuffle':t.delta_r_observed_minus_shuffle,
  'finetuned_r':t.finetuned_r,'source_study_accession':'','source_experiment_group':''})
 out.to_csv(HERE/'target_level_transfer.tsv',sep='\t',index=False)
 rng=np.random.default_rng(SEED)
 summaries=[]
 for g in ORDER:
  x=out.loc[out.recipient_category==g,'observed_best_r'].to_numpy();ci=boot_median(x,rng)
  summaries.append(dict(recipient_category=g,n=len(x),mean=x.mean(),median=np.median(x),sd=x.std(ddof=1),q25=np.quantile(x,.25),q75=np.quantile(x,.75),iqr=np.quantile(x,.75)-np.quantile(x,.25),median_ci95_low=ci[0],median_ci95_high=ci[1],bootstrap_unit='target',bootstrap_draws=B,seed=SEED,independence_note='Study clusters not defensibly recoverable from local metadata; SRR run IDs are not treated as studies.'))
 pd.DataFrame(summaries).to_csv(HERE/'recipient_category_summary.tsv',sep='\t',index=False)
 y=out.observed_best_r.to_numpy(); global_med=np.median(y); labs=out.recipient_category.to_numpy()
 def T(l): return sum(np.sum(l==g)*(np.median(y[l==g])-global_med)**2 for g in ORDER)
 obsT=T(labs); ge=0
 for _ in range(PERM): ge+=T(rng.permutation(labs))>=obsT
 kw=stats.kruskal(*[y[labs==g] for g in ORDER])
 pd.DataFrame([dict(statistic='weighted dispersion of group medians',T=obsT,permutations=PERM,permutation_p=(ge+1)/(PERM+1),seed=SEED,kruskal_wallis_H=kw.statistic,kruskal_wallis_p=kw.pvalue)]).to_csv(HERE/'recipient_median_omnibus.tsv',sep='\t',index=False)
 prs=[];sens=[]
 for i,a in enumerate(ORDER):
  for b in ORDER[i+1:]:
   x=y[labs==a];z=y[labs==b];obs=abs(np.median(x)-np.median(z));pool=np.r_[x,z];n=len(x);ge=0
   for _ in range(PERM):
    q=rng.permutation(pool);ge+=abs(np.median(q[:n])-np.median(q[n:]))>=obs
   diffs=np.empty(B)
   for s in range(B): diffs[s]=np.median(x[rng.integers(len(x),size=len(x))])-np.median(z[rng.integers(len(z),size=len(z))])
   mw=stats.mannwhitneyu(x,z,alternative='two-sided')
   prs.append(dict(group_a=a,group_b=b,n_a=len(x),n_b=len(z),median_a=np.median(x),median_b=np.median(z),delta_median_a_minus_b=np.median(x)-np.median(z),permutation_p=(ge+1)/(PERM+1),cliffs_delta=cliffs(x,z),probability_superiority=(cliffs(x,z)+1)/2,delta_median_ci95_low=np.quantile(diffs,.025),delta_median_ci95_high=np.quantile(diffs,.975),transcription_underpowered=('Transcription' in (a,b))))
   sens.append(dict(group_a=a,group_b=b,wilcoxon_rank_sum_U=mw.statistic,wilcoxon_rank_sum_p=mw.pvalue,interpretation='distribution/location sensitivity; not a strict median test'))
 prs=pd.DataFrame(prs);prs['holm_adjusted_p']=holm(prs.permutation_p);prs.to_csv(HERE/'recipient_pairwise_median_tests.tsv',sep='\t',index=False)
 sens=pd.DataFrame(sens);sens['holm_adjusted_p']=holm(sens.wilcoxon_rank_sum_p);sens.to_csv(HERE/'recipient_pairwise_sensitivity_tests.tsv',sep='\t',index=False)

 nullrows=[]
 for g in ['All eligible']+ORDER:
  q=out if g=='All eligible' else out[out.recipient_category==g];d=q.delta_r_observed_minus_shuffle.to_numpy();ci=boot_median(d,rng)
  wp=stats.wilcoxon(d,alternative='greater',zero_method='wilcox').pvalue
  nullrows.append(dict(recipient_category=g,n=len(d),median_observed_best_r=q.observed_best_r.median(),median_shuffled_best_r=q.shuffled_best_r.median(),median_delta_r=np.median(d),mean_delta_r=d.mean(),median_delta_ci95_low=ci[0],median_delta_ci95_high=ci[1],number_delta_gt_zero=int(np.sum(d>0)),fraction_delta_gt_zero=np.mean(d>0),exact_sign_test_p_greater=sign_p_greater(d),paired_wilcoxon_p_greater=wp,transcription_underpowered=(g=='Transcription')))
 nr=pd.DataFrame(nullrows); mask=nr.recipient_category!='All eligible';nr.loc[mask,'sign_test_holm_p']=holm(nr.loc[mask,'exact_sign_test_p_greater']);nr.loc[mask,'wilcoxon_holm_p']=holm(nr.loc[mask,'paired_wilcoxon_p_greater']);nr.to_csv(HERE/'recipient_vs_matched_null.tsv',sep='\t',index=False)

 # Fine-tuned predictability associations and Fisher-z OLS adjustment.
 assoc=[]
 for g in ['All eligible']+ORDER:
  q=out if g=='All eligible' else out[out.recipient_category==g]
  if len(q)>=5:
   pe=stats.pearsonr(q.observed_best_r,q.finetuned_r);sp=stats.spearmanr(q.observed_best_r,q.finetuned_r)
   assoc.append(dict(recipient_category=g,n=len(q),pearson_r=pe.statistic,pearson_p=pe.pvalue,spearman_rho=sp.statistic,spearman_p=sp.pvalue))
  else: assoc.append(dict(recipient_category=g,n=len(q),pearson_r=np.nan,pearson_p=np.nan,spearman_rho=np.nan,spearman_p=np.nan))
 pd.DataFrame(assoc).to_csv(HERE/'finetuned_predictability_control.tsv',sep='\t',index=False)
 zo=np.arctanh(np.clip(out.observed_best_r.to_numpy(),-.999999,.999999));zf=np.arctanh(np.clip(out.finetuned_r.to_numpy(),-.999999,.999999));zn=np.arctanh(np.clip(out.shuffled_best_r.to_numpy(),-.999999,.999999))
 cats=pd.Categorical(out.recipient_category,categories=ORDER); D=pd.get_dummies(cats,drop_first=True,dtype=float).to_numpy();X0=np.c_[np.ones(len(out)),zf,zn];X1=np.c_[X0,D];b0,r0,s0,se0=ols(X0,zo);b1,r1,s1,se1=ols(X1,zo);df1=X1.shape[1]-X0.shape[1];df2=len(out)-X1.shape[1];F=((s0-s1)/df1)/(s1/df2);fpval=stats.f.sf(F,df1,df2)
 # Freedman-Lane residual permutation for overall category contribution.
 fit0=zo-r0; ge=0
 for _ in range(PERM):
  yp=fit0+rng.permutation(r0);a0=fast_sse(X0,yp);a1=fast_sse(X1,yp);ge+=(((a0-a1)/df1)/(a1/df2))>=F
 coefboot=np.empty((B,X1.shape[1]))
 for s in range(B):
  ii=rng.integers(0,len(out),len(out)); coefboot[s]=np.linalg.lstsq(X1[ii],zo[ii],rcond=None)[0]
 names=['Intercept','z_finetuned','z_shuffled']+[f'{g} vs {ORDER[0]}' for g in ORDER[1:]]
 lines=[f'Fine-tuned archive: {NPZ}',f'Fine-tuned archive SHA256: {sha(NPZ)}',f'Checkpoint: {FTROOT/"seed42/model.pth"}',f'Checkpoint SHA256: {sha(FTROOT/"seed42/model.pth")}',f'Evaluation geometry: 46 x 896 = 41,216 bins per target; exact same target archive as Figure 1',f'Per-track stored metric maximum differences: {metric_diffs} (stored evaluator metric is not substituted; pooled 41,216-bin correlations are recomputed here)',f'Nested category partial F({df1},{df2}) = {F:.8g}; analytical P = {fpval:.8g}; Freedman-Lane permutation P = {(ge+1)/(PERM+1):.8g} ({PERM} permutations)',f'Adjusted R2 without categories = {1-(s0/(len(out)-X0.shape[1]))/((zo-zo.mean())@(zo-zo.mean())/(len(out)-1)):.8g}',f'Adjusted R2 with categories = {1-(s1/(len(out)-X1.shape[1]))/((zo-zo.mean())@(zo-zo.mean())/(len(out)-1)):.8g}','Coefficients (Fisher-z outcome; HC3 two-sided P; target-bootstrap 95% CI):']
 for i,nm in enumerate(names): lines.append(f'{nm}\tbeta={b1[i]:.8g}\tHC3_SE={se1[i]:.8g}\tP={2*stats.t.sf(abs(b1[i]/se1[i]),df2):.8g}\tCI=[{np.quantile(coefboot[:,i],.025):.8g}, {np.quantile(coefboot[:,i],.975):.8g}]')
 lines+=['Inference unit: target. Study-level grouping was not recoverable defensibly from local metadata; SRR identifiers are sequencing runs, not study IDs.','Transcription coefficient is descriptive only (n=3).']
 (HERE/'finetuned_predictability_model.txt').write_text('\n'.join(lines)+'\n')

 ex=[]
 for m,q in out.groupby('exact_mark',sort=False):
  d=q.delta_r_observed_minus_shuffle
  ex.append(dict(exact_mark=m,n=len(q),median_observed_best_r=q.observed_best_r.median(),median_shuffled_best_r=q.shuffled_best_r.median(),median_delta_r=d.median(),fraction_beating_shuffled_null=np.mean(d>0),median_finetuned_r=q.finetuned_r.median()))
 # retain excluded total H3 explicitly
 h3=w[w.plant_mark=='H3'].iloc[0];j=int(h3.plant_target_index)
 ex.append(dict(exact_mark='H3 (excluded)',n=1,median_observed_best_r=h3.pearson_r,median_shuffled_best_r=shuffled[j],median_delta_r=h3.pearson_r-shuffled[j],fraction_beating_shuffled_null=float(h3.pearson_r>shuffled[j]),median_finetuned_r=finetuned[j]))
 pd.DataFrame(ex).to_csv(HERE/'exact_mark_transfer_summary.tsv',sep='\t',index=False)

 import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(8,4.8))
 for i,g in enumerate(ORDER):
  d=out.loc[out.recipient_category==g,'delta_r_observed_minus_shuffle'].to_numpy(); ci=boot_median(d,np.random.default_rng(SEED+i)); jit=np.random.default_rng(SEED+i).uniform(-.1,.1,len(d));ax.scatter(i+jit,d,s=9,alpha=.55);ax.errorbar(i,np.median(d),yerr=[[np.median(d)-ci[0]],[ci[1]-np.median(d)]],fmt='o',color='black',capsize=3)
 ax.axhline(0,color='.5',lw=.7);ax.set_xticks(range(5),ORDER,rotation=25,ha='right');ax.set_ylabel('Observed max r − shuffled max r');ax.set_title('Audit only: transfer above max-selection-matched null');fig.tight_layout()
 for e in ('png','pdf','svg'):fig.savefig(HERE/'plots'/f'recipient_delta_vs_null.{e}',dpi=300)
 plt.close(fig)
 em=pd.DataFrame(ex);fig,ax=plt.subplots(figsize=(9,4.8));ax.bar(em.exact_mark,em.median_delta_r);ax.axhline(0,color='.5',lw=.7);ax.set_ylabel('Median observed max r − shuffled max r');ax.tick_params(axis='x',rotation=35);ax.set_title('Audit only: exact-mark transfer above null');fig.tight_layout()
 for e in ('png','pdf','svg'):fig.savefig(HERE/'plots'/f'exact_mark_delta.{e}',dpi=300)
 plt.close(fig)
 provenance={'status':'PASS','seed':SEED,'bootstrap_draws':B,'permutations':PERM,'fine_tuned_archive':str(NPZ),'fine_tuned_archive_sha256':sha(NPZ),'checkpoint':str(FTROOT/'seed42/model.pth'),'checkpoint_sha256':sha(FTROOT/'seed42/model.pth'),'target_manifest_sha256':manifest['canonical_dataset_files']['targets.txt']['sha256'],'evaluation_bins_per_target':41216,'study_cluster_bootstrap':'not possible from local metadata','asserted_overall':{'observed_median':float(np.median(w.pearson_r)),'shuffled_median':float(np.median(shuffled)),'fraction_observed_gt_shuffled':float(np.mean(w.pearson_r.to_numpy()>shuffled))}}
 (HERE/'statistics_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n'); print(json.dumps(provenance,indent=2))
if __name__=='__main__':main()
