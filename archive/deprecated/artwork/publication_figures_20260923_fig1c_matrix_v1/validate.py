from pathlib import Path
import json,hashlib,subprocess
import numpy as np
import pandas as pd
from PIL import Image
r=Path(__file__).resolve().parent;b=r.parent/'publication_figures_20260914_fig1_collaborator_v1'
for manifest in [r/'preserved_hashes.json',b/'input_hashes.json']:
 for p,h in json.loads(manifest.read_text()).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
for p in (b/'source_data').iterdir():
 if p.name!='.uuid':assert p.read_bytes()==(r/'source_data'/p.name).read_bytes()
for f in ['overall_statistics.tsv','category_statistics.tsv','effect_sizes.json','target_qc.tsv','bootstrap_replicates.tsv']:assert (r/f).read_bytes()==(b/f).read_bytes()
for panel in ['a','b','d']:assert (r/f'panels/Fig1{panel}.svg').read_bytes()==(b/f'panels/Fig1{panel}.svg').read_bytes()
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
q=read(r/'density_qc.tsv');s=read(b/'category_statistics.tsv');ticks=read(r/'transcription_ticks.tsv');best=read(b/'source_data/fig1_best_matches_by_plant_category.tsv')
assert len(q)==15 and q.category.tolist()==np.repeat(s.category,3).tolist()
assert q.distribution.tolist()==['Shuffled','All comparisons','Best matches']*5
for _,row in s.iterrows():
 a=q[q.category==row.category]
 assert a.n.tolist()==[row.n_shuffled,row.n_observed,row.n_tracks]
 assert np.allclose(a['median'],[row.shuffled_median,row.observed_median,row.best_median],rtol=0,atol=1e-15)
assert q.kde.sum()==14 and not q.iloc[-1].kde
assert len(ticks)==3 and np.allclose(ticks.x,best[best.plant_category=='Transcription'].best_pearson,rtol=0,atol=1e-15)
vertices=read(r/'density_vertices.tsv');assert vertices.group.nunique()==14
assert np.allclose(vertices.groupby('group').y.max(),1)
lims=read(r/'cell_axis_limits.tsv');assert len(lims)==15 and lims.xmin.nunique()==lims.xmax.nunique()==1
old=read(r.parent/'publication_figures_20260923_fig1c_stacked_v1/pearson_limits.tsv').iloc[0]
assert np.isclose(lims.xmin.iloc[0],old['min']-.05*(old['max']-old['min']))
assert np.isclose(lims.xmax.iloc[0],old['max']+.05*(old['max']-old['min']))
svg=(r/'panels/Fig1c.svg').read_text()
for t in ['Shuffled','All comparisons','Best matches']:assert t in svg
for t in ['Best hits','Total observed','Shuffled-best median']:assert t not in svg
info=subprocess.check_output(['pdfinfo',str(r/'Fig1.pdf')],text=True);fonts=subprocess.check_output(['pdffonts',str(r/'Fig1.pdf')],text=True);imgs=subprocess.check_output(['pdfimages','-list',str(r/'Fig1.pdf')],text=True)
assert '518 x 447 pts' in info and 'Arial' in fonts and len(imgs.strip().splitlines())==2
(r/'pdf_validation.txt').write_text(info+'\n'+fonts+'\n'+imgs)
a=np.asarray(Image.open(r/'Fig1.png'));o=np.asarray(Image.open(b/'Fig1.png'));assert a.shape==o.shape==(2799,3242,3)
diff=np.any(a!=o,axis=2);assert not diff[:1150,:].any() and not diff[:,1700:].any()
y,x=np.where(diff)
result=dict(status='PASS',original_sources_statistics_and_all_previous_candidates_unchanged=True,category_identity_and_counts=True,all_15_cell_medians_match=True,density_peak_heights=1,shared_limits_all_15_cells=lims.iloc[0][['xmin','xmax']].tolist(),transcription_three_exact_values_no_KDE=True,panels_a_b_d_svg_byte_identical=True,full_figure_changes_confined_to_c=True,changed_pixel_bounds=[int(x.min()),int(y.min()),int(x.max()),int(y.max())],embedded_Arial_vector_pdf=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
