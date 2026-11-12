"""Bounded artwork checks; not a new scientific evaluation."""
from pathlib import Path
import copy, hashlib, itertools, json, sys
import xml.etree.ElementTree as E
import numpy as np
from PIL import Image
from font_identity import font_identity
import build

H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'};E.register_namespace('',NS['s'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    records=[];sources=json.loads((H/'source_data/INPUTS.json').read_text())
    for row in sources:
        assert sha(R/row['source'])==row['sha256']
        assert sha(H/row['snapshot'])==row['sha256']
    prior=json.loads((H/'source_data/PRIOR_NUMERICAL_CHECK.json').read_text())
    assert prior['status']=='PASS'
    data=json.loads((H/'source_data/SUMMARY.json').read_text())
    base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    original_objects=[E.tostring(n) for n in base if n.get('id')!='revised_panel_c']
    ref=np.asarray(Image.open(H/'source_data/BASE_ASSEMBLY.png').convert('RGBA'))
    pdf_ref=np.asarray(Image.open(H/'verification/source_pdf150.png').convert('RGBA'))
    for kind in ['refined']:
        root=E.parse(H/'figures/Fig3c.svg').getroot()
        full=E.parse(H/'figures/Fig3.svg').getroot()
        assert root.get('viewBox')=='0 0 156.24 330.55'
        assert full.get('viewBox')==base.get('viewBox')=='0 0 510.24 470.55'
        assert full.find('s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
        assert [E.tostring(n) for n in full if n.get('id')!='revised_panel_c']==original_objects
        # Check actual rendered pixels outside the entire established c slot.
        for a,b,dpi in [(ref,np.asarray(Image.open(H/'figures/Fig3.png').convert('RGBA')),450),
                        (pdf_ref,np.asarray(Image.open(H/'verification/Fig3_pdf150.png').convert('RGBA')),150)]:
            assert a.shape==b.shape
            x=(np.arange(a.shape[1])+.5)/(dpi/72);y=(np.arange(a.shape[0])+.5)/(dpi/72)
            outside=(x[None,:]<354)|(y[:,None]<140)
            assert not np.any(a!=b,axis=2)[outside].any()
        bounds=json.loads((H/f'verification/TEXT_{kind}.json').read_text())
        for b in bounds:
            assert b['size']>=5 and b['left']>=0 and b['right']<=156.24+.01
            assert b['top']>=0 and b['bottom']<=330.55+.01,b
        for a,b in itertools.combinations(bounds,2):
            dx=min(a['right'],b['right'])-max(a['left'],b['left'])
            dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
            assert dx<=.25 or dy<=.25,(a['text'],b['text'],dx,dy)
        texts=root.findall('.//s:text',NS)
        assert all(n.get('font-family')=='Arial' for n in texts)
        content=' '.join(n.text or '' for n in texts)
        assert 'Schematic' not in content and content.count('Random expectation')==2
        assert 'Prevalence' not in content and 'precision/recall' not in content.lower()
        # Exactly the requested artwork changes, and no other c content/geometry changes.
        previous=E.parse(H/'source_data/PREVIOUS_PANEL.svg').getroot()
        removed=[n for n in previous.findall('s:text',NS) if n.text=='Schematic']
        assert len(removed)==1;previous.remove(removed[0])
        normalized=copy.deepcopy(root);adjusted=0
        for node in normalized:
            if node.tag.endswith('circle') and node.get('cy')=='112':
                assert node.get('cx') in ['13','17','84'];node.set('cy','103');adjusted+=1
            elif node.tag.endswith('text') and node.text in ['Phytoformer','Position-only control']:
                assert node.get('y')=='113.8';node.set('y','104.8');adjusted+=1
            elif node.tag.endswith('text') and node.text=='Average precision':
                assert node.get('y')=='326.11';node.set('y','329');adjusted+=1
        assert adjusted==6 and E.tostring(normalized)==E.tostring(previous)
        bt=[n for n in full.findall('.//s:text',NS) if (n.text or '').startswith('Scaffold 4:')]
        ct=[n for n in root.findall('s:text',NS) if n.text=='Average precision']
        assert len(bt)==len(ct)==1
        assert abs(float(bt[0].get('y'))-(140+float(ct[0].get('y'))))<1e-12
        assert float(ct[0].get('x'))==(15+144)/2
        legend_bottom=max(b['bottom'] for b in bounds if b['text'] in ['Phytoformer','Position-only control'])
        heading_top=next(b['top'] for b in bounds if b['text']=='H3K4me3')
        assert heading_top-legend_bottom>5
        checks=[]
        for mark,d in data.items():
            for key,value in [('model',d['AP']['model_mean']),('control',d['AP'][d['selected_control']]),('random',d['prevalence'])]:
                point=root.find(f'.//*[@id="{mark}_{key}"]',NS)
                assert float(point.get('data-value'))==value
                x=float(point.get('x1') if key=='random' else point.get('cx'))
                assert abs(x-(15+129*value))<1e-10
                label=root.find(f'.//s:text[@id="{mark}_{key}_value"]',NS)
                assert f'{value:.3f}' in label.text
                checks.append(dict(mark=mark,metric=key,underlying_value=value,display=f'{value:.3f}'))
            domain=root.find(f'.//s:g[@id="{mark}_domain"]',NS)
            lo,hi=map(int,[domain.get('data-genomic-start'),domain.get('data-genomic-end')])
            if mark=='H3K4me3':assert (lo,hi)==(3500-2000,3500+2000)
            else:assert (lo,hi)==(3500,10500)
            band=domain.find('s:rect',NS)
            assert abs(float(band.get('x'))-build.Drawing.xp(lo))<1e-10
            assert abs(float(band.get('width'))-(build.Drawing.xp(hi)-build.Drawing.xp(lo)))<1e-10
            for role,color in [('predicted',build.COLORS[mark]),('measured',build.ORANGE)]:
                trace=root.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
                assert trace.get('data-conceptual')=='true' and trace.get('fill')==color and float(trace.get('fill-opacity'))==.5
        for mark in data:
            pred=root.find(f'.//s:path[@id="{mark}_predicted_illustration"]',NS)
            obs=root.find(f'.//s:path[@id="{mark}_measured_illustration"]',NS)
            assert pred.get('data-baseline')==obs.get('data-baseline')
            assert pred.get('d')!=obs.get('d')
        genes=[n for n in root.findall('.//s:g',NS) if n.get('data-gene-start') is not None]
        assert len(genes)==2
        for gene in genes:
            assert gene.get('data-TSS')=='3500' and gene.get('data-gene-end')=='10500'
            assert len(gene.findall('s:rect',NS))==3
        # Rebuild in memory using final rendering code, no original output overwritten.
        redraw=build.Drawing(kind);redraw.refine()
        assert E.tostring(redraw.root)==E.tostring(root)
        other=copy.deepcopy(base);other.remove(other.find('s:g[@id="revised_panel_c"]',NS))
        g=build.add(other,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in redraw.root:g.append(copy.deepcopy(child))
        assert E.tostring(other)==E.tostring(full)
        fonts=[]
        for stem in ['Fig3c','Fig3']:
            fonts.append(dict(file=stem+'.pdf',fonts=font_identity(H/'figures'/(stem+'.pdf'))))
        records.append(dict(candidate=kind,AP=checks,minimum_text_pt=min(b['size'] for b in bounds),
            text_collisions=0,clipped_text=0,a_b_objects_unchanged=True,outside_c_pixels_changed_PNG450_PDF150=0,
            conceptual_genes=len(genes),schematic_allocation_fraction=82/330.55,AP_allocation_fraction=1-82/330.55,native_standalone_mm=[156.24/72*25.4,330.55/72*25.4],
            byte_identical_rebuild=True,PDF_fonts=fonts,exactly_three_requested_edits=True,
            axis_title_global_baseline_pt=float(bt[0].get('y')),AP_legend_shift_pt=9,
            legend_to_H3K4me3_heading_gap_pt=heading_top-legend_bottom))
    seals=[]
    for rel in ['audit/fig3c_AP_hierarchy_refinement_20261112','audit/fig3c_biological_AP_candidates_20261112','audit/fig3c_PR_AP_candidates_20261111','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22']:
        folder=R/rel;n=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected,(folder,name);n+=1
        seals.append(dict(package=rel,files=n,status='PASS'))
    import matplotlib,platform
    result=dict(status='PASS',scope='rendering/layout only, inherited validated metrics, no new evaluation',
        candidates=records,source_snapshots=len(sources),protected_seals=seals,
        versions=dict(python=platform.python_version(),numpy=np.__version__,matplotlib=matplotlib.__version__))
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
    assert json.loads((H/'verification/BASELINE_CHECK.json').read_text())['status']=='PASS'
    print('PASS only requested edits: label removed, legend+9pt, exact shared title baseline466.11pt; all values, other geometry, fonts and a/b unchanged')

if __name__=='__main__':main()
