from pathlib import Path
import re,json,hashlib
root=Path(__file__).resolve().parents[1]
parent=root.parent/'publication_figures_20261004_extended_data_fig2_polish_v1'
stem='Extended_Data_scratch_vs_fine_tuning'
s=(parent/(stem+'.svg')).read_text()
zero="<line x1='290.15' y1='208.60' x2='290.15' y2='13.95' style='stroke-width: 0.45; stroke: #4D4D4D; stroke-linecap: butt;' />\n"
axis="<polyline points='284.48,208.60 479.13,208.60 ' style='stroke-width: 0.38; stroke-linecap: butt;' />\n"
anchor="<polyline points='290.15,211.09 290.15,208.60 '"
assert s.count(zero)==1 and s.count(anchor)==1
s=s.replace(zero,'').replace(anchor,axis+anchor)
# Parent 450-dpi raster visible bounds (threshold RGB<245):
# left/top/right/bottom margins 241/86/227/70 pixels.
# Keep vertical margins; match both sides to their 78-pixel average.
left=(241-78)*72/450; right=(227-78)*72/450
width=518.74-left-right
old="width='518.74pt' height='235.28pt' viewBox='0 0 518.74 235.28'"
new=f"width='{width:.2f}pt' height='235.28pt' viewBox='{left:.2f} 0 {width:.2f} 235.28'"
assert s.count(old)==1
s=s.replace(old,new)
(root/(stem+'.svg')).write_text(s)
# Reversing the three authorized edits must recover the parent exactly.
restored=s.replace(new,old).replace(axis,'').replace(anchor,zero+anchor)
# Zero line originally precedes mean line, not tick; restore at that location.
restored=restored.replace(zero,'')
mean="<line x1='344.36'"
restored=restored.replace(mean,zero+mean)
assert restored==(parent/(stem+'.svg')).read_text()
for f in ['source_data/paired_176_tracks.tsv','statistics.json','input_hashes.json']:
 assert (root/f).read_bytes()==(parent/f).read_bytes()
record=dict(status='PASS',zero_line_removed=True,x_axis_added=True,other_svg_content_byte_identical=True,inputs_byte_identical=True,side_margin_points=78*72/450,crop_points=dict(left=left,right=right),canvas_points=[width,235.28],parent_svg_sha256=hashlib.sha256((parent/(stem+'.svg')).read_bytes()).hexdigest())
(root/'validation.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
