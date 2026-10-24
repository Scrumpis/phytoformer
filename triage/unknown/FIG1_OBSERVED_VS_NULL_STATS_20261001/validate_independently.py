from pathlib import Path
import math,json,hashlib
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parent;repo=R.parent
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
src=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data')
s=read(R/'OVERALL_OBSERVED_VS_NULL_STATS.tsv').iloc[0]
def quantile_sorted(a,p):
 x=(len(a)-1)*p;lo=math.floor(x);hi=math.ceil(x)
 return a[lo]+(a[hi]-a[lo])*(x-lo)
for prefix,f in [('observed','fig1_pairwise_metrics.tsv'),('shuffled','fig1_shuffled_pairwise_metrics.tsv')]:
 v=read(src/f).pearson.to_numpy();n=len(v);mean=math.fsum(v)/n;variance=math.fsum((float(x)-mean)**2 for x in v)/n
 assert n==s[prefix+'_N']==935088
 assert math.isclose(mean,s[prefix+'_mean'],rel_tol=1e-14,abs_tol=1e-16)
 assert math.isclose(variance,s[prefix+'_variance'],rel_tol=1e-14,abs_tol=1e-16)
 a=sorted(v)
 for field,p in [('q05',.05),('q25',.25),('median',.5),('q75',.75),('q95',.95)]:assert math.isclose(quantile_sorted(a,p),s[prefix+'_'+field],rel_tol=1e-14,abs_tol=1e-16)
 for key,t in [('0',0),('005',.05),('010',.1),('020',.2)]:assert sum(float(x)>t for x in v)==s[prefix+'_count_gt_'+key]
# Check all 15 summaries against previously validated current-candidate tables, not newly generated self-references.
new=read(R/'CATEGORY_DISTRIBUTIONS_LONG.tsv');old=read(repo/'publication_figures_20261001_fig1c_larger_wider_v1/distribution_statistics.tsv')
labels={'Active histone':'Active-associated histone marks','H2A.Z':'H2A.Z','Accessibility':'Accessibility','Repressive histone':'H3K27me3','Transcription':'Transcription'}
for row in new.itertuples():
 distribution='All comparisons' if row.distribution=='Observed' else row.distribution
 o=old[(old.category==labels[row.category])&(old.distribution==distribution)].iloc[0]
 assert row.N==o.n
 for k,oldk in [('mean','mean'),('median','median'),('sd','sd'),('IQR','iqr'),('q05','p05'),('q95','p95')]:assert math.isclose(getattr(row,k),o[oldk],rel_tol=1e-13,abs_tol=1e-16)
result=dict(status='PASS',independent_fsum_mean_and_population_variance=True,independent_sorted_quantile_interpolation=True,strict_tail_counts=True,all_15_summaries_match_preexisting_candidate=True)
(R/'INDEPENDENT_VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
