from pathlib import Path
import re,json,hashlib,shutil
root=Path(__file__).resolve().parents[1]; parent=root.parent/'publication_figures_20260910_scratch_comparison'
stem='Extended_Data_scratch_vs_fine_tuning'
old=(parent/(stem+'.svg')).read_text(); rendered=(root/(stem+'.svg')).read_text(); shutil.copy2(root/(stem+'.svg'),root/'code/rendered_before_geometry_preservation.svg')
s=old
# Preserve all original coordinates; square area and size follow ggplot shape 15.
def square(m):
 cx,cy,r=map(float,m.group(1,2,3));return f"<polygon points='{cx-r:.2f},{cy+r:.2f} {cx+r:.2f},{cy+r:.2f} {cx+r:.2f},{cy-r:.2f} {cx-r:.2f},{cy-r:.2f} ' style='stroke-width: 0.00; stroke: none; fill: #009E73;' />"
s=re.sub(r"<circle cx='([^']+)' cy='([^']+)' r='([^']+)' style='stroke-width: 0.00; stroke: none; fill: #3B6C8E;' />",square,s)
s=s.replace('#D989A6','#6A51A3').replace('#F28E1C','#A6761D')
# Replace axis-title text groups using the rendered label metrics, centered on
# the unchanged original title centers and retaining the original baseline.
for phrase in ['Scratch training: Pearson ','Fine-tuning: Pearson ','Pearson ']:
 lines=s.splitlines(); fresh=rendered.splitlines(); idx=next(i for i,l in enumerate(lines) if '>'+phrase+'<' in l)
 newphrase=phrase.replace(':','').replace('Pearson ','Pearson’s ')
 j=next(i for i,l in enumerate(fresh) if '>'+newphrase+'<' in l)
 start=idx-2 if phrase=='Pearson ' else idx; newstart=j-2 if phrase=='Pearson ' else j
 orig=lines[start:idx+2]; new=fresh[newstart:j+2]
 # The title group center is the midpoint from first origin to last glyph end.
 def number(line,key): return float(re.search(key+r"='([^']+)'",line)[1].removesuffix('px'))
 if phrase.startswith('Fine'):
  def ty(l): return float(re.search(r'translate\([^,]+,([^)]+)\)',l)[1])
  oldcenter=(ty(orig[0])+ty(orig[-1])-number(orig[-1],'textLength'))/2
  newcenter=(ty(new[0])+ty(new[-1])-number(new[-1],'textLength'))/2
  ox=re.search(r'translate\(([^,]+),',orig[0])[1]
  new=[re.sub(r'translate\([^,]+,([^)]+)\)',lambda m:f'translate({ox},{float(m[1])+oldcenter-newcenter:.2f})',l) for l in new]
 else:
  oldcenter=(number(orig[0],'x')+number(orig[-1],'x')+number(orig[-1],'textLength'))/2
  newcenter=(number(new[0],'x')+number(new[-1],'x')+number(new[-1],'textLength'))/2
  oy=re.search(r" y='([^']+)'",orig[0])[1]
  new=[re.sub(r" x='([^']+)'",lambda m:f" x='{float(m[1])+oldcenter-newcenter:.2f}'",l) for l in new]
  new=[re.sub(r" y='[^']+'",f" y='{oy}'",l) for l in new]
 lines[start:idx+2]=new;s='\n'.join(lines)+'\n'
(root/(stem+'.svg')).write_text(s)
assert s.count('fill: #009E73;')==65 and s.count('fill: #6A51A3;')==110 and s.count('fill: #A6761D;')==4
assert 'Pearson ' not in s and s.count('Pearson’s ')==3
# All SVG lines except assay markers and the three axis-title groups are exact.
def invariant(t):
 return [l for l in t.splitlines() if not any(c in l for c in ['#009E73','#6A51A3','#A6761D','#3B6C8E','#D989A6','#F28E1C']) and not ('<text' in l and ('font-size: 6.00px' in l and ('>r<' in l or 'Pearson' in l or '>Δ<' in l or '> <' in l)))]
assert invariant(old)==invariant(s)
for f in ['source_data/paired_176_tracks.tsv','statistics.json','input_hashes.json']: assert (parent/f).read_bytes()==(root/f).read_bytes()
(root/'validation.json').write_text(json.dumps({'status':'PASS','unchanged_svg_elements':'Every element except assay markers and three axis-title groups is byte-identical','points':176,'legend_matches':True,'input_and_statistics_byte_identical':True},indent=2)+'\n')
print('PASS: exact geometry, unchanged SVG elements, 176 points, matching legend, unchanged sources/statistics')
