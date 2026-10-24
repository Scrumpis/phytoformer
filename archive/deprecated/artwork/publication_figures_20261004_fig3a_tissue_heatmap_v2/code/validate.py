from pathlib import Path
import csv,json,hashlib,xml.etree.ElementTree as E
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];p=json.loads((r/'provenance.json').read_text())
for f,h in p['sources_sha256'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
assert (r/'rows.tsv').read_bytes()==(r.parent/'publication_figures_20261004_fig3a_metadata_heatmap_v1/rows.tsv').read_bytes()
rows=list(csv.DictReader(open(r/'rows.tsv'),delimiter='\t'));assert len(rows)==176
assert sorted(int(x['track_index']) for x in rows)==list(range(176))
assert [int(x['final_row_order']) for x in rows]==list(range(1,177))
for mark in ['H3K4me3','H3K27me3']:
 g={int(x['pred_idx']):x for x in csv.DictReader(open(r/'inputs'/f'{mark}_rankings.tsv'),delimiter='\t')}
 for x in rows:assert x[f'{mark}_correlation']==g[int(x['track_index'])]['pearson_raw']
original=(r/'inputs/current_Fig3.svg').read_text();fragment=original[original.index('<svg'):].replace("width='510.24pt' height='470.55pt'","width='510.24' height='470.55'",1)
assert fragment in (r/'Fig3_heatmap_candidate.svg').read_text()
panel=E.parse(r/'Fig3a_heatmap.svg').getroot();texts=[e.text or '' for e in panel.iter() if e.tag.endswith('text')]
assert not any('Context' in t or 'experimental' in t.lower() or 'light /' in t or '176 A.' in t for t in texts)
assert p['limits']==[-.65,.65] and p['panel_height_pt']==148
assert len([e for e in panel.iter() if e.tag.endswith('rect') and e.get('width')=='145'])==352
assert len([e for e in panel.iter() if e.tag.endswith('rect') and e.get('x')=='369.5'])==176
for name in ['Fig3a_heatmap','Fig3_heatmap_candidate']:E.parse(r/(name+'.svg'));assert (r/(name+'.pdf')).stat().st_size>0
# Pixel comparison under same renderer, aligned by the exact 180 pt translation.
def rgb(path):
 im=Image.open(path).convert('RGBA');return np.array(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB'))
a=rgb(r/'inputs/current_Fig3_rerender.png')[875:];b=rgb(r/'Fig3_heatmap_candidate.png')[925:];assert a.shape==b.shape
mask=np.any(a!=b,axis=2); yy,xx=np.where(mask)
# Require exact lower-panel pixel preservation after the 8 pt translation.
assert mask.sum()==0
report={'result':'PASS','unique_tracks':176,'exact_source_cells':352,'original_sources_unchanged':True,'lower_panel_svg_artwork_preserved':True,'lower_panel_scale':1,'translation_pt':8,'raster_differences':int(mask.sum()),'raster_note':'All lower-panel pixels identical under same librsvg/Cairo render at 450 dpi.'}
(r/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
