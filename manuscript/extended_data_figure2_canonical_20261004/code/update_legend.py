from pathlib import Path
import re,json,hashlib
root=Path(__file__).resolve().parents[1]
p=root/'Extended_Data_scratch_vs_fine_tuning.svg'
s=p.read_text()
old="textLength='14.16px' lengthAdjust='spacingAndGlyphs'>CAGE</text>"
new="textLength='23.90px' lengthAdjust='spacingAndGlyphs'>CAGE-seq</text>"
assert s.count(old)==1
updated=s.replace(old,new)
assert updated.replace(new,old)==s
p.write_text(updated)
(root/'legend_validation.json').write_text(json.dumps({'status':'PASS','only_change':'CAGE to CAGE-seq and its textLength; original position/font and all other SVG bytes preserved','parent_svg_sha256':hashlib.sha256(s.encode()).hexdigest()},indent=2)+'\n')
print('PASS: only CAGE-seq legend text and its natural width changed')
