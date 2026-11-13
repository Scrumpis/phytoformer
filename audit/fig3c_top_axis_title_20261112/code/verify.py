"""Native structural verification: exactly one text element added, nothing else."""
from pathlib import Path
import hashlib,json,itertools,xml.etree.ElementTree as E
H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'}
for row in json.loads((H/'source_data/INPUTS.json').read_text()):
    for p in [R/row['source'],H/row['snapshot']]:assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
checks=[]
for name,base in [('Fig3','BASE_ASSEMBLY.svg'),('Fig3c','PREVIOUS_PANEL.svg')]:
    new=E.parse(H/'figures'/(name+'.svg')).getroot();old=E.parse(H/'source_data'/base).getroot()
    parent=new.find('s:g[@id="revised_panel_c"]',NS) if name=='Fig3' else new
    added=parent.find('s:text[@id="H3K4me3_axis_title"]',NS)
    assert added.text=='Average precision' and added.get('font-size')=='6.0'
    bottom=[n for n in parent.findall('s:text',NS) if n.text=='Average precision' and n is not added];assert len(bottom)==1
    for attr in ['x','font-size','font-family','text-anchor','font-weight','fill']:
        assert added.get(attr)==bottom[0].get(attr)
    assert float(bottom[0].get('y'))-float(added.get('y'))==163
    parent.remove(added)
    assert E.tostring(new)==E.tostring(old),'Unexpected change outside new top-axis title'
    checks.append(dict(file=name+'.svg',only_change='one matching6pt axis title',status='PASS'))
bounds=json.loads((H/'verification/TEXT_refined.json').read_text())
for b in bounds:
    assert b['size']>=5 and b['left']>=0 and b['right']<=156.24 and b['top']>=0 and b['bottom']<=330.55
for a,b in itertools.combinations(bounds,2):
    dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
    assert dx<=.25 or dy<=.25,(a,b)
previous=R/'audit/fig3c_micro_polish_20261112'
for line in (previous/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1);assert hashlib.sha256((previous/name).read_bytes()).hexdigest()==digest
(H/'verification/FINAL_CHECK.json').write_text(json.dumps(dict(status='PASS',checks=checks,no_text_collisions=True,no_clipping=True,previous_seal='PASS',all_other_elements_and_values_identical=True),indent=2)+'\n')
print('PASS exactly one matching6pt top AP title added; all other SVG elements identical; no text clipping/collision; previous seal intact')
