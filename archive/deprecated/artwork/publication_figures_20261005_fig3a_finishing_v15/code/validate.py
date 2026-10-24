from pathlib import Path
import csv,json,hashlib,xml.etree.ElementTree as E
from PIL import Image
import numpy as np
r=Path(__file__).resolve().parents[1];parent=r.parent/'publication_figures_20261005_fig3a_right_aligned_labels_v14';p=json.loads((r/'provenance.json').read_text())
for f,h in p['sources_sha256'].items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
read=lambda path:list(csv.DictReader(open(path),delimiter='\t'))
rows=read(r/'rows.tsv');old=read(parent/'rows.tsv');assert len(rows)==176
for a,b in zip(old,rows):
 for k in a:
  if k not in ['tissue_context','tissue_assignment_reason','ambiguity_notes']:assert a[k]==b[k]
 assert b['tissue_context'] in p['tissue_colors']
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
 assert float(strip[n].get('height'))==11
 for j in range(2):
  e=cells[2*n+j];assert e.get('data-track-index')==row['track_index'] and float(e.get('width'))==2.4668 and float(e.get('height'))==25
  assert float(e.get('y'))==30+j*26
texts=svg.findall('s:text',ns);labels=[e for e in texts if e.get('transform','').startswith('rotate(-58')]
assert len(labels)==10 and all(e.get('text-anchor')=='middle' and e.get('font-size')=='5' for e in labels)
assert sum(int(e.findall('s:tspan',ns)[1].text[2:]) for e in labels)==176
assert [''.join(e.itertext()) for e in labels][-1]=='H3n=1'
from PIL import ImageFont
font=ImageFont.truetype(str(r.parent/'plots/arial.ttf'),500)
oldlabels=[e for e in oldsvg.iter() if e.get('transform','').startswith('rotate(-58')]
for e,oldlabel in zip(labels,oldlabels):
 width=font.getlength(e.findall('s:tspan',ns)[0].text)/100
 center=float(e.get('x'))+width/2
 assert e.get('y')=='100' and e.get('transform')==f'rotate(-58 {center} 100)'
 assert abs(float(e.get('x'))+width/2-center)<1e-8
for e in labels:
 spans=e.findall('s:tspan',ns);assert spans[0].get('x')==spans[1].get('x')==e.get('x')
strings=[''.join(e.itertext()) for e in texts]
assert 'A. thalianatissue' not in strings
assert 'A. thaliana' in strings
assert 'whole rosette' not in strings and 'other' not in strings and '−0.630' in strings and '0.630' in strings
assert all(cat in strings for cat in p['tissue_colors'])
for mark in ['H3K4me3','H3K27me3']:
 e=next(e for e in texts if ''.join(e.itertext())==mark);assert e.get('fill')=='black' and e.get('font-size')=='5'
# Metadata sentinels detect reintroduction of coarse or age-derived classes.
lookup={int(x['track_index']):x for x in rows}
expected={3:'leaf',6:'seed',21:'flower',46:'seed',47:'seed',55:'seed',56:'seed',57:'seed',68:'guard cell',72:'mesophyll',98:'flower',126:'root',130:'pollen',131:'pollen',135:'pollen',152:'pollen',159:'root',160:'root',162:'root',163:'rosette',170:'unknown',171:'leaf',172:'pollen'}
for index,category in expected.items():assert lookup[index]['tissue_context']==category
assert lookup[115]['tissue_context']=='leaf'
assert len(p['tissue_colors'])==11 and len(set(p['tissue_colors'].values()))==11
assert len([e for e in texts if ''.join(e.itertext()) in p['tissue_colors']])==11
assert p['panel_height_pt']==140
assert (r/'rows.tsv').read_bytes()==(parent/'rows.tsv').read_bytes()
for e in strip:assert float(e.get('y'))==83
axis=next(e for e in texts if ''.join(e.itertext())=='A. thaliana');assert axis.get('text-anchor')=='middle'
assert abs(float(axis.get('x'))-(50+float(cells[-1].get('x'))+float(cells[-1].get('width')))/2)<1e-8
assert axis.find('s:tspan',ns).get('font-style')=='italic'
color_title=next(e for e in texts if ''.join(e.itertext())=='Pearson’s r');legend=json.loads((r/'legend_geometry.json').read_text());assert float(color_title.get('x'))==legend['bar_center_pt'] and color_title.get('text-anchor')=='middle'
assert all(float(e.get('y'))==17 for e in texts if ''.join(e.itertext()) in p['tissue_colors'])
assert p['limits']==json.loads((parent/'provenance.json').read_text())['limits']
base_colors=json.loads((parent/'provenance.json').read_text())['tissue_colors']
expected_colors=base_colors
assert p['tissue_colors']==expected_colors
# Independently derive enlarged positions from parent IDs/order and preserved group gaps.
oldgeom=json.loads((parent/'column_geometry.json').read_text());newgeom=json.loads((r/'column_geometry.json').read_text())
for n,(a,b) in enumerate(zip(oldgeom,newgeom)):
 assert a['track_index']==b['track_index'] and a['column_order']==b['column_order']
 assert abs(b['x_pt']-(a['x_pt']+n*.03))<1e-7 and b['width_pt']==2.4668
 for j in range(2):assert abs(float(cells[2*n+j].get('x'))-b['x_pt'])<1e-8
 assert abs(float(strip[n].get('x'))-b['x_pt']-.075)<1e-8
 assert abs(float(strip[n].get('width'))-2.3168)<1e-8
assert legend['key_text_gap_pt']==1.5 and legend['entry_gap_pt']==6 and legend['separation_pt']==20
assert abs(legend['bar_end_pt']-legend['bar_start_pt']-91)<1e-8
parent_legend=json.loads((parent/'legend_geometry.json').read_text())
assert abs(legend['composition_center_pt']-float(axis.get('x')))<1e-8
assert float(axis.get('y'))==130
assert legend['bar_end_pt']<510.24
from collections import Counter
counts=Counter(row['tissue_context'] for row in rows)
assert [counts[t] for t in legend['legend_order']]==sorted(counts.values(),reverse=True)
assert [str(''.join(e.itertext())) for e in texts if ''.join(e.itertext()) in counts]==legend['legend_order']
heading=next(e for e in texts if ''.join(e.itertext())=='A. thaliana tissues')
assert heading.get('text-anchor')=='middle'
assert abs(float(heading.get('x'))-(legend['legend_start_pt']+legend['legend_end_pt'])/2)<1e-8
assert heading.get('font-size')=='6.0' and heading.find('s:tspan',ns).get('font-style')=='italic'
fragment=(r/'inputs/current_Fig3.svg').read_text();fragment=fragment[fragment.index('<svg'):].replace("width='510.24pt' height='470.55pt'","width='510.24' height='470.55'",1)
assert fragment in (r/'Fig3_heatmap_candidate.svg').read_text()
def rgb(path):
 im=Image.open(path).convert('RGBA');return np.array(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB'))
a=rgb(r/'inputs/current_Fig3_rerender.png')[875:];b=rgb(r/'Fig3_heatmap_candidate.png')[875:];assert a.shape==b.shape
report={'result':'PASS','tracks':176,'H3_n':1,'exact_correlations_and_order':True,'all_heatmap_colors_unchanged':True,'tissue_categories':p['tissue_counts'],'heatmap_width_pt':176*2.4668+25.2,'column_width_pt':2.4668,'row_height_pt':25,'lower_svg_intact_unscaled':True,'lower_raster_differences':int(np.any(a!=b,axis=2).sum())}
(r/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
