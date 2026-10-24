"""Check independently derived alignment and preservation of all scientific content."""
from pathlib import Path
import json, re, hashlib, xml.etree.ElementTree as ET
import numpy as np
from PIL import Image

root=Path(__file__).resolve().parents[1]
repo=next(p for p in root.parents if (p/'plots/fig1_theme.R').is_file())
parent=repo/'publication_figures_20261005_fig3a_finishing_v15'
ns={'s':'http://www.w3.org/2000/svg'}
source=(root/'inputs/current_Fig3.svg').read_text()
active_x=float(re.search(r"translate\(([\d.]+),[\d.]+\).*?>Active</text>",source).group(1))
# Both panel-c subplots end at the same axis endpoint.
edges=re.findall(r"points='386.53,[\d.]+ (504.26),[\d.]+ '",source)
assert len(edges)==2
right=float(edges[0])
old=ET.parse(parent/'Fig3a_heatmap.svg').getroot()
new=ET.parse(root/'Fig3a_heatmap.svg').getroot()
title=next(n for n in new.findall('s:text',ns) if 'A. lyrata' in ''.join(n.itertext()))
assert float(title.get('x'))==active_x==15.97
assert title.get('transform')=='rotate(-90 15.97 56)'
cells=lambda t,kind:[n for n in t.findall('s:rect',ns) if n.get('class')==kind]
for kind,count in [('correlation-cell',352),('tissue-cell',176)]:
    a,b=cells(old,kind),cells(new,kind)
    assert len(a)==len(b)==count
    for before,after in zip(a,b):
        assert {k:v for k,v in before.attrib.items() if k not in ['x','width']}=={k:v for k,v in after.attrib.items() if k not in ['x','width']}
    assert abs(max(float(n.get('x'))+float(n.get('width')) for n in cells(new,'correlation-cell'))-right)<1e-8
assert (root/'rows.tsv').read_bytes()==(parent/'rows.tsv').read_bytes()
# Every text's content, font size and style is preserved; only horizontal placement changes.
def text_signature(t):
    return [( ''.join(n.itertext()),{k:v for k,v in n.attrib.items() if k not in ['x','transform']}) for n in t.findall('s:text',ns)]
assert text_signature(old)==text_signature(new)
combined=(root/'Fig3_heatmap_candidate.svg').read_text()
oldcombined=(parent/'Fig3_heatmap_candidate.svg').read_text()
boundary='<svg x="0" y="140"'
assert combined[combined.index(boundary):]==oldcombined[oldcombined.index(boundary):]
def rgb(p):
    im=Image.open(p).convert('RGBA')
    return np.array(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('RGB'))
a=rgb(root/'Fig3_heatmap_candidate.png');b=rgb(parent/'Fig3_heatmap_candidate.png')
assert a.shape==b.shape
assert np.array_equal(a[875:],b[875:])
result=dict(status='PASS',y_title_and_active_x_pt=active_x,heatmap_and_panel_c_right_pt=right,
    tracks=176,correlation_cells=352,rows_byte_identical=True,cell_values_colors_order_unchanged=True,
    text_content_typography_unchanged=True,lower_composite_svg_byte_identical=True,lower_composite_pixels_identical=True)
(root/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
