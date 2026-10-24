from pathlib import Path
import csv,json,hashlib,xml.etree.ElementTree as E
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];parent=r.parent/'publication_figures_20261005_fig3a_diagonal_heatmap_v5';p=json.loads((r/'provenance.json').read_text())
for f,h in p['sources_sha256'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
read=lambda path:list(csv.DictReader(open(path),delimiter='\t'))
rows=read(r/'rows.tsv');old=read(parent/'rows.tsv');assert len(rows)==176
for a,b in zip(old,rows):
 for k in a:
  if k not in ['tissue_context','tissue_assignment_reason']:assert a[k]==b[k]
 expected='rosette' if a['tissue_context'] in ['leaf / rosette leaf','whole rosette'] else a['tissue_context'];assert b['tissue_context']==expected
for mark in ['H3K4me3','H3K27me3']:
 grid={x['pred_idx']:x for x in read(r/'inputs'/f'{mark}_rankings.tsv')}
 for row in rows:assert row[mark+'_correlation']==grid[row['track_index']]['pearson_raw']
svg=E.parse(r/'Fig3a_heatmap.svg').getroot();ns={'s':'http://www.w3.org/2000/svg'}
cells=[e for e in svg.iter() if e.get('class')=='correlation-cell'];strip=[e for e in svg.iter() if e.get('class')=='tissue-cell'];assert len(cells)==352 and len(strip)==176
oldsvg=E.parse(parent/'Fig3a_heatmap.svg').getroot();oldcells=[e for e in oldsvg.iter() if e.get('class')=='correlation-cell']
for e,oldcell in zip(cells,oldcells):
 for key in ['fill','data-track-index','data-target']:assert e.get(key)==oldcell.get(key)
for n,row in enumerate(rows):
 assert strip[n].get('data-track-index')==row['track_index'] and strip[n].get('fill')==p['tissue_colors'][row['tissue_context']]
 assert float(strip[n].get('height'))==10
 for j in range(2):
  e=cells[2*n+j];assert e.get('data-track-index')==row['track_index'] and float(e.get('width'))==2.35 and float(e.get('height'))==23
  assert float(e.get('y'))==55+j*24
texts=svg.findall('s:text',ns);labels=[e for e in texts if e.get('transform','').startswith('rotate(-58')]
assert len(labels)==10 and all(e.get('text-anchor')=='middle' and e.get('font-size')=='5' for e in labels)
assert sum(int(e.findall('s:tspan',ns)[1].text[2:]) for e in labels)==176
assert [''.join(e.itertext()) for e in labels][-1]=='H3n=1'
for e in labels:
 spans=e.findall('s:tspan',ns);assert spans[0].get('x')==spans[1].get('x')==e.get('x')
strings=[''.join(e.itertext()) for e in texts]
assert 'A. thaliana tissue' in strings and strings.count('A. thaliana tissue')==1
assert 'whole rosette' not in strings and 'other' not in strings and '−0.630' in strings and '0.630' in strings
assert all(cat in strings for cat in p['tissue_colors'])
for mark in ['H3K4me3','H3K27me3']:
 e=next(e for e in texts if ''.join(e.itertext())==mark);assert e.get('fill')=='black' and e.get('font-size')=='5'
fragment=(r/'inputs/current_Fig3.svg').read_text();fragment=fragment[fragment.index('<svg'):].replace("width='510.24pt' height='470.55pt'","width='510.24' height='470.55'",1)
assert fragment in (r/'Fig3_heatmap_candidate.svg').read_text()
def rgb(path):
 im=Image.open(path).convert('RGBA');return np.array(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB'))
a=rgb(r/'inputs/current_Fig3_rerender.png')[875:];b=rgb(r/'Fig3_heatmap_candidate.png')[925:];assert a.shape==b.shape
report={'result':'PASS','tracks':176,'H3_n':1,'exact_correlations_and_order':True,'all_heatmap_colors_unchanged':True,'tissue_categories':p['tissue_counts'],'heatmap_width_pt':413.6+25.2,'column_width_pt':2.35,'row_height_pt':23,'lower_svg_intact_unscaled':True,'lower_raster_differences':int(np.any(a!=b,axis=2).sum())}
(r/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
