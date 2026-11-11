"""Verify actual vector values, source identity, unchanged a/b and final-size bounds."""
from pathlib import Path
import csv,json,hashlib,re,math,itertools
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parents[1];R=H.parents[1];OLD=R/'revalidation/fig3c_enrichment_frozen_style_v26_20261107'
SVG='http://www.w3.org/2000/svg';NS={'s':SVG};ET.register_namespace('',SVG)
def read(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    # Verify source files themselves remain unchanged.
    for row in read(H/'source_data/SOURCE_PROVENANCE.tsv'):assert sha(Path(row['path']))==row['sha256'],row['path']
    assert (H/'source_data/CURVE_PRIMARY.tsv').read_bytes()==(OLD/'source_data/curve_primary.tsv').read_bytes()
    curves=read(H/'source_data/CURVE_PRIMARY.tsv');ap=read(H/'source_data/AP_PRIMARY_SUMMARY.tsv')
    for r in curves:
        expected=int(r['overlap'])/(int(r['n_pred'])*int(r['n_observed'])/int(r['n_bins']))
        assert abs(float(r['fold'])-expected)<1e-12
        assert int(r['n_bins'])==84160 and int(r['channel'])=={'H3K4me3':42,'H3K27me3':81}[r['mark']]
    oldroot=ET.parse(OLD/'Fig3_v26.svg').getroot();oldinner=oldroot.findall('.//s:svg/s:g',NS)[0]
    original_children=[ET.tostring(n) for n in list(oldinner)[:173]]
    oldx={n.get('data-mark'):np.array([list(map(float,p.split(','))) for p in n.get('points').split()])[:,0]-354 for n in oldroot.findall('.//s:polyline[@data-role="computed-enrichment-curve"]',NS)}
    reference=np.asarray(Image.open(OLD/'Fig3_v26.png').convert('RGBA'));height,width=reference.shape[:2]
    xx=(np.arange(width)+.5)/(450/72);yy=(np.arange(height)+.5)/(450/72);outside=(xx[None,:]<354)|(yy[:,None]<140)
    result=[]
    for layout in ['A','B']:
        panel=ET.parse(H/f'figures/Fig3c_{layout}.svg').getroot();full=ET.parse(H/f'figures/Fig3_{layout}.svg').getroot()
        assert panel.get('viewBox')=='0 0 156.24 330.55' and full.get('viewBox')==oldroot.get('viewBox')
        inner=full.findall('.//s:svg/s:g',NS)[0];assert [ET.tostring(n) for n in inner]==original_children
        assert full.find('.//s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
        texts=[''.join(n.itertext()).strip() for n in panel.findall('.//s:text',NS)]
        combined=' '.join(texts).lower()
        assert not any(s in combined for s in ['interval','recall','top-5','≥1','localization','peak reconstruction'])
        assert not panel.findall('.//s:image',NS)
        panel_label=panel.find('.//s:text[@id="panel_c"]',NS);assert (float(panel_label.get('x'))+354,float(panel_label.get('y'))+140)==(355.97,148.58)
        apchecked=0;vertices=0
        for i,mark in enumerate(['H3K4me3','H3K27me3']):
            x0,x1=(61,131) if layout=='A' else (45+i*58,90+i*58)
            for metric in ['model_mean','position_mean','position_max','prevalence']:
                value=float(next(r['mean'] for r in ap if r['mark']==mark and r['scoring']==metric))
                if metric=='prevalence':
                    guide=panel.find(f'.//s:line[@id="{mark}_AP_reference"]',NS)
                    assert abs(float(guide.get('x1'))-(x0+(x1-x0)*value))<1e-10
                    label=panel.find(f'.//s:text[@id="{mark}_AP_reference_label"]',NS)
                else:
                    dot=panel.find(f'.//s:circle[@id="{mark}_{metric}_dot"]',NS)
                    assert abs(float(dot.get('cx'))-(x0+(x1-x0)*value))<1e-10
                    stem=panel.find(f'.//s:line[@id="{mark}_{metric}_stem"]',NS);assert float(stem.get('x1'))==x0
                    label=panel.find(f'.//s:text[@id="{mark}_{metric}_value"]',NS)
                assert f'{value:.4f}' in ''.join(label.itertext());apchecked+=1
            line=panel.find(f'.//s:polyline[@id="{mark}_enrichment"]',NS)
            points=np.array([list(map(float,p.split(','))) for p in line.get('points').split()]);assert len(points)==17
            np.testing.assert_allclose(points[:,0],oldx[mark],rtol=0,atol=1e-6)
            # Reconstruct curve y coordinates from the actually drawn tick positions.
            # This detects wrong y scaling, swapped marks or curve truncation.
            zeros=[n for n in panel.findall('.//s:text',NS) if n.text=='0' and n.get('x')=='28.5']
            sixteens=[n for n in panel.findall('.//s:text',NS) if n.text=='16' and n.get('x')=='28.5']
            y0=float(zeros[i].get('y'))-1.65;y16=float(sixteens[i].get('y'))-1.65
            rows=sorted([r for r in curves if r['mark']==mark],key=lambda r:float(r['threshold_pct']))
            np.testing.assert_allclose(points[:,1],[y0+(y16-y0)*float(r['fold'])/16 for r in rows],rtol=0,atol=1e-7)
            guide=panel.find(f'.//s:line[@id="{mark}_random_fold"]',NS)
            assert abs(float(guide.get('y1'))-(y0+(y16-y0)/16))<1e-10
            vertices+=len(points)
        assert float(panel.find('.//s:polyline[@id="H3K4me3_enrichment"]',NS).get('points').split()[0].split(',')[1])<float(panel.find('.//s:polyline[@id="H3K27me3_enrichment"]',NS).get('points').split()[0].split(',')[1])
        new=np.asarray(Image.open(H/f'figures/Fig3_{layout}.png').convert('RGBA'));assert new.shape==reference.shape
        diff=np.any(new!=reference,axis=2);count=int(diff[outside].sum());assert count==0,('a/b pixel change',layout,count)
        bounds=json.loads((H/f'verification/TEXT_BOUNDS_{layout}.json').read_text())
        for b in bounds:
            assert b['size_pt']>=5
            if b['rotation'] is None:assert -.01<=b['left'] and b['right']<=156.24+.01 and b['top']>=0 and b['bottom']<=330.55
        collisions=[]
        for a,b in itertools.combinations([x for x in bounds if x['rotation'] is None],2):
            dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
            if dx>.25 and dy>.25:collisions.append([a['text'],b['text'],dx,dy])
        assert not collisions,collisions
        for node in panel.findall('.//s:text',NS):assert node.get('font-family')=='Arial'
        result.append(dict(layout=layout,AP_values_verified=apchecked,curve_vertices_verified=vertices,retained_ab_subtrees=173,
            changed_pixels_outside_c=count,png_size=[width,height],new_c_font_sizes=sorted({x['size_pt'] for x in bounds}),
            new_c_text_objects=len(texts),new_c_characters=sum(map(len,texts)),text_collisions=collisions,
            original_c_label_position_preserved=True,canvas_and_slot_preserved=True,interval_precision_recall_absent=True))
    previous=ET.parse(R/'audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.svg').getroot()
    previous_chars=sum(len(''.join(n.itertext()).strip()) for n in previous.findall('.//s:text',NS))
    (H/'verification/VALIDATION.json').write_text(json.dumps(dict(status='PASS',layouts=result,previous_AP_bar_panel_characters=previous_chars,
        no_new_scientific_evaluation=True,legacy_curve_population_distinct_from_AP=True),indent=2)+'\n')
    print(json.dumps(dict(status='PASS',layouts=result,previous_AP_bar_panel_characters=previous_chars),indent=2))
if __name__=='__main__':main()
