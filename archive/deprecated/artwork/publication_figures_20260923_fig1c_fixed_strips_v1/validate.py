from pathlib import Path
import json,hashlib,subprocess
import numpy as np,pandas as pd
from PIL import Image
r=Path(__file__).resolve().parent;b=r.parent/'publication_figures_20260914_fig1_collaborator_v1'
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
for manifest in [r/'preserved_hashes.json',r/'input_hashes.json']:
 for p,h in json.loads(manifest.read_text()).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
for p in (b/'source_data').iterdir():
 if p.name!='.uuid':assert p.read_bytes()==(r/'source_data'/p.name).read_bytes()
for f in ['overall_statistics.tsv','category_statistics.tsv','effect_sizes.json','target_qc.tsv','bootstrap_replicates.tsv']:assert (r/f).read_bytes()==(b/f).read_bytes()
old=r.parent/'publication_figures_20260923_fig1c_dots_v1'
assert (r/'distribution_statistics.tsv').read_bytes()==(old/'distribution_statistics.tsv').read_bytes()
for k in 'abd':assert (r/f'panels/Fig1{k}.svg').read_bytes()==(b/f'panels/Fig1{k}.svg').read_bytes()
d=read(r/'plotted_quantile_and_raw_dots.tsv');s=read(r/'distribution_statistics.tsv');best=read(r/'source_data/fig1_best_matches_by_plant_category.tsv');obs=read(r/'source_data/fig1_pairwise_metrics.tsv');nul=read(r/'source_data/fig1_shuffled_pairwise_metrics.tsv')
assert len(d)==1175
for row in s.itertuples():
 targets=best[best.plant_category==row.category]
 v=targets.best_pearson.to_numpy() if row.distribution=='Best matches' else (obs if row.distribution=='All comparisons' else nul).query('targ_idx in @targets.plant_target_index').pearson.to_numpy()
 q=np.percentile(v,[5,25,50,75,95]);assert len(v)==row.n
 assert np.allclose([row.mean,row.median,row.sd,row.q25,row.q75,row.iqr,row.p05,row.p95],[v.mean(),q[2],v.std(),q[1],q[3],q[3]-q[1],q[0],q[4]],rtol=1e-13,atol=1e-15)
 a=d[(d.category==row.category)&(d.distribution==row.distribution)]
 if row.distribution=='Best matches':
  assert a.plant_target_index.tolist()==targets.plant_target_index.tolist()
  assert np.array_equal(a.x,v)
 else:
  assert len(a)==100 and a.y.nunique()==1
  assert np.array_equal(a.probability,(np.arange(100)+.5)/100)
  # Independent sorted-array interpolation, not numpy.quantile.
  ordered=np.sort(v);pos=a.probability.to_numpy()*(len(v)-1);lo=np.floor(pos).astype(int);hi=np.ceil(pos).astype(int)
  expect=ordered[lo]+(ordered[hi]-ordered[lo])*(pos-lo)
  assert np.allclose(a.x,expect,rtol=0,atol=1e-15)
assert len(d[(d.category=='Transcription')&(d.distribution=='Best matches')])==3
axis=read(r/'axis_and_dot_qc.tsv').iloc[0];assert axis.dots==1175
assert np.allclose([axis.xmin,axis.xmax],[-.31132372061993535,.4464371406719249],rtol=0,atol=1e-15)
for cat in s.category.drop_duplicates():
 g=[d[(d.category==cat)&(d.distribution==k)] for k in ['Shuffled','All comparisons','Best matches']]
 assert g[0].y.min()>g[1].y.max() and g[1].y.min()>g[2].y.max()
info=subprocess.check_output(['pdfinfo',str(r/'Fig1.pdf')],text=True);fonts=subprocess.check_output(['pdffonts',str(r/'Fig1.pdf')],text=True);imgs=subprocess.check_output(['pdfimages','-list',str(r/'Fig1.pdf')],text=True)
assert '518 x 447 pts' in info and 'Arial' in fonts and len(imgs.strip().splitlines())==2
(r/'pdf_validation.txt').write_text(info+'\n'+fonts+'\n'+imgs)
a=np.asarray(Image.open(r/'Fig1.png'));o=np.asarray(Image.open(b/'Fig1.png'));assert a.shape==o.shape==(2799,3242,3)
diff=np.any(a!=o,axis=2);assert not diff[:1150,:].any() and not diff[:,1700:].any()
result=dict(status='PASS',canonical_sources_statistics_and_previous_candidates_unchanged=True,all_15_summaries_reproduced=True,quantile_dots_per_pairwise_strip=100,quantile_probabilities='(i+0.5)/100, i=0..99; linear empirical quantile',independent_sorted_array_quantiles_pass=True,raw_best_matches=175,transcription_raw_dots=3,single_axis=True,shared_limits=[axis.xmin,axis.xmax],panels_a_b_d_svg_byte_identical=True,full_figure_pixels_outside_c_unchanged=True,embedded_Arial_vector_pdf=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

parent=r.parent/'publication_figures_20260923_fig1c_quantile_dots_v1'
assert (r/'plotted_quantile_and_raw_dots.tsv').read_bytes()==(parent/'plotted_quantile_and_raw_dots.tsv').read_bytes()
rendered=read(r/'rendered_dot_coordinates.tsv'); strips=read(r/'fixed_strip_qc.tsv')
assert len(strips)==15 and (strips.y_levels==1).all()
assert (strips.groupby('category').size()==3).all()
assert rendered['size'].nunique()==1 and rendered['size'].iloc[0]==.75
assert np.allclose(rendered.x,d.x,rtol=0,atol=1e-15)
for cat,g in rendered.groupby('category'):
 ys=[g[g.distribution==k].y.unique() for k in ['Shuffled','All comparisons','Best matches']]
 assert all(len(y)==1 for y in ys) and ys[0][0]>ys[1][0]>ys[2][0]
result.update(all_15_strips_fixed_y=True,exactly_three_strips_per_category=True,one_circle_size=.75,parent_dot_table_byte_identical=True,rendered_x_unchanged=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS: all 15 rendered strips use fixed y; identical circle sizes; all source dot x values unchanged.')
