"""Check module layout and uniform graphical scaling, without evaluating new science."""
from pathlib import Path
from collections import Counter
import copy,hashlib,itertools,json,re
import xml.etree.ElementTree as E
import numpy as np
from PIL import Image
import build
from theme import ROLE_SIZE,FAMILY
from font_identity import font_identity

H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'};E.register_namespace('',NS['s'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def points(n):return np.array([float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',n.get('d'))]).reshape(-1,2)

def main():
    for row in json.loads((H/'source_data/INPUTS.json').read_text()):
        assert sha(R/row['source'])==row['sha256'] and sha(H/row['snapshot'])==row['sha256']
    root=E.parse(H/'figures/Fig3c.svg').getroot();old=E.parse(H/'source_data/PREVIOUS_PANEL.svg').getroot()
    full=E.parse(H/'figures/Fig3.svg').getroot();base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    assert full.get('viewBox')==base.get('viewBox')=='0 0 510.24 470.55'
    assert root.get('viewBox')=='0 0 156.24 330.55'
    assert full.find('s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
    assert [E.tostring(n) for n in full if n.get('id')!='revised_panel_c']==[E.tostring(n) for n in base if n.get('id')!='revised_panel_c']
    oldtexts=old.findall('s:text',NS);newtexts=root.findall('s:text',NS)
    assert Counter((n.text,n.get('data-text-role')) for n in newtexts)==Counter((n.text,n.get('data-text-role')) for n in oldtexts)
    assert Counter(n.tag for n in root.iter())==Counter(n.tag for n in old.iter()),'No new graphical objects or labels'
    for word in ['Predicted','Measured','Phytoformer','Position-only control','Average precision']:
        assert sum(n.text==word for n in newtexts)==1,'Shared legends and axis must not repeat'
    previous={(n.text,n.get('data-text-role')):n for n in oldtexts}
    for n in newtexts:
        role=n.get('data-text-role');a=previous[(n.text,role)]
        assert n.get('font-family')==FAMILY and float(n.get('font-size'))==ROLE_SIZE[role]==float(a.get('font-size'))
        for key in ['fill','font-family','font-weight']:assert n.get(key)==a.get(key)
    bounds=json.loads((H/'verification/TEXT_refined.json').read_text())
    for b in bounds:
        assert b['size']>=5 and b['left']>=0 and b['right']<=156.24+.01
        assert b['top']>=0 and b['bottom']<=330.55+.01,b
    for a,b in itertools.combinations(bounds,2):
        dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
        assert dx<=.25 or dy<=.25,(a['text'],b['text'],dx,dy)
    stats=json.loads((H/'source_data/SUMMARY.json').read_text());checks=[]
    for i,(mark,d) in enumerate(stats.items()):
        top=52+i*138;row=top+72
        heading=next(n for n in newtexts if n.text==mark);assert float(heading.get('y'))==top
        assert heading.get('x')=='8'
        for key,value in [('model',d['AP']['model_mean']),('control',d['AP'][d['selected_control']]),('random',d['prevalence'])]:
            node=root.find(f'.//*[@id="{mark}_{key}"]',NS);label=root.find(f'.//s:text[@id="{mark}_{key}_value"]',NS)
            x=float(node.get('cx') if key!='random' else node.get('x1'))
            assert float(node.get('data-value'))==value and abs(x-(8+140*value))<1e-10
            assert f'{value:.3f}' in label.text
            if key!='random':assert float(node.get('cy'))==row
            assert float(label.get('y'))==row+{'model':-9,'control':11,'random':22}[key]
            checks.append(dict(mark=mark,metric=key,value=value,display=f'{value:.3f}'))
        for role in ['predicted','measured']:
            a=old.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
            b=root.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
            aa,bb=points(a),points(b);assert aa.shape==bb.shape
            # Exact same conceptual trace, only uniform x/y scaling and translation.
            np.testing.assert_allclose((aa[:,0]-58)/88,(bb[:,0]-8)/140,rtol=0,atol=1e-7)
            np.testing.assert_allclose(bb[:,1]-(top+33),2*(aa[:,1]-float(a.get('data-baseline'))),rtol=0,atol=1.6e-5)
            assert float(b.get('data-baseline'))==top+33
            for key in ['fill','fill-opacity','stroke','stroke-opacity','stroke-width','data-conceptual']:
                assert a.get(key)==b.get(key)
        band=root.find(f'.//s:g[@id="{mark}_domain"]/s:rect',NS)
        domain=root.find(f'.//s:g[@id="{mark}_domain"]',NS)
        lo,hi=(1500,5500) if i==0 else (3500,10500)
        assert int(domain.get('data-genomic-start'))==lo and int(domain.get('data-genomic-end'))==hi
        assert float(band.get('y'))==top+10 and float(band.get('height'))==39
        assert abs(float(band.get('x'))-build.Drawing.xp(lo))<1e-10
        assert abs(float(band.get('width'))-(build.Drawing.xp(hi)-build.Drawing.xp(lo)))<1e-10
        gene=root.find(f'.//s:g[@id="{mark}_gene"]',NS);oldgene=old.find(f'.//s:g[@id="{mark}_gene"]',NS)
        assert gene.attrib==oldgene.attrib
        exons=gene.findall('s:rect',NS);oldexons=oldgene.findall('s:rect',NS)
        assert len(exons)==len(oldexons)==3
        for a,b in zip(oldexons,exons):
            assert float(b.get('height'))==3.2
            assert abs(float(b.get('width'))/float(a.get('width'))-140/88)<1e-10
            assert b.get('fill')==a.get('fill')
        checks.append(dict(mark=mark,header_y=top,signal_baseline=top+33,gene_y=top+45,AP_y=row,
            identical_internal_layout=True,graphical_trace_scale_x=140/88,graphical_trace_scale_y=2))
    bt=next(n for n in full.findall('.//s:text',NS) if (n.text or '').startswith('Scaffold 4:'))
    ct=next(n for n in newtexts if n.text=='Average precision')
    assert float(bt.get('y'))==140+float(ct.get('y'))==466.11
    assert float(ct.get('x'))==(8+148)/2
    assert root.find('s:text[@id="panel_c"]',NS).attrib==old.find('s:text[@id="panel_c"]',NS).attrib
    pixel_checks=[]
    for dpi,a,b in [(450,H/'source_data/BASE_ASSEMBLY.png',H/'figures/Fig3.png'),
                    (150,H/'verification/source_pdf150.png',H/'verification/Fig3_pdf150.png')]:
        x=np.asarray(Image.open(a).convert('RGBA'));y=np.asarray(Image.open(b).convert('RGBA'));assert x.shape==y.shape
        xx=(np.arange(x.shape[1])+.5)/(dpi/72);yy=(np.arange(x.shape[0])+.5)/(dpi/72)
        outside=(xx[None,:]<354)|(yy[:,None]<140)
        changed=int(np.any(x!=y,axis=2)[outside].sum());assert changed==0
        pixel_checks.append(dict(dpi=dpi,changed_outside_c=changed))
    redraw=build.Drawing('refined');redraw.refine();assert E.tostring(redraw.root)==E.tostring(root)
    fresh=copy.deepcopy(base);fresh.remove(fresh.find('s:g[@id="revised_panel_c"]',NS))
    g=build.add(fresh,'g',id='revised_panel_c',transform='translate(354 140)')
    for child in redraw.root:g.append(copy.deepcopy(child))
    assert E.tostring(fresh)==E.tostring(full)
    fonts=[dict(file=stem+'.pdf',fonts=font_identity(H/'figures'/(stem+'.pdf'))) for stem in ['Fig3','Fig3c']]
    seals=[]
    for rel in ['audit/fig3c_theme_spacing_refinement_20261112','audit/fig3c_final_alignment_baseline_check_20261112','audit/fig3c_PR_AP_candidates_20261111','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22']:
        folder=R/rel;count=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected;count+=1
        seals.append(dict(package=rel,files=count,status='PASS'))
    result=dict(status='PASS',scope='existing renderer refactor/layout only; no scientific computations',checks=checks,
        same_text_and_graphical_object_counts=True,one_shared_signal_legend=True,one_shared_AP_legend=True,
        one_shared_AP_axis=True,typography_pt=ROLE_SIZE,all_typography_unchanged=True,
        no_clipped_text=True,no_text_collisions=True,axis_title_global_baseline_pt=466.11,
        same_module_geometry=True,pixel_checks=pixel_checks,PDF_fonts=fonts,byte_identical_rebuild=True,protected_seals=seals)
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS stacked assay modules, uniformly scaled same examples, unchanged theme fonts/values; shared legends/axis; a/b identical')

if __name__=='__main__':main()
