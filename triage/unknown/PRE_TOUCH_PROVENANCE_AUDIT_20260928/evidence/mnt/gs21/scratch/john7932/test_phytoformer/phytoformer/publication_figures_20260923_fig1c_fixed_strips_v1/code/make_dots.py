from pathlib import Path
import pandas as pd
r=Path(__file__).resolve().parents[1]
h=pd.read_csv(r/'bin_counts.tsv',sep='\t',float_precision='round_trip');raw=pd.read_csv(r/'best_values.tsv',sep='\t',float_precision='round_trip')
cats=raw.category.drop_duplicates().tolist();kinds=['Shuffled','All comparisons','Best matches'];out=[]
for i,cat in enumerate(cats):
 for j,kind in enumerate(kinds):
  base=5-i+[.62,.31,0][j]
  for row in h[(h.category==cat)&(h.distribution==kind)].itertuples():
   if kind=='Best matches':
    vals=raw[(raw.category==cat)&(raw.bin==row.bin)]
    for stack,v in enumerate(vals.itertuples()):out.append(dict(category=cat,distribution=kind,bin=row.bin,x=v.pearson if cat=='Transcription' else row.center,y=base+stack*.03,alpha=1.,mass=1.,plant_target_index=v.plant_target_index))
   else:
    full,rem=divmod(row.count,20000)
    for stack in range(full+(rem>0)):
     mass=20000 if stack<full else rem
     out.append(dict(category=cat,distribution=kind,bin=row.bin,x=row.center,y=base+stack*.03,alpha=mass/20000,mass=mass,plant_target_index=-1))
pd.DataFrame(out).to_csv(r/'plotted_dots.tsv',sep='\t',index=False)
print('Rendered dots:',len(out))
