#!/usr/bin/env python3
"""Small deterministic postprocessor for coherence and headline summaries."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--tensor',required=True); ap.add_argument('--manifest',required=True); ap.add_argument('--audit-dir',required=True); a=ap.parse_args()
 out=Path(a.audit_dir); m=pd.read_csv(a.manifest,sep='\t'); m['assay']=m.description.str.split(':').str[0].str.upper()
 def mark(s):
  u=s.upper()
  for z in ('H3K27ME3','H3K4ME3','H3K36ME3','H3K27AC','H3K9AC','H3K4ME1','H2AZ','H2A.Z'):
   if z in u:return 'H2AZ' if z=='H2A.Z' else z
  return 'OTHER'
 m['mark']=m.description.map(mark); ci=np.where(m.assay.eq('CHIP'))[0]; x=np.load(a.tensor,mmap_mode='r')[:,:,ci]; rows=[]
 for t in (64,128,256,384,608):
  for local,ti in enumerate(ci):
   z=np.asarray(x[:,:,local]); hit=z>t; n=hit.sum(); same=[j for j,u in enumerate(ci) if j!=local and m.iloc[u]['mark']==m.iloc[ti]['mark']]
   recurrence=np.max(np.asarray(x[:,:,same]),axis=2)>t if same else np.zeros_like(hit)
   left=np.zeros_like(hit);right=np.zeros_like(hit);left[:,1:]=z[:,:-1]>0;right[:,:-1]=z[:,1:]>0
   rows.append(dict(threshold=t,track_index=ti,identifier=m.iloc[ti].identifier,mark=m.iloc[ti]['mark'],bins_above=n,
    neighbor_positive_fraction=np.sum(hit&(left|right))/n if n else np.nan,isolated_fraction=np.sum(hit&~(left|right))/n if n else np.nan,
    recurs_in_another_same_mark_track=np.sum(hit&recurrence)/n if n else np.nan,n_other_same_mark_tracks=len(same)))
 pd.DataFrame(rows).to_csv(out/'chip_biological_coherence.tsv',sep='\t',index=False)
 # Derived compact summaries are deliberately regenerated from primary tables.
 p=pd.read_csv(out/'chip_prediction_sensitivity.tsv',sep='\t'); p.groupby(['threshold','scope']).agg(n_tracks=('track_index','nunique'),mean_pearson=('pearson','mean'),median_pearson=('pearson','median'),mean_spearman=('spearman','mean'),median_spearman=('spearman','median'),mean_delta_pearson_vs64=('delta_pearson_vs64','mean')).reset_index().to_csv(out/'chip_prediction_summary.tsv',sep='\t',index=False)
 z=pd.read_csv(out/'chip_zero_shot_sensitivity.tsv',sep='\t'); z=z[z.row_type.eq('track')]; z.groupby(['threshold','mark']).agg(n=('identifier','size'),mean_best=('best_match_pearson','mean'),median_best=('best_match_pearson','median'),mean_delta=('delta_best_match_vs64','mean'),identity_change=('identity_changed_vs64','mean')).reset_index().to_csv(out/'chip_zero_shot_mark_summary.tsv',sep='\t',index=False)
if __name__=='__main__':main()
