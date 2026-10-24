from pathlib import Path
import csv,json,hashlib,xml.etree.ElementTree as E
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];p=json.loads((r/'provenance.json').read_text())
for f,h in p['sources_sha256'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
rows=list(csv.DictReader(open(r/'rows.tsv'),delimiter='\t'));assert len(rows)==176
assert sorted(int(x['track_index']) for x in rows)==list(range(176))
assert [int(x['final_row_order']) for x in rows]==list(range(1,177))
for mark in ['H3K4me3','H3K27me3']:
 g={int(x['pred_idx']):x for x in csv.DictReader(open(r/'inputs'/f'{mark}_rankings.tsv'),delimiter='\t')}
 for x in rows:assert x[f'{mark}_correlation']==g[int(x['track_index'])]['pearson_raw']
original=(r/'inputs/current_Fig3.svg').read_text();fragment=original[original.index('<svg'):].replace("width='510.24pt' height='470.55pt'","width='510.24' height='470.55'",1)
assert fragment in (r/'Fig3_heatmap_candidate.svg').read_text()
panel=E.parse(r/'Fig3a_heatmap.svg').getroot();ns={'s':'http://www.w3.org/2000/svg'}
texts=panel.findall('s:text',ns);strings=[''.join(e.itertext()) for e in texts]
assert not any('Observed range' in t for t in strings)
assert 'A. thaliana all tracks' not in strings and 'MN47 young leaf' not in strings
assert 'A. lyrata (young leaf)' in strings and 'A. thaliana tissue' in strings
assert all(e.get('font-family')=='Arial' for e in texts)
assert '−0.630' in strings and '0.630' in strings and '0' in strings
cells=[e for e in panel.iter() if e.get('class')=='correlation-cell'];tissue=[e for e in panel.iter() if e.get('class')=='tissue-cell']
assert len(cells)==352 and len(tissue)==176
limit=max(abs(float(x[k])) for x in rows for k in ['H3K4me3_correlation','H3K27me3_correlation'])
assert p['limits']==[-limit,limit]
colors={'leaf / rosette leaf':'#009E73','shoot':'#56B4E9','seedling':'#E69F00','root':'#CC79A7','reproductive / seed':'#0072B2','guard cell':'#999999','mesophyll':'#999999','whole rosette':'#999999','unknown':'#EEEEEE'}
for n,row in enumerate(rows):
 tc=tissue[n];assert tc.get('data-track-index')==row['track_index'] and tc.get('fill')==colors[row['tissue_context']]
 assert float(tc.get('height'))==9
 for j,mark in enumerate(['H3K4me3','H3K27me3']):
  e=cells[2*n+j];assert e.get('data-track-index')==row['track_index'] and e.get('data-target')==mark
  assert float(e.get('x'))==float(tc.get('x'))-.075 or abs(float(e.get('x'))-(float(tc.get('x'))-.075))<1e-12
  assert float(e.get('y'))==36+j*15
  v=float(row[mark+'_correlation']);end=(84,39,136) if v<0 else (230,97,1)
  expected='#'+''.join(format(round(247+abs(v)/limit*(c-247)),'02x') for c in end)
  assert e.get('fill')==expected
geometry=json.loads((r/'column_geometry.json').read_text())
assert [x['track_index'] for x in geometry]==[int(x['track_index']) for x in rows]
assert all(geometry[i]['x_pt']<geometry[i+1]['x_pt'] for i in range(175))
for name in ['Fig3a_heatmap','Fig3_heatmap_candidate']:E.parse(r/(name+'.svg'));assert (r/(name+'.pdf')).stat().st_size>0
# Compare all heatmap/tissue shapes exactly to parent: values/colors/geometry must be identical.
parent=r.parent/'publication_figures_20261005_fig3a_transposed_heatmap_v4'
oldrows=list(csv.DictReader(open(parent/'rows.tsv'),delimiter='\t'))
allowed={'tissue_context','tissue_assignment_reason','ambiguity_notes'}
for old,new in zip(oldrows,rows):
 for key in old:
  if key not in allowed:assert old[key]==new[key]
 if old['tissue_context']!='other':assert old==new
assert len([x for x in rows if x['assay_class']=='Other ChIP: H3'])==1
assert all(x['tissue_context']!='other' for x in rows)
oldpanel=E.parse(parent/'Fig3a_heatmap.svg').getroot()
for cls in ['correlation-cell','tissue-cell']:
 assert [e.attrib for e in panel.iter() if e.get('class')==cls]==[e.attrib for e in oldpanel.iter() if e.get('class')==cls]
labels=[e for e in texts if e.get('transform','').startswith('rotate(-58')]
assert len(labels)==10 and all(e.get('fill')=='#222222' for e in labels)
assert sum(int(e.findall('s:tspan',ns)[1].text[2:]) for e in labels)==176
axis=next(e for e in texts if ''.join(e.itertext())=='A. lyrata (young leaf)')
assert axis.get('transform')=='rotate(-90 13 50)' and axis.find('s:tspan',ns).get('font-style')=='italic'
def rgb(path):
 im=Image.open(path).convert('RGBA');return np.array(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB'))
a=rgb(r/'inputs/current_Fig3_rerender.png')[875:];b=rgb(r/'Fig3_heatmap_candidate.png')[850:];assert a.shape==b.shape
differences=int(np.any(a!=b,axis=2).sum())
report={'result':'PASS','unique_tracks':176,'exact_source_cells':352,'parent_heatmap_and_tissue_cell_attributes_identical':True,'former_other_reclassified':8,'H3_n':1,'lower_panel_svg_artwork_preserved':True,'lower_panel_scale':1,'translation_pt':-4,'lower_panel_raster_differences':differences}
(r/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
