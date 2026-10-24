from pathlib import Path
import numpy as np,pandas as pd
r=Path(__file__).resolve().parents[1];src=r/'source_data'
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
b=read(src/'fig1_best_matches_by_plant_category.tsv');o=read(src/'fig1_pairwise_metrics.tsv');z=read(src/'fig1_shuffled_pairwise_metrics.tsv');stats=read(r/'distribution_statistics.tsv')
cats=['Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription'];counts=[56,11,64,41,3];out=[]
probs=(np.arange(100)+.5)/100
for i,(cat,n) in enumerate(zip(cats,counts)):
 sub=b[b.plant_category==cat];assert len(sub)==n
 vals=[z[z.targ_idx.isin(sub.plant_target_index)].pearson.to_numpy(),o[o.targ_idx.isin(sub.plant_target_index)].pearson.to_numpy(),sub.best_pearson.to_numpy()]
 for j,(kind,v) in enumerate(zip(['Shuffled','All comparisons','Best matches'],vals)):
  s=stats[(stats.category==cat)&(stats.distribution==kind)].iloc[0]
  q=np.quantile(v,[.05,.25,.5,.75,.95]);assert len(v)==s.n
  assert np.allclose([v.mean(),q[2],v.std(),q[3]-q[1],q[0],q[4]],[s['mean'],s['median'],s.sd,s.iqr,s.p05,s.p95],rtol=1e-13,atol=1e-15)
  y=5-i+[.17,0,-.17][j]
  if j<2:
   for p,x in zip(probs,np.quantile(v,probs,method='linear')):out.append(dict(category=cat,distribution=kind,x=x,y=y,probability=p,plant_target_index=-1,source_n=len(v)))
  else:
   # Tiny visibility offsets are deterministic and independent of local count/density.
   offsets=np.array([-.045,0,.045]) if n==3 else (((np.arange(n)+1)*.61803398875)%1-.5)*.06
   for idx,x,offset in zip(sub.plant_target_index,v,offsets):out.append(dict(category=cat,distribution=kind,x=x,y=y+offset,probability=np.nan,plant_target_index=int(idx),source_n=len(v)))
pd.DataFrame(out).to_csv(r/'plotted_quantile_and_raw_dots.tsv',sep='\t',index=False)
print('PASS: 1,000 quantile dots + 175 raw best matches; all 15 preserved summaries reproduced.')
