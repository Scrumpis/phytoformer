from pathlib import Path
import csv,json,hashlib,xml.etree.ElementTree as E
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];p=json.loads((r/'provenance.json').read_text())
for f,h in p['sources_sha256'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
assert (r/'rows.tsv').read_bytes()==(r.parent/'publication_figures_20261004_fig3a_tissue_heatmap_v2/rows.tsv').read_bytes()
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
assert p['limits']==[-0.629785234172928,0.629785234172928] and p['panel_height_pt']==148
assert len([e for e in panel.iter() if e.tag.endswith('rect') and e.get('width')=='145'])==352
assert len([e for e in panel.iter() if e.tag.endswith('rect') and e.get('x')=='366'])==176
ns={'s':'http://www.w3.org/2000/svg'}
textnodes=panel.findall('s:text',ns)
find=lambda txt:next(e for e in textnodes if ''.join(e.itertext())==txt)
assert find('a').get('font-weight')=='bold' and find('a').get('font-size')=='7'
for mark,color in [('H3K4me3','#2E8B57'),('H3K27me3','#7B3294')]:
 assert find(mark).get('fill')==color and find(mark+' n='+('27' if mark=='H3K4me3' else '41')).get('fill')==color
assert find('Observed A. lyrata targets · MN47 young leaf').find('s:tspan',ns).get('font-style')=='italic'
assert find('Pearson’s r').find('s:tspan',ns).get('font-style')=='italic'
assert all(e.get('font-family')=='Arial' for e in textnodes)
assert find('−0.6297852342') is not None and find('0.6297852342') is not None
values=[float(x[k]) for x in rows for k in ['H3K4me3_correlation','H3K27me3_correlation']]
assert p['observed_range']==[min(values),max(values)] and p['limits'][1]==max(map(abs,values))
# Independent palette arithmetic verifies all 352 plotted colors, including exact zero neutrality.
cells=[e for e in panel.iter() if e.tag.endswith('rect') and e.get('width')=='145']
for e,v in zip(cells,values):
 end=(84,39,136) if v<0 else (230,97,1)
 expected='#'+''.join(format(round(247+abs(v)/max(map(abs,values))*(c-247)),'02x') for c in end)
 assert e.get('fill')==expected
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
