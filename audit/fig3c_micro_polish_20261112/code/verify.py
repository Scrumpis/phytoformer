"""Check requested direct-row presentation, exact scales/values, and preserved a/b."""
from pathlib import Path
import copy,hashlib,itertools,json,re
import xml.etree.ElementTree as E
import numpy as np
from PIL import Image
import build
from theme import ROLE_SIZE,FAMILY,SIZES
from font_identity import font_identity
from axis_titles import normalize_axis_titles
from panel_labels import align_panel_b
H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'};E.register_namespace('',NS['s'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pts(n):return np.array([float(v) for v in re.findall(r'-?\d+(?:\.\d+)?',n.get('d'))]).reshape(-1,2)
def main():
    for row in json.loads((H/'source_data/INPUTS.json').read_text()):
        assert sha(R/row['source'])==row['sha256'] and sha(H/row['snapshot'])==row['sha256']
    root=E.parse(H/'figures/Fig3c.svg').getroot();old=E.parse(H/'source_data/PREVIOUS_PANEL.svg').getroot()
    full=E.parse(H/'figures/Fig3.svg').getroot();base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    assert full.get('viewBox')==base.get('viewBox')=='0 0 510.24 470.55'
    assert root.get('viewBox')=='0 0 156.24 330.55'
    expected_base=copy.deepcopy(base);axis_changes=normalize_axis_titles(expected_base)
    assert axis_changes==[]
    tag_change=align_panel_b(expected_base)
    assert tag_change['b_shift_x_pt']==1.38 and tag_change['b_shift_y_pt']==0
    assert [E.tostring(n) for n in full if n.get('id')!='revised_panel_c']==[E.tostring(n) for n in expected_base if n.get('id')!='revised_panel_c']
    assert full.find('s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
    def tag(tree,letter):return next(n for n in tree.iter() if n.tag.endswith('text') and ''.join(n.itertext())==letter)
    a,b,c=map(lambda v:tag(full,v),'abc')
    oldb=tag(base,'b');attrs=dict(oldb.attrib);attrs['x']=a.get('x')
    assert b.attrib==attrs and b.get('y')==oldb.get('y')=='148.58'
    assert float(c.get('y'))+140==float(b.get('y'))
    assert ROLE_SIZE['row_label']==ROLE_SIZE['axis_title']==6

    texts=root.findall('s:text',NS);bounds=json.loads((H/'verification/TEXT_refined.json').read_text())
    for n in texts:assert n.get('font-family')==FAMILY and float(n.get('font-size'))==ROLE_SIZE[n.get('data-text-role')]
    for b in bounds:
        assert b['size']>=5 and b['left']>=0 and b['right']<=156.24+.01
        assert b['top']>=0 and b['bottom']<=330.55+.01,b
    for a,b in itertools.combinations(bounds,2):
        dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
        assert dx<=.25 or dy<=.25,(a['text'],b['text'],dx,dy)
    labels=[n.text for n in texts]
    headings=[n for n in texts if n.get('data-text-role')=='assay_heading']
    assert [n.text for n in headings]==['H3K4me3','H3K27me3']
    assert [float(n.get('y')) for n in headings]==[22,185]
    assert all(float(n.get('font-size'))==6.5 for n in headings)
    old_heading=next(n for n in old.findall('s:text',NS) if n.text=='H3K4me3')
    assert headings[0].get('y')==old_heading.get('y')=='22'
    for n in texts:
        if n.get('data-text-role') not in ['assay_heading','axis_title','panel_tag','row_label']:assert float(n.get('font-size'))==5
    for word in ['Predicted','Measured','Gene annotation','Phytoformer','Position-only control']:assert labels.count(word)==2
    assert labels.count('Average precision')==1
    assert not any('Random expectation' in s or 'Schematic' in s for s in labels)
    assert len(root.findall('s:circle',NS))==4,'Only four AP points, no extra AP legend'
    checks=[];stats=json.loads((H/'source_data/SUMMARY.json').read_text());children=list(root)
    for i,(mark,d) in enumerate(stats.items()):
        top=22+163*i;ym=top+93;yc=top+110;ya=top+126
        for key,value,y in [('model',d['AP']['model_mean'],ym),('control',d['AP'][d['selected_control']],yc),('random',d['prevalence'],ya)]:
            node=root.find(f'.//*[@id="{mark}_{key}"]',NS);text=root.find(f'.//s:text[@id="{mark}_{key}_value"]',NS)
            x=float(node.get('cx') if key!='random' else node.get('x1'))
            assert float(node.get('data-value'))==value and abs(x-(64+82*value))<1e-10
            assert f'{value:.3f}' in text.text
            if key!='random':
                assert float(node.get('cy'))==y
                assert float(text.get('x'))==x+5 and float(text.get('y'))==y+1.7
                row=root.find(f'.//s:text[@id="{mark}_{key}_row_label"]',NS)
                assert row.text==('Phytoformer' if key=='model' else 'Position-only control')
                assert row.get('x')=='8' and float(row.get('y'))==y+1.7
            else:
                assert text.text==f'Random AP = {value:.3f}' and float(text.get('y'))==ym-9
                assert float(node.get('y1'))==ym-6 and float(node.get('y2'))==ya
                assert node.get('x1')==node.get('x2')
                assert float(node.get('stroke-width'))==SIZES['STROKE_HAIRLINE_PT']
            checks.append(dict(mark=mark,metric=key,value=value,display=f'{value:.3f}',x=x,y=y))
        axis=root.find(f'.//s:line[@id="{mark}_x_axis"]',NS)
        assert [float(axis.get(k)) for k in ['x1','x2','y1','y2']]==[64,146,ya,ya]
        assert float(axis.get('stroke-width'))==SIZES['STROKE_AXIS_PT']
        for v in [0,.5,1]:
            tick=root.find(f'.//s:line[@id="{mark}_tick_{v:g}"]',NS)
            assert float(tick.get('x1'))==float(tick.get('x2'))==64+82*v
            assert float(tick.get('y1'))==ya and float(tick.get('y2'))==ya+SIZES['TICK_LENGTH_PT']
            label=root.find(f'.//s:text[@id="{mark}_tick_label_{v:g}"]',NS)
            assert label.text==f'{v:g}' and float(label.get('y'))==ya+9
        # Inside the quantitative area, only the vertical null, x axis and x ticks exist.
        allowed={mark+'_random',mark+'_x_axis'}|{mark+f'_tick_{v:g}' for v in [0,.5,1]}
        for n in root.findall('s:line',NS):
            y0,y1=sorted([float(n.get('y1')),float(n.get('y2'))])
            if y0>=top+85 and y1<=ya+SIZES['TICK_LENGTH_PT']:assert n.get('id') in allowed
        ref=root.find(f'.//s:line[@id="{mark}_random"]',NS)
        gray=root.find(f'.//s:circle[@id="{mark}_control"]',NS)
        assert children.index(ref)<children.index(gray),'Reference must render behind points'
        if i==1:assert abs(float(ref.get('x1'))-float(gray.get('cx')))<.001
        domain=root.find(f'.//s:g[@id="{mark}_domain"]',NS);band=domain.find('s:rect',NS)
        region=root.find(f'.//s:text[@id="{mark}_region_label"]',NS)
        assert abs(float(region.get('x'))-(float(band.get('x'))+float(band.get('width'))/2))<1e-10
        assert float(region.get('y'))==float(band.get('y'))+float(band.get('height'))+8
        assert region.get('text-anchor')=='middle'
        gene=root.find(f'.//s:g[@id="{mark}_gene"]',NS);oldgene=old.find(f'.//s:g[@id="{mark}_gene"]',NS)
        assert gene.attrib==oldgene.attrib and len(gene.findall('s:rect',NS))==3
        for a,b in zip(oldgene.findall('s:rect',NS),gene.findall('s:rect',NS)):
            for key in ['x','width','height','fill']:assert a.get(key)==b.get(key)
        for role in ['predicted','measured']:
            a=old.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
            b=root.find(f'.//s:path[@id="{mark}_{role}_illustration"]',NS)
            aa,bb=pts(a),pts(b);np.testing.assert_array_equal(aa[:,0],bb[:,0])
            shift=(top+44)-float(a.get('data-baseline'))
            np.testing.assert_allclose(bb[:,1]-aa[:,1],shift,rtol=0,atol=1e-9)
            for key in ['fill','fill-opacity','stroke','stroke-width']:assert a.get(key)==b.get(key)
        # Legend swatches retain each assay's actual profile/gene colors.
        keylines=[n for n in root.findall('s:line',NS) if float(n.get('y1'))==float(n.get('y2'))==top+13]
        assert [n.get('stroke') for n in keylines]==[build.COLORS[mark],build.ORANGE,'#777777']
    ct=next(n for n in texts if n.text=='Average precision')
    bt=next(n for n in full.findall('.//s:text',NS) if (n.text or '').startswith('Scaffold 4:'))
    assert float(ct.get('x'))==(64+146)/2 and 140+float(ct.get('y'))==float(bt.get('y'))==466.11
    assert ct.get('y')==next(n.get('y') for n in old.findall('s:text',NS) if n.text=='Average precision')
    upper_tick=root.find('.//s:text[@id="H3K4me3_tick_label_0"]',NS)
    assert 185-float(upper_tick.get('y'))==28
    assert root.find('s:text[@id="panel_c"]',NS).attrib==old.find('s:text[@id="panel_c"]',NS).attrib
    pixels=[]
    for dpi,a,b in [(450,H/'source_data/BASE_ASSEMBLY.png',H/'figures/Fig3.png'),(150,H/'verification/source_pdf150.png',H/'verification/Fig3_pdf150.png')]:
        x=np.asarray(Image.open(a).convert('RGBA'));y=np.asarray(Image.open(b).convert('RGBA'));assert x.shape==y.shape
        xx=(np.arange(x.shape[1])+.5)/(dpi/72);yy=(np.arange(x.shape[0])+.5)/(dpi/72)
        outside=(xx[None,:]<354)|(yy[:,None]<140)
        changed=np.any(x!=y,axis=2)
        b_tag=(xx[None,:]>=0)&(xx[None,:]<=10)&(yy[:,None]>=140)&(yy[:,None]<=152)
        assert not changed[outside & ~b_tag].any()
        pixels.append(dict(dpi=dpi,changed_b_tag_pixels=int(changed[outside].sum()),changed_other_pixels_outside_c=0))
    drawing=build.Drawing('refined');drawing.refine();assert E.tostring(drawing.root)==E.tostring(root)
    fresh=copy.deepcopy(expected_base);fresh.remove(fresh.find('s:g[@id="revised_panel_c"]',NS));g=build.add(fresh,'g',id='revised_panel_c',transform='translate(354 140)')
    for child in drawing.root:g.append(copy.deepcopy(child))
    assert E.tostring(fresh)==E.tostring(full)
    fonts=[dict(file=stem+'.pdf',fonts=font_identity(H/'figures'/(stem+'.pdf'))) for stem in ['Fig3','Fig3c']]
    seals=[]
    for rel in ['audit/fig3c_anchor_spacing_final_20261112','audit/fig3c_direct_rows_final_20261112','audit/fig3c_assay_modules_polish_20261112','audit/fig3c_theme_spacing_refinement_20261112','audit/fig3c_independent_publication_audit_20261110','manuscript/figure3_candidate_v22']:
        folder=R/rel;count=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);assert sha(folder/name)==expected;count+=1
        seals.append(dict(package=rel,files=count,status='PASS'))
    result=dict(status='PASS',scope='typography and vertical-layout only; unchanged scientific metrics',values=checks,
        axes=dict(count=2,left_pt=64,right_pt=146,width_pt=82,ticks=[0,.5,1],baselines_pt=[148,311]),
        axis_title_font_changes=axis_changes,a_b_unchanged_except_b_tag_x=True,panel_label_adjustment=tag_change,
        heading_font_pt=6.5,row_label_font_pt=6,other_body_font_pt=5,axis_title_font_pt=6,
        upper_heading_anchor_pt=22,lower_title_anchor_pt=326.11,heading_positions_pt=[22,185],
        intergroup_baseline_gap_pt=28,previous_intergroup_baseline_gap_pt=20,
        no_y_axes=True,no_connecting_segments=True,no_gridlines=True,no_error_bars=True,
        separate_assay_legends=True,centered_window_labels=True,reference_points_render_above_lines=True,
        no_text_collisions=True,no_clipped_text=True,typography_pt=ROLE_SIZE,stroke_theme_pt={k:SIZES[k] for k in ['STROKE_AXIS_PT','STROKE_HAIRLINE_PT','TICK_LENGTH_PT']},
        original_profiles_and_gene_features_preserved=True,pixel_checks=pixels,PDF_fonts=fonts,
        axis_title_global_baseline_pt=466.11,byte_identical_rebuild=True,protected_seals=seals)
    (H/'verification/FINAL_CHECK.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS6.5pt headings/6pt rows and title/5pt supporting text;28pt gap, identical science/profiles; only b tag x changes outside c')
if __name__=='__main__':main()
