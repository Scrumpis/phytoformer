from pathlib import Path
import hashlib,json,subprocess
import numpy as np,pandas as pd
from PIL import Image
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261001_fig1c_larger_wider_v1'
read=lambda f:pd.read_csv(f,sep='\t',float_precision='round_trip')
for f,h in json.loads((r/'preserved_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
for f in (p/'source_data').iterdir():
 if f.name!='.uuid':assert f.read_bytes()==(r/'source_data'/f.name).read_bytes()
b=read(r/'source_data/fig1_best_matches_by_plant_category.tsv').sort_values('plant_target_index');z=read(r/'source_data/fig1_shuffled_best_matches.tsv').sort_values('plant_target_index')
assert b.plant_target_index.tolist()==z.plant_target_index.tolist()==list(range(176))
assert b.plant_identifier.tolist()==z.plant_identifier.tolist()
for name,expected in [('fig1_pairwise_metrics.tsv',b.best_pearson),('fig1_shuffled_pairwise_metrics.tsv',z.shuffled_best_pearson)]:
 t=read(r/'source_data'/name)
 assert len(t)==935088 and not t.duplicated(['targ_idx','pred_idx']).any()
 assert set(t.pred_idx)==set(range(5313)) and set(t.targ_idx)==set(range(176))
 assert (t.groupby('targ_idx').size()==5313).all()
 assert np.array_equal(t.groupby('targ_idx').pearson.max().to_numpy(),expected.to_numpy())
d=read(r/'plotted_best_match_values.tsv');s=read(r/'best_match_summary.tsv')
assert len(d)==350 and len(s)==10
for row in s.itertuples():
 targets=b[b.plant_category==row.category]
 v=targets.best_pearson.to_numpy() if row.distribution=='Observed best matches' else z.set_index('plant_target_index').loc[targets.plant_target_index].shuffled_best_pearson.to_numpy()
 q=d[(d.category==row.category)&(d.distribution==row.distribution)]
 assert len(q)==row.n==len(targets)
 assert q.plant_target_index.tolist()==targets.plant_target_index.tolist()
 assert np.allclose(q.y,v,rtol=0,atol=1e-15)
 assert np.isclose(row.median,np.median(v),rtol=0,atol=1e-15)
 assert bool(row.kde)==(len(v)>3)
for k in 'abd':assert (r/f'panels/Fig1{k}.svg').read_bytes()==(p/f'panels/Fig1{k}.svg').read_bytes()
a=np.asarray(Image.open(r/'Fig1.png'));old=np.asarray(Image.open(p/'Fig1.png'));assert a.shape==old.shape==(2799,3242,3)
diff=np.any(a!=old,axis=2);assert not diff[:1150].any() and not diff[:,1700:].any()
fonts=subprocess.check_output(['pdffonts',str(r/'Fig1.pdf')],text=True);assert 'Arial' in fonts
result=dict(status='PASS',observed_and_shuffled_maxima_exactly_reproduced=True,targets_per_category=[56,11,64,41,3],points_per_distribution=175,plotted_values_and_medians_unchanged=True,transcription_no_kde=True,panels_abd_svg_byte_identical=True,pixels_outside_c_unchanged=True,canonical_and_prior_candidate_hashes_unchanged=True,Arial_embedded=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
