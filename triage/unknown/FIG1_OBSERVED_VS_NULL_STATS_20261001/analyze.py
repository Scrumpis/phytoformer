"""Read-only canonical-data analysis; writes only beside this script. No figure generation."""
from pathlib import Path
import hashlib,json,sys,subprocess
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parent; REPO=R.parent
SRC=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data')
CAND=REPO/'publication_figures_20261001_fig1c_larger_wider_v1'
OLD=REPO/'publication_figures_20260914_fig1_collaborator_v1'
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(8<<20),b''):h.update(chunk)
 return h.hexdigest()
protected=list(SRC.iterdir())+[p for p in CAND.rglob('*') if p.is_file()]+[SRC.parent/f'Fig1.{e}' for e in ['svg','pdf','png']]
protected=[p for p in protected if p.is_file() and p.name!='.uuid']
before={str(p):sha(p) for p in protected}
mat={}
for k,f in [('Observed','fig1_pairwise_metrics.tsv'),('Shuffled','fig1_shuffled_pairwise_metrics.tsv')]:
 t=read(SRC/f)
 assert len(t)==935088 and not t.duplicated(['targ_idx','pred_idx']).any()
 assert set(t.targ_idx)==set(range(176)) and set(t.pred_idx)==set(range(5313))
 a=t.pivot(index='targ_idx',columns='pred_idx',values='pearson').to_numpy()
 assert a.shape==(176,5313) and np.isfinite(a).all()
 mat[k]=a
assert np.array_equal(mat['Observed'],np.load(SRC/'fig1_pearson_matrix.npy').T)
assert np.array_equal(mat['Shuffled'],np.load(REPO/'publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy').T)
best=read(SRC/'fig1_best_matches_by_plant_category.tsv').sort_values('plant_target_index')
nullbest=read(SRC/'fig1_shuffled_best_matches.tsv').sort_values('plant_target_index')
assert best.plant_target_index.tolist()==nullbest.plant_target_index.tolist()==list(range(176))
assert best.plant_identifier.tolist()==nullbest.plant_identifier.tolist()
assert np.array_equal(mat['Observed'].max(1),best.best_pearson)
assert np.array_equal(mat['Observed'].argmax(1),best.human_pred_index)
assert np.array_equal(mat['Shuffled'].max(1),nullbest.shuffled_best_pearson)
ORDER=['Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription']
LABELS=['Active histone','H2A.Z','Accessibility','Repressive histone','Transcription']
assert best.loc[~best.plant_category.isin(ORDER),'plant_identifier'].tolist()==['SRR9119433_avg2']
def stats(v):
 v=np.asarray(v).ravel();q=np.quantile(v,[.05,.25,.5,.75,.95],method='linear')
 s=dict(N=len(v),mean=v.mean(),median=q[2],sd=v.std(ddof=0),variance=v.var(ddof=0),q05=q[0],q25=q[1],q75=q[3],q95=q[4],IQR=q[3]-q[1])
 for t,key in [(0,'0'),(.05,'005'),(.1,'010'),(.2,'020')]:s['count_gt_'+key]=int((v>t).sum());s['proportion_gt_'+key]=float((v>t).mean())
 return s
def effects(o,z):
 return dict(delta_mean=o['mean']-z['mean'],delta_median=o['median']-z['median'],delta_variance=o['variance']-z['variance'],variance_ratio=o['variance']/z['variance'],SD_ratio=o['sd']/z['sd'],IQR_ratio=o['IQR']/z['IQR'])
over={k:stats(v) for k,v in mat.items()};ef=effects(over['Observed'],over['Shuffled'])
wide={**{'observed_'+k:v for k,v in over['Observed'].items()},**{'shuffled_'+k:v for k,v in over['Shuffled'].items()},**ef,'variance_ddof':0}
pd.DataFrame([wide]).to_csv(R/'OVERALL_OBSERVED_VS_NULL_STATS.tsv',sep='\t',index=False)
rows=[];long=[]
for cat,label,n in zip(ORDER,LABELS,[56,11,64,41,3]):
 idx=np.flatnonzero(best.plant_category==cat);assert len(idx)==n
 o=stats(mat['Observed'][idx]);z=stats(mat['Shuffled'][idx]);assert o['N']==z['N']==n*5313
 rows.append(dict(category=label,canonical_category=cat,n_plant_datasets=n,**{'observed_'+k:v for k,v in o.items()},**{'shuffled_'+k:v for k,v in z.items()},**effects(o,z),best_match_N=n,best_match_median=float(np.median(best.best_pearson.to_numpy()[idx])),shuffled_best_match_median=float(np.median(nullbest.shuffled_best_pearson.to_numpy()[idx]))))
 for k,v in [('Observed',o),('Shuffled',z),('Best matches',stats(best.best_pearson.to_numpy()[idx]))]:long.append(dict(category=label,distribution=k,**v))
pd.DataFrame(rows).to_csv(R/'CATEGORY_OBSERVED_VS_NULL_STATS.tsv',sep='\t',index=False)
pd.DataFrame(long).to_csv(R/'CATEGORY_DISTRIBUTIONS_LONG.tsv',sep='\t',index=False)
# Tail diagnostics: exact additive contributions to population variance around each distribution's own mean.
diag=[];bins=[]
for k,a in mat.items():
 v=a.ravel();m=v.mean();var=v.var();q=np.quantile(v,[.05,.5,.95]);central=v[(v>=q[0])&(v<=q[2])]
 diag.append(dict(distribution=k,N=len(v),fraction_lt_minus_010=float((v<-.1).mean()),fraction_lt_minus_020=float((v<-.2).mean()),median_minus_p05=q[1]-q[0],p95_minus_median=q[2]-q[1],p95_p05_width=q[2]-q[0],central90_N=len(central),central90_variance=central.var(),skewness=float(np.mean(((v-m)/v.std())**3)),positive_side_variance_share=float(np.mean(np.where(v>m,(v-m)**2,0))/var)))
 for label,mask in [('r < -0.1',v<-.1),('-0.1 <= r <= 0.1',(v>=-.1)&(v<=.1)),('r > 0.1',v>.1)]:
  contribution=np.sum((v[mask]-m)**2)/len(v)
  bins.append(dict(distribution=k,region=label,N_region=int(mask.sum()),N_total=len(v),variance_contribution=contribution,share_of_total_variance=contribution/var))
 assert np.isclose(sum(x['variance_contribution'] for x in bins if x['distribution']==k),var,rtol=1e-14)
pd.DataFrame(diag).to_csv(R/'TAIL_DIAGNOSTICS.tsv',sep='\t',index=False)
pd.DataFrame(bins).to_csv(R/'VARIANCE_DECOMPOSITION.tsv',sep='\t',index=False)
# Recheck prior descriptive results and reuse, rather than replace, existing block-bootstrap output.
old=read(OLD/'overall_statistics.tsv')
for k in mat:
 row=old[old.distribution==k].iloc[0]
 for field in ['mean','median','sd','variance','q25','q75']:assert np.isclose(over[k][field],row[field],rtol=1e-13,atol=1e-16)
existing=json.loads((OLD/'effect_sizes.json').read_text())
assert np.isclose(ef['delta_mean'],existing['delta_mean'],rtol=1e-13)
assert np.isclose(ef['variance_ratio'],existing['variance_ratio'],rtol=1e-13)
boot=read(OLD/'bootstrap_replicates.tsv');assert len(boot)==10000
for key in ['delta_mean','variance_ratio']:assert np.allclose(np.quantile(boot[key],[.025,.975]),existing[key+'_ci'],rtol=1e-13)
(R/'EXISTING_BLOCK_BOOTSTRAP.json').write_text(json.dumps(dict(source=str(OLD/'effect_sizes.json'),replicates_source=str(OLD/'bootstrap_replicates.tsv'),reused_not_reestimated=True,**existing),indent=2)+'\n')
claims=[]
def claim(name,reported,value,N,digits=None,unit='r',note=''):
 matched=int(value)==int(reported) if digits is None else round(float(value),digits)==float(reported)
 claims.append(dict(claim=name,reported=reported,recomputed=value,N=N,unit=unit,status='PASS' if matched else 'DISCREPANCY',explanation=note or ('Exact count' if digits is None else f'Agrees at {digits} decimal places')))
claim('pairwise correlations',935088,mat['Observed'].size,935088,unit='count')
claim('overall observed median',.025,over['Observed']['median'],935088,3)
claim('observed comparisons > 0.1',9.37,100*over['Observed']['proportion_gt_010'],935088,2,'percent')
claim('shuffled comparisons > 0.1',.009,100*over['Shuffled']['proportion_gt_010'],935088,3,'percent')
claim('observed best-match median',.196,best.best_pearson.median(),176,3)
claim('shuffled best-match median',.053,nullbest.shuffled_best_pearson.median(),176,3)
claim('targets observed best > 0.1',89.2,100*np.mean(best.best_pearson>.1),176,1,'percent','157/176; one maximum per target')
claim('observed maxima > matched shuffled maxima',93.2,100*np.mean(best.best_pearson.to_numpy()>nullbest.shuffled_best_pearson.to_numpy()),176,1,'percent','164/176; paired by plant target index')
for row,rounded in zip(rows,[.226,.210,.172,.164,.102]):claim(row['category']+' best-match median',rounded,row['best_match_median'],row['best_match_N'],3)
# Reproduce ONLY the existing omnibus procedure from canonical maxima. Consume the historical
# 50,000 within-category bootstrap draws to recover its shared RNG state; no new inference framework.
t=best[best.plant_category.isin(ORDER)].copy();y=t.best_pearson.to_numpy();labs=t.plant_category.to_numpy()
hist=read(REPO/'audit/fig1c_stats/target_level_transfer.tsv').sort_values('plant_index')
assert np.array_equal(t.plant_target_index,hist.plant_index)
assert np.array_equal(labs,hist.recipient_category)
assert np.allclose(y,hist.observed_best_r,rtol=0,atol=2e-16)
rng=np.random.default_rng(20260904)
for g in ORDER:
 n=int((labs==g).sum())
 for s in range(0,50000,2000):rng.integers(0,n,(min(2000,50000-s),n))
globalmedian=np.median(y)
def T(l):return sum(np.sum(l==g)*(np.median(y[l==g])-globalmedian)**2 for g in ORDER)
obsT=T(labs);ge=0
for i in range(100000):ge+=T(rng.permutation(labs))>=obsT
p=(ge+1)/100001
stored=read(REPO/'audit/fig1c_stats/recipient_median_omnibus.tsv').iloc[0]
assert np.isclose(obsT,stored['T'],rtol=1e-13) and p==stored.permutation_p
claims.append(dict(claim='category median omnibus permutation P',reported=5e-5,recomputed=p,N=175,unit='P',status='PASS',explanation=f'100000 target-label permutations, seed 20260904; {ge} exceedances, plus-one correction; rounds to 5.0e-5. Preserved historical bootstrap RNG consumption.'))
pd.DataFrame(claims).to_csv(R/'CLAIM_VERIFICATION.tsv',sep='\t',index=False)
assert all(c['status']=='PASS' for c in claims)
(R/'OMNIBUS_REPRODUCTION.json').write_text(json.dumps(dict(statistic='sum n_g*(median_g-global_median)^2',T=obsT,permutations=100000,exceedances=int(ge),p=p,seed=20260904,N=175,historical_code=str(REPO/'audit/fig1c_stats/run_statistics.py'),historical_result=str(REPO/'audit/fig1c_stats/recipient_median_omnibus.tsv')),indent=2)+'\n')
assert all(sha(Path(p))==h for p,h in before.items())
(R/'PRESERVED_INPUT_AND_FIGURE_HASHES.json').write_text(json.dumps(before,indent=2)+'\n')
(R/'VALIDATION.json').write_text(json.dumps(dict(status='PASS',full_unique_pair_grid=True,exact_matrix_equality=True,exact_maxima=True,categories_unchanged=True,all_claims_verified=True,canonical_and_candidate_hashes_unchanged=True,ddof=0,quantiles='linear',python=sys.version,numpy=np.__version__,pandas=pd.__version__,git_branch=subprocess.check_output(['git','branch','--show-current'],text=True).strip(),git_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()),indent=2)+'\n')
print(json.dumps(wide,indent=2));print(pd.DataFrame(rows)[['category','delta_mean','delta_median','variance_ratio','IQR_ratio']].to_string(index=False));print(pd.DataFrame(diag).to_string(index=False));print(pd.DataFrame(bins).to_string(index=False));print('All claims PASS; omnibus p:',p,flush=True)
