from pathlib import Path
import hashlib,json,subprocess,sys
import numpy as np,pandas as pd
from PIL import Image
r=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent
b=r.parent/'publication_figures_20260914_fig1_collaborator_v1'
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
for f in [r/'preserved_hashes.json',r/'input_hashes.json']:
 for p,h in json.loads(f.read_text()).items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
for p in (b/'source_data').iterdir():
 if p.name!='.uuid':assert p.read_bytes()==(r/'source_data'/p.name).read_bytes()
for f in ['overall_statistics.tsv','category_statistics.tsv','effect_sizes.json','target_qc.tsv','bootstrap_replicates.tsv']:assert (r/f).read_bytes()==(b/f).read_bytes()
for k in 'abd':assert (r/f'panels/Fig1{k}.svg').read_bytes()==(b/f'panels/Fig1{k}.svg').read_bytes()
s=read(r/'distribution_statistics.tsv');h=read(r/'bin_counts.tsv');raw=read(r/'best_values.tsv')
best=read(r/'source_data/fig1_best_matches_by_plant_category.tsv');obs=read(r/'source_data/fig1_pairwise_metrics.tsv');nul=read(r/'source_data/fig1_shuffled_pairwise_metrics.tsv')
assert len(s)==15
edges=np.arange(-.30,.4500001,.01)
for row in s.itertuples():
 targets=best[best.plant_category==row.category]
 v=targets.best_pearson.to_numpy() if row.distribution=='Best matches' else (obs if row.distribution=='All comparisons' else nul).query('targ_idx in @targets.plant_target_index').pearson.to_numpy()
 assert len(v)==row.n
 q=np.percentile(v,[5,25,50,75,95])
 expect=[v.mean(),q[2],v.std(ddof=0),q[1],q[3],q[3]-q[1],q[0],q[4]]
 assert np.allclose([row.mean,row.median,row.sd,row.q25,row.q75,row.iqr,row.p05,row.p95],expect,rtol=1e-13,atol=1e-15)
 a=h[(h.category==row.category)&(h.distribution==row.distribution)]
 assert np.array_equal(a['count'],np.histogram(v,edges)[0]) and a['count'].sum()==len(v)
 # Independent count calculation checks common edge convention.
 ix=np.searchsorted(edges,v,side='right')-1
 assert np.array_equal(np.bincount(ix,minlength=len(edges)-1),a['count'])
assert len(raw)==175 and raw.plant_target_index.is_unique
result=dict(status='PASS',source_statistics_previous_candidates_preserved=True,all_15_summaries_independently_checked=True,sd_ddof=0,common_bin_width=.01,bin_count_conservation=True,panels_a_b_d_svg_byte_identical=True,shared_x_limits=[-.31132372061993535,.4464371406719249])
if (r/'plotted_dots.tsv').exists():
 d=read(r/'plotted_dots.tsv')
 sums=d.groupby(['category','distribution','bin']).mass.sum()
 for a in h.itertuples():assert sums.get((a.category,a.distribution,a.bin),0)==a.count
 pair=d[d.distribution!='Best matches'];bp=d[d.distribution=='Best matches']
 assert np.allclose(pair.alpha*20000,pair.mass,rtol=0,atol=1e-10)
 assert len(bp)==175 and bp.plant_target_index.is_unique and (bp.mass==1).all()
 tx=bp[bp.category=='Transcription'].sort_values('plant_target_index');rv=raw[raw.category=='Transcription'].sort_values('plant_target_index')
 assert np.array_equal(tx.x,rv.pearson) and len(tx)==3
 assert (d.x>=result['shared_x_limits'][0]).all() and (d.x<=result['shared_x_limits'][1]).all()
 for cat in s.category.drop_duplicates():
  a=d[d.category==cat];groups=[a[a.distribution==k] for k in ['Shuffled','All comparisons','Best matches']]
  assert groups[0].y.min()>groups[1].y.max() and groups[1].y.min()>groups[2].y.max()
 result.update(dot_mass_conserved=True,pairwise_full_dot_unit=20000,best_full_dot_unit=1,transcription_three_raw_values=True,dots=int(len(d)),smoothing=False)
else:
 result.update(summary_fallback=True,intervals='median; IQR; 5th–95th percentiles',smoothing=False)
info=subprocess.check_output(['pdfinfo',str(r/'Fig1.pdf')],text=True);fonts=subprocess.check_output(['pdffonts',str(r/'Fig1.pdf')],text=True);imgs=subprocess.check_output(['pdfimages','-list',str(r/'Fig1.pdf')],text=True)
assert '518 x 447 pts' in info and 'Arial' in fonts and len(imgs.strip().splitlines())==2
(r/'pdf_validation.txt').write_text(info+'\n'+fonts+'\n'+imgs)
a=np.asarray(Image.open(r/'Fig1.png'));o=np.asarray(Image.open(b/'Fig1.png'));assert a.shape==o.shape==(2799,3242,3)
diff=np.any(a!=o,axis=2);assert not diff[:1150,:].any() and not diff[:,1700:].any()
result.update(full_figure_changes_confined_to_c=True,embedded_Arial_vector_pdf=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
