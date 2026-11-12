"""Verify only vertical-layout/typography changes; scientific content is invariant."""
from pathlib import Path
import copy,hashlib,itertools,json,re
import xml.etree.ElementTree as E
import numpy as np
from PIL import Image
import build
from theme import ROLE_SIZE,SIZES,FAMILY,EXISTING_TAG_PT
from font_identity import font_identity

H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'};E.register_namespace('',NS['s'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def points(node):return np.array([float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',node.get('d'))]).reshape(-1,2)

def content_preserved(old,new):
    assert old.tag==new.tag and old.text==new.text and old.tail==new.tail
    # Added role metadata is nonvisual. Only y coordinates and text sizes may change.
    allowed={'y','y1','y2','cy','data-baseline','font-size','data-text-role','d'}
    assert {k:v for k,v in old.attrib.items() if k not in allowed}=={k:v for k,v in new.attrib.items() if k not in allowed}
    assert len(old)==len(new)
    if 'd' in old.attrib:
        a,b=points(old),points(new);assert a.shape==b.shape
        np.testing.assert_array_equal(a[:,0],b[:,0])
        dy=b[:,1]-a[:,1];assert np.allclose(dy,dy[0],rtol=0,atol=1e-9)
        assert abs(dy[0])<1e-9 or abs(dy[0]+5)<1e-9
    for a,b in zip(old,new):content_preserved(a,b)

def main():
    sources=json.loads((H/'source_data/INPUTS.json').read_text())
    for row in sources:
        assert sha(R/row['source'])==row['sha256'] and sha(H/row['snapshot'])==row['sha256']
    root=E.parse(H/'figures/Fig3c.svg').getroot();old=E.parse(H/'source_data/PREVIOUS_PANEL.svg').getroot()
    full=E.parse(H/'figures/Fig3.svg').getroot();base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    assert full.get('viewBox')==base.get('viewBox')=='0 0 510.24 470.55'
    assert root.get('viewBox')=='0 0 156.24 330.55'
    assert full.find('s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
    content_preserved(old,root)
    assert [E.tostring(n) for n in full if n.get('id')!='revised_panel_c']==[E.tostring(n) for n in base if n.get('id')!='revised_panel_c']
    pixel_checks=[]
    for dpi,a,b in [(450,H/'source_data/BASE_ASSEMBLY.png',H/'figures/Fig3.png'),
                    (150,H/'verification/source_pdf150.png',H/'verification/Fig3_pdf150.png')]:
        x=np.asarray(Image.open(a).convert('RGBA'));y=np.asarray(Image.open(b).convert('RGBA'));assert x.shape==y.shape
        xs=(np.arange(x.shape[1])+.5)/(dpi/72);ys=(np.arange(x.shape[0])+.5)/(dpi/72)
        outside=(xs[None,:]<354)|(ys[:,None]<140)
        changed=int(np.any(x!=y,axis=2)[outside].sum());assert changed==0
        pixel_checks.append(dict(dpi=dpi,changed_outside_c=changed))
    bounds=json.loads((H/'verification/TEXT_refined.json').read_text())
    for n in root.findall('s:text',NS):
        assert n.get('font-family')==FAMILY and float(n.get('font-size'))==ROLE_SIZE[n.get('data-text-role')]
    for b in bounds:
        assert b['size']>=SIZES['TEXT_MIN_SIZE'] and b['left']>=0 and b['right']<=156.24+.01
        assert b['top']>=0 and b['bottom']<=330.55+.01
    for a,b in itertools.combinations(bounds,2):
        dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
        assert dx<=.25 or dy<=.25,(a['text'],b['text'],dx,dy)
    labels=[n.text for n in root.findall('s:text',NS)]
    assert labels==[n.text for n in old.findall('s:text',NS)]
    stats=json.loads((H/'source_data/SUMMARY.json').read_text());values=[]
    for i,(mark,d) in enumerate(stats.items()):
        row=182+76*i
        for key,value in [('model',d['AP']['model_mean']),('control',d['AP'][d['selected_control']]),('random',d['prevalence'])]:
            n=root.find(f'.//*[@id="{mark}_{key}"]',NS);label=root.find(f'.//s:text[@id="{mark}_{key}_value"]',NS)
            x=float(n.get('cx') if key!='random' else n.get('x1'))
            assert float(n.get('data-value'))==value and abs(x-(15+129*value))<1e-10
            assert f'{value:.3f}' in label.text
            if key!='random':assert float(n.get('cy'))==row
            assert float(label.get('y'))==row+{'model':-9,'control':11,'random':22}[key]
            values.append(dict(mark=mark,metric=key,value=value,display=f'{value:.3f}'))
        for role in ['predicted','measured']:
            n=root.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
            previous=old.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
            assert n.get('fill')==previous.get('fill') and n.get('fill-opacity')==previous.get('fill-opacity')
            expected=-5 if i==0 else 0
            np.testing.assert_allclose(points(n)[:,1]-points(previous)[:,1],expected,rtol=0,atol=1e-9)
            assert float(n.get('data-baseline'))==float(previous.get('data-baseline'))+expected
    a=root.find('.//s:g[@id="H3K4me3_domain"]/s:rect',NS);b=root.find('.//s:g[@id="H3K27me3_domain"]/s:rect',NS)
    gap=float(b.get('y'))-float(a.get('y'))-float(a.get('height'));assert gap==14
    assert float(b.get('y'))+float(b.get('height'))==80
    for n in root.findall('s:circle',NS):
        if n.get('id') is None:assert float(n.get('cy'))==128
    bt=[n for n in full.findall('.//s:text',NS) if (n.text or '').startswith('Scaffold 4:')]
    ct=[n for n in root.findall('s:text',NS) if n.text=='Average precision']
    assert len(bt)==len(ct)==1 and float(bt[0].get('y'))==140+float(ct[0].get('y'))==466.11
    assert ct[0].get('x')=='79.5'
    assert root.find('s:text[@id="panel_c"]',NS).attrib==dict(old.find('s:text[@id="panel_c"]',NS).attrib,**{'data-text-role':'panel_tag','font-size':str(EXISTING_TAG_PT)})
    # A fresh in-memory build must reproduce both SVGs exactly.
    drawing=build.Drawing('refined');drawing.refine();assert E.tostring(drawing.root)==E.tostring(root)
    fresh=copy.deepcopy(base);fresh.remove(fresh.find('s:g[@id="revised_panel_c"]',NS))
    g=build.add(fresh,'g',id='revised_panel_c',transform='translate(354 140)')
    for child in drawing.root:g.append(copy.deepcopy(child))
    assert E.tostring(fresh)==E.tostring(full)
    fonts=[dict(file=stem+'.pdf',font_identity=font_identity(H/'figures'/(stem+'.pdf'))) for stem in ['Fig3','Fig3c']]
    seals=[]
    for rel in ['audit/fig3c_final_alignment_baseline_check_20261112','audit/fig3c_AP_hierarchy_refinement_20261112','audit/fig3c_PR_AP_candidates_20261111','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22']:
        folder=R/rel;count=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected;count+=1
        seals.append(dict(package=rel,files=count,status='PASS'))
    result=dict(status='PASS',scope='only vertical-layout/typography changes; no scientific computation',
        values=values,typography_from='source_data/fig1_theme.R',roles_pt=ROLE_SIZE,
        inherited_panel_key_pt=EXISTING_TAG_PT,general_theme_panel_key_pt=SIZES['PANEL_LABEL_SIZE'],
        schematic_unit_gap_pt=gap,previous_gap_pt=9,schematic_lower_boundary_pt=80,
        AP_legend_shift_pt=16,AP_result_rows_pt=[182,258],previous_result_rows_pt=[157,253],
        AP_row_separation_pt=76,previous_AP_row_separation_pt=96,
        axis_title_global_baseline_pt=466.11,unchanged_text_and_horizontal_geometry=True,
        no_text_collisions=True,no_clipped_text=True,minimum_text_pt=min(b['size'] for b in bounds),
        pixel_checks=pixel_checks,PDF_fonts=fonts,byte_identical_rebuild=True,protected_seals=seals)
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS theme roles, wider schematic gap, lower tighter AP; all values/shapes/labels/colors and a/b unchanged; title baseline466.11pt')

if __name__=='__main__':main()
