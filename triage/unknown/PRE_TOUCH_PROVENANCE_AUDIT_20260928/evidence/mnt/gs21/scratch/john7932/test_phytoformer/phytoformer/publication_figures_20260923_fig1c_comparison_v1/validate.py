from pathlib import Path
import hashlib,json,subprocess
import pandas as pd
import numpy as np
r=Path(__file__).resolve().parent;b=r.parent/'publication_figures_20260914_fig1_collaborator_v1'
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashfile(Path(p))==h,p
for p,h in json.loads((b/'input_hashes.json').read_text()).items():assert hashfile(Path(p))==h,p
reports={}
for name in ['nested_violins','best_match_points']:
 d=r/name
 for p in (b/'source_data').iterdir():
  if p.name!='.uuid':assert p.read_bytes()==(d/'source_data'/p.name).read_bytes()
 for f in ['overall_statistics.tsv','category_statistics.tsv','effect_sizes.json','target_qc.tsv','bootstrap_replicates.tsv']:
  assert (b/f).read_bytes()==(d/f).read_bytes()
 for panel in ['a','b','d']:assert (b/f'panels/Fig1{panel}.svg').read_bytes()==(d/f'panels/Fig1{panel}.svg').read_bytes()
 qc=pd.read_csv(d/'panel_c_qc.tsv',sep='\t');old=pd.read_csv(b/'density_qc.tsv',sep='\t');lim=pd.read_csv(d/'panel_c_y_limits.tsv',sep='\t').iloc[0]
 assert np.isclose(lim.lower,old['min'].min()) and np.isclose(lim.upper,old['max'].max())
 summary=pd.read_csv(b/'category_statistics.tsv',sep='\t');ref=pd.read_csv(d/'shuffled_best_median_markers.tsv',sep='\t')
 assert np.allclose(ref.y,summary.shuffled_best_median,rtol=0,atol=1e-15)
 assert np.allclose(qc[qc.distribution=='Best matches']['median'],summary.best_median,rtol=0,atol=1e-15)
 svg=(d/'panels/Fig1c.svg').read_text()
 for label in ['Shuffled','All comparisons','Best matches']:assert label in svg
 for label in ['Best hits','Total observed','Left → right','Null / total:']:assert label not in svg
 pdfinfo=subprocess.check_output(['pdfinfo',str(d/'Fig1.pdf')],text=True)
 fonts=subprocess.check_output(['pdffonts',str(d/'Fig1.pdf')],text=True)
 imgs=subprocess.check_output(['pdfimages','-list',str(d/'Fig1.pdf')],text=True)
 assert '518 x 447 pts' in pdfinfo and 'Arial' in fonts and len(imgs.strip().splitlines())==2
 (d/'pdf_validation.txt').write_text(pdfinfo+'\n'+fonts+'\n'+imgs)
 reports[name]=dict(status='PASS',source_and_statistics_byte_identical=True,unchanged_panels=['a','b','d'],same_y_limits=True,median_identity=True,vector_pdf=True,embedded_Arial=True)
(r/'validation.json').write_text(json.dumps(reports,indent=2)+'\n');print(json.dumps(reports,indent=2))
