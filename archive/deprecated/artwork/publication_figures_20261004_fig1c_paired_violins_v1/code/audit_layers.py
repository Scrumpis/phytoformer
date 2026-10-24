from pathlib import Path
import json, hashlib, xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
r=Path(__file__).resolve().parents[1]
parent=r.parent/'publication_figures_20260923_fig1c_fixed_strips_v1'
canonical=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data')
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
best=read(r/'source_data/fig1_best_matches_by_plant_category.tsv')
dots=read(r/'rendered_dot_coordinates.tsv')
arrays={k:read(r/'source_data'/f) for k,f in [('Shuffled','fig1_shuffled_pairwise_metrics.tsv'),('All comparisons','fig1_pairwise_metrics.tsv')]}
for f in ['fig1_best_matches_by_plant_category.tsv','fig1_shuffled_pairwise_metrics.tsv','fig1_pairwise_metrics.tsv']:
 assert (r/'source_data'/f).read_bytes()==(canonical/f).read_bytes()
for t in arrays.values():
 assert len(t)==935088 and not t.duplicated(['pred_idx','targ_idx']).any()
 assert set(t.pred_idx)==set(range(5313)) and t.targ_idx.nunique()==176
 assert (t.groupby('targ_idx').size()==5313).all() and np.isfinite(t.pearson).all()
maxima=arrays['All comparisons'].groupby('targ_idx').pearson.max()
assert np.array_equal(best.best_pearson.to_numpy(),maxima.loc[best.plant_target_index].to_numpy())
cats=['Active-associated histone marks','H2A.Z','Accessibility','H3K27me3','Transcription']
labels=['Active histone','H2A.Z','Accessibility','Repressive histone','Transcription']
rows=[]
for cat,label,n in zip(cats,labels,[56,11,64,41,3]):
 b=best[best.plant_category==cat];assert len(b)==n and b.plant_target_index.nunique()==n
 row={'category':label,'n_plant_datasets':n}
 for layer,prefix in [('Shuffled','gray'),('All comparisons','blue'),('Best matches','colored')]:
  v=b.best_pearson.to_numpy() if layer=='Best matches' else arrays[layer].loc[arrays[layer].targ_idx.isin(b.plant_target_index),'pearson'].to_numpy()
  rendered=dots[(dots.category==cat)&(dots.distribution==layer)]
  assert len(v)==(n if layer=='Best matches' else n*5313)
  expected=v if layer=='Best matches' else np.quantile(v,(np.arange(100)+.5)/100,method='linear')
  assert np.allclose(rendered.x,expected,rtol=0,atol=1e-15)
  assert rendered.y.nunique()==1
  row.update({prefix+'_underlying_N':len(v),prefix+'_plotted_N':len(rendered),prefix+'_median':float(np.median(v)),prefix+'_IQR':float(np.diff(np.quantile(v,[.25,.75]))[0])})
 rows.append(row)
pd.DataFrame(rows).to_csv(r/'GRAY_BLUE_BEST_AUDIT.tsv',sep='\t',index=False)
assert len({tuple(dots[(dots.category==c)&(dots.distribution=='Shuffled')].x) for c in cats})==5
geometry={}
for name,path in [('old',parent),('new',r)]:
 root=ET.parse(path/'Fig1.svg').getroot()
 axes=[]
 for e in root.iter():
  if e.tag.endswith('polyline'):
   p=e.get('points','').split()
   if len(p)==2:
    a,b=[list(map(float,x.split(','))) for x in p]
    if a[1]==b[1] and b[0]-a[0]>100:axes.append([a,b])
 assert len(axes)==4
 axis=axes[2];clips=[]
 for e in root.iter():
  if e.tag.endswith('clipPath'):
   for q in e:
    if q.tag.endswith('rect') and abs(float(q.get('x','0'))-axis[0][0])<.02 and abs(float(q.get('width','0'))-(axis[1][0]-axis[0][0]))<.02:clips.append(q.attrib)
 geometry[name]={'axes_abcd':axes,'panel_c_clip_rect':clips,'width_from_axis_endpoints':axis[1][0]-axis[0][0]}
for i in [0,1,3]:assert geometry['old']['axes_abcd'][i]==geometry['new']['axes_abcd'][i]
assert geometry['old']['axes_abcd'][2][1]==geometry['new']['axes_abcd'][2][1]
(r/'axis_geometry.json').write_text(json.dumps(geometry,indent=2)+'\n')
assert all((r/f'panels/Fig1{k}.svg').read_bytes()==(parent/f'panels/Fig1{k}.svg').read_bytes() for k in 'abd')
changed=[]
for p in sorted((r/'code').glob('*')):
 old=parent/'code'/p.name
 changed.append({'path':str(p),'relative_to_parent':'added' if not old.exists() else ('unchanged copy' if p.read_bytes()==old.read_bytes() else 'modified copy')})
(r/'code_changes.json').write_text(json.dumps(changed,indent=2)+'\n')
print(pd.DataFrame(rows).to_string(index=False))
print('PASS: canonical byte identity, complete pair grid, maxima, category membership, category-specific quantiles, actual rendering, preserved geometry.')
print('Transcription raw best matches:',best[best.plant_category=='Transcription'].best_pearson.tolist())
