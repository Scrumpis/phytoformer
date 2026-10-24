from pathlib import Path
import numpy as np,pandas as pd,json
r=Path(__file__).resolve().parents[1];src=r/'source_data'
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
b=read(src/'fig1_best_matches_by_plant_category.tsv');o=read(src/'fig1_pairwise_metrics.tsv');z=read(src/'fig1_shuffled_pairwise_metrics.tsv')
cats=['Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription'];counts=[56,11,64,41,3]
rows=[];bins=[];raw=[]
edges=np.arange(-.30,.4500001,.01)
for cat,n in zip(cats,counts):
 sub=b[b.plant_category==cat];assert len(sub)==n
 vals=[z[z.targ_idx.isin(sub.plant_target_index)].pearson.to_numpy(),o[o.targ_idx.isin(sub.plant_target_index)].pearson.to_numpy(),sub.best_pearson.to_numpy()]
 for kind,v in zip(['Shuffled','All comparisons','Best matches'],vals):
  expected=n if kind=='Best matches' else n*5313
  assert len(v)==expected and np.isfinite(v).all()
  q05,q25,q50,q75,q95=np.quantile(v,[.05,.25,.5,.75,.95])
  rows.append(dict(category=cat,distribution=kind,n=len(v),mean=v.mean(),median=q50,sd=v.std(ddof=0),q25=q25,q75=q75,iqr=q75-q25,p05=q05,p95=q95))
  h,_=np.histogram(v,bins=edges);assert h.sum()==len(v)
  for j,c in enumerate(h):bins.append(dict(category=cat,distribution=kind,bin=j,left=edges[j],right=edges[j+1],center=(edges[j]+edges[j+1])/2,count=int(c)))
  if kind=='Best matches':
   for idx,x in zip(sub.plant_target_index,v):raw.append(dict(category=cat,plant_target_index=idx,pearson=x,bin=int(np.searchsorted(edges,x,side='right')-1)))
pd.DataFrame(rows).to_csv(r/'distribution_statistics.tsv',sep='\t',index=False)
pd.DataFrame(bins).to_csv(r/'bin_counts.tsv',sep='\t',index=False)
pd.DataFrame(raw).to_csv(r/'best_values.tsv',sep='\t',index=False)
print(pd.DataFrame(rows).to_string(index=False))
print(pd.DataFrame(bins).groupby('distribution')['count'].max())
