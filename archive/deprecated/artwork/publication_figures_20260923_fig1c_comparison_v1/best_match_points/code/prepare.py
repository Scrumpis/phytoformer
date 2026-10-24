from pathlib import Path
import hashlib,json,shutil,sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
CAN=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7')
SRC=CAN/'source_data'
NULL=Path('publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy').resolve()
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=list(SRC.iterdir())+list((CAN/'panels').glob('*.svg'))+[CAN/'Fig1.svg',CAN/'Fig1.pdf',CAN/'Fig1.png',NULL]
before={str(p):hashfile(p) for p in inputs}
assert not (ROOT/'source_data').exists()
shutil.copytree(SRC,ROOT/'source_data')
def read(p):return pd.read_csv(p,sep='\t',float_precision='round_trip')
def matrix(name):
 d=read(SRC/name)
 assert len(d)==5313*176 and not d.duplicated(['pred_idx','targ_idx']).any()
 assert set(d.pred_idx)==set(range(5313)) and set(d.targ_idx)==set(range(176))
 a=d.pivot(index='targ_idx',columns='pred_idx',values='pearson').to_numpy()
 assert a.shape==(176,5313) and np.isfinite(a).all()
 return a
obs=matrix('fig1_pairwise_metrics.tsv'); nul=matrix('fig1_shuffled_pairwise_metrics.tsv')
assert np.array_equal(obs,np.load(SRC/'fig1_pearson_matrix.npy').T)
assert np.array_equal(nul,np.load(NULL).T)
b=read(SRC/'fig1_best_matches_by_plant_category.tsv').sort_values('plant_target_index')
s=read(SRC/'fig1_shuffled_best_matches.tsv').sort_values('plant_target_index')
assert b.plant_target_index.tolist()==list(range(176)) and b.plant_identifier.is_unique
assert b.plant_identifier.tolist()==s.plant_identifier.tolist()
assert np.array_equal(obs.max(1),b.best_pearson) and np.array_equal(nul.max(1),s.shuffled_best_pearson)
assert np.array_equal(obs.argmax(1),b.human_pred_index)
assert np.median(obs)==0.02485463731785468
assert np.median(b.best_pearson)==0.19615490429706514
assert np.median(s.shuffled_best_pearson)==0.05306457051619304
cats=['Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription']
counts=[56,11,64,41,3]
excluded=b[~b.plant_category.isin(cats)]
assert excluded.plant_identifier.tolist()==['SRR9119433_avg2'] and excluded.plant_category.tolist()==['Total H3']
def stats(a):
 return dict(n=a.size,mean=float(a.mean()),median=float(np.median(a)),sd=float(a.std(ddof=0)),variance=float(a.var(ddof=0)),q25=float(np.quantile(a,.25)),q75=float(np.quantile(a,.75)),fraction_gt_01=float((a>.1).mean()),fraction_gt_02=float((a>.2).mean()))
overall=pd.DataFrame([dict(distribution=k,**stats(a)) for k,a in [('Observed',obs),('Shuffled',nul)]])
overall.to_csv(ROOT/'overall_statistics.tsv',sep='\t',index=False)
rows=[]
for cat,n in zip(cats,counts):
 ix=np.flatnonzero(b.plant_category==cat);assert len(ix)==n
 o=obs[ix];z=nul[ix];v=b.best_pearson.to_numpy()[ix];q=nul[ix].max(1)
 assert o.size==z.size==n*5313
 rows.append(dict(category=cat,n_tracks=n,n_observed=o.size,n_shuffled=z.size,observed_mean=o.mean(),observed_median=np.median(o),shuffled_mean=z.mean(),shuffled_median=np.median(z),best_mean=v.mean(),best_median=np.median(v),shuffled_best_median=np.median(q)))
pd.DataFrame(rows).to_csv(ROOT/'category_statistics.tsv',sep='\t',index=False)
b.assign(shuffled_best_pearson=nul.max(1)).to_csv(ROOT/'target_qc.tsv',sep='\t',index=False)
# Equal-size complete blocks: first/second moments exactly reproduce pooled population moments.
# Fixed center improves cancellation; observations are never treated as independent draws.
center=float(obs.mean());m=np.stack([a.mean(1) for a in (obs,nul)])
m2=np.stack([((a-center)**2).mean(1) for a in (obs,nul)])
rng=np.random.default_rng(20260914);idx=rng.integers(0,176,size=(10000,176))
bm=m[:,idx].mean(2);bv=m2[:,idx].mean(2)-(bm-center)**2
# Independent direct pooled calculation checks the block-moment implementation.
for j in range(3):
 for k,a in enumerate((obs,nul)):
  assert np.isclose(bm[k,j],a[idx[j]].mean(),rtol=1e-13,atol=1e-16)
  assert np.isclose(bv[k,j],a[idx[j]].var(),rtol=1e-13,atol=1e-16)
# Analytic fixture detects omission of between-track variation and unpaired grouping.
f=np.array([[0.,2.],[4.,6.]])
assert np.isclose((f*f).mean()-f.mean()**2,5.)
assert np.isclose(f[[1,1]].var(),1.)
boot=pd.DataFrame(dict(delta_mean=bm[0]-bm[1],variance_ratio=bv[0]/bv[1]))
boot.to_csv(ROOT/'bootstrap_replicates.tsv',sep='\t',index=False)
effect=dict(delta_mean=float(obs.mean()-nul.mean()),delta_variance=float(obs.var()-nul.var()),variance_ratio=float(obs.var()/nul.var()),sd_ratio=float(obs.std()/nul.std()),seed=20260914,replicates=10000,variance_ddof=0,ci_method='paired target-block percentile bootstrap',delta_mean_ci=np.quantile(boot.delta_mean,[.025,.975]).tolist(),variance_ratio_ci=np.quantile(boot.variance_ratio,[.025,.975]).tolist(),best_observed_gt_shuffled=float((obs.max(1)>nul.max(1)).mean()),best_observed_gt_01=float((obs.max(1)>.1).mean()))
(ROOT/'effect_sizes.json').write_text(json.dumps(effect,indent=2)+'\n')
assert all(hashfile(Path(p))==h for p,h in before.items())
(ROOT/'input_hashes.json').write_text(json.dumps(before,indent=2)+'\n')
(ROOT/'validation.json').write_text(json.dumps(dict(status='PASS',exact_matrix_tsv_equality=True,exact_best_hits=True,complete_unique_pairs=True,category_counts=counts,excluded_total_H3=excluded.plant_identifier.tolist(),bootstrap_direct_checks=6,source_hashes_unchanged=True,python=sys.version,numpy=np.__version__,pandas=pd.__version__),indent=2)+'\n')
print(overall.to_string(index=False));print(pd.DataFrame(rows).to_string(index=False));print(json.dumps(effect,indent=2))
