from pathlib import Path
import json,hashlib,subprocess
import numpy as np
import pandas as pd
r=Path(__file__).resolve().parent;b=r.parent/'publication_figures_20260914_fig1_collaborator_v1'
for manifest in [r/'preserved_hashes.json',b/'input_hashes.json']:
 for p,h in json.loads(manifest.read_text()).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
for p in (b/'source_data').iterdir():
 if p.name!='.uuid':assert p.read_bytes()==(r/'source_data'/p.name).read_bytes()
for name in ['overall_statistics.tsv','category_statistics.tsv','effect_sizes.json','target_qc.tsv','bootstrap_replicates.tsv']:assert (r/name).read_bytes()==(b/name).read_bytes()
for panel in ['a','b','d']:assert (r/f'panels/Fig1{panel}.svg').read_bytes()==(b/f'panels/Fig1{panel}.svg').read_bytes()
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
points=read(r/'plotted_best_points.tsv');best=read(b/'source_data/fig1_best_matches_by_plant_category.tsv').set_index('plant_target_index')
assert len(points)==175 and points.plant_target_index.is_unique
assert np.allclose(points.x,best.loc[points.plant_target_index].best_pearson,rtol=0,atol=1e-15)
summary=read(b/'category_statistics.tsv');med=read(r/'plotted_best_medians.tsv');qc=read(r/'density_qc.tsv')
assert med.category.tolist()==summary.category.tolist()
assert np.allclose(med.x,summary.best_median,rtol=0,atol=1e-15)
assert qc.n.tolist()==np.repeat(summary.n_observed,2).tolist()
assert np.allclose(qc.peak_height,.18)
limits=read(r/'pearson_limits.tsv').iloc[0];old=read(b/'density_qc.tsv')
assert np.isclose(limits['min'],old['min'].min()) and np.isclose(limits['max'],old['max'].max())
svg=(r/'panels/Fig1c.svg').read_text()
for label in ['Shuffled','All comparisons','Best matches']:assert label in svg
for label in ['Best hits','Total observed','Shuffled-best median','Null / total:']:assert label not in svg
info=subprocess.check_output(['pdfinfo',str(r/'Fig1.pdf')],text=True);fonts=subprocess.check_output(['pdffonts',str(r/'Fig1.pdf')],text=True);images=subprocess.check_output(['pdfimages','-list',str(r/'Fig1.pdf')],text=True)
assert '518 x 447 pts' in info and 'Arial' in fonts and len(images.strip().splitlines())==2
(r/'pdf_validation.txt').write_text(info+'\n'+fonts+'\n'+images)
(r/'validation.json').write_text(json.dumps(dict(status='PASS',previous_candidates_and_canonical_hashes_unchanged=True,source_and_statistics_byte_identical=True,panels_a_b_d_svg_byte_identical=True,best_points=175,best_points_and_medians_match=True,pair_counts_match=True,equal_density_peak_height=.18,shared_pearson_range_preserved=True,embedded_Arial_vector_pdf=True),indent=2)+'\n')
print('PASS: preserved inputs/statistics/artwork, plotted points/medians/counts, equal density heights, common range and vector PDF.')
from PIL import Image
oldpng=np.asarray(Image.open(b/'Fig1.png'));newpng=np.asarray(Image.open(r/'Fig1.png'))
assert oldpng.shape==newpng.shape==(2799,3242,3)
diff=np.any(oldpng!=newpng,axis=2)
assert not diff[:1150,:].any() and not diff[:,1700:].any()
y,x=np.where(diff)
result=json.loads((r/'validation.json').read_text());result.update(full_figure_changes_confined_to_panel_c=True,changed_pixel_bounds=[int(x.min()),int(y.min()),int(x.max()),int(y.max())])
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
print('PASS: full-figure pixels outside panel c unchanged.')

# Each block has disjoint top-null, middle-observed, bottom-best bands.
for i,category in enumerate(summary.category):
 block=qc[qc.category==category].reset_index(drop=True)
 pts=points[points.category==category]
 assert block.distribution.tolist()==['Shuffled','All comparisons']
 assert block.loc[0,'baseline'] > block.loc[1,'top']
 assert block.loc[1,'baseline'] > pts.y.max()
 assert block.loc[1,'baseline'] > med.iloc[i].yend
 assert block.loc[0,'top'] <= (5-i)+.70+1e-12
print('PASS: five ordered blocks; nonoverlapping Shuffled / All comparisons / Best matches subrows.')
