"""Verify frozen values, diagram semantics, vector preservation and actual PNGs."""
from pathlib import Path
import csv,json,hashlib,itertools
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parents[1];R=H.parents[1]
NS={'s':'http://www.w3.org/2000/svg'};ET.register_namespace('',NS['s'])
def read(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    for row in read(H/'source_data/SOURCE_PROVENANCE.tsv'):assert sha(Path(row['path']))==row['sha256'],row['path']
    apfile=H/'source_data/AP_PRIMARY_SUMMARY.tsv'
    assert apfile.read_bytes()==(R/'audit/fig3c_independent_publication_audit_20261110/results/AP_SUMMARY.tsv').read_bytes()
    ap=read(apfile)
    original=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    retained=[ET.tostring(n) for n in list(original.findall('.//s:svg/s:g',NS)[0])[:173]]
    ref=np.asarray(Image.open(H/'source_data/BASE_ASSEMBLY.png').convert('RGBA'));height,width=ref.shape[:2]
    x=(np.arange(width)+.5)/(450/72);y=(np.arange(height)+.5)/(450/72);outside=(x[None,:]<354)|(y[:,None]<140)
    rows=[]
    for layout in ['A','B']:
        panel=ET.parse(H/f'figures/Fig3c_{layout}.svg').getroot();full=ET.parse(H/f'figures/Fig3_{layout}.svg').getroot()
        assert panel.get('viewBox')=='0 0 156.24 330.55' and full.get('viewBox')==original.get('viewBox')
        inner=full.findall('.//s:svg/s:g',NS)[0];assert [ET.tostring(n) for n in inner]==retained
        assert full.find('.//s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
        texts=[''.join(n.itertext()).strip() for n in panel.findall('.//s:text',NS)]
        content=' '.join(texts).lower()
        assert not any(t in content for t in ['enrichment','interval','recall','top-5','gene-associated ranking','localization','bin','hot or not'])
        assert not panel.findall('.//s:image',NS)
        label=panel.find('.//s:text[@id="panel_c"]',NS)
        assert (float(label.get('x'))+354,float(label.get('y'))+140)==(355.97,148.58)
        assert sum(t=='Average precision' for t in texts)==1
        checked=0
        for i,m in enumerate(['H3K4me3','H3K27me3']):
            x0,x1=(45+58*i,90+58*i) if layout=='A' else (103,148)
            for k in ['model_mean','position_mean','position_max','prevalence']:
                v=float(next(r['mean'] for r in ap if r['mark']==m and r['scoring']==k))
                if k=='prevalence':
                    glyph=panel.find(f'.//s:line[@id="{m}_AP_reference"]',NS);actual=float(glyph.get('x1'))
                    label=panel.find(f'.//s:text[@id="{m}_AP_reference_label"]',NS)
                    assert glyph.get('stroke-dasharray')
                else:
                    glyph=panel.find(f'.//s:circle[@id="{m}_{k}_dot"]',NS);actual=float(glyph.get('cx'))
                    stem=panel.find(f'.//s:line[@id="{m}_{k}_stem"]',NS);assert float(stem.get('x1'))==x0
                    label=panel.find(f'.//s:text[@id="{m}_{k}_value"]',NS)
                    assert glyph.get('fill')==({'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}[m] if k=='model_mean' else '#858585')
                assert abs(actual-(x0+(x1-x0)*v))<1e-10
                assert f'{v:.4f}' in ''.join(label.itertext());checked+=1
            region=panel.find(f'.//s:rect[@data-role="annotation_region"][@data-mark="{m}"]',NS)
            lo=float(region.get('x'));hi=lo+float(region.get('width'));tss=float(region.get('data-tss'))
            if i==0:assert abs((lo+hi)/2-tss)<1e-10
            else:
                assert region.get('data-kind')=='entire_gene_body'
                assert abs(lo-float(region.get('data-gene-start')))<1e-10
                assert abs(hi-float(region.get('data-gene-end')))<1e-10
            mean=panel.find(f'.//s:g[@data-role="region_mean"][@data-mark="{m}"]',NS)
            assert mean.get('data-aggregation')=='covered_base_weighted_mean'
            assert mean.get('data-unit')=='gene_associated_region'
        assert len(panel.findall('.//s:polyline[@data-role="illustrative_prediction"]',NS))==2
        assert panel.findall('.//s:g[@data-role="independent_observed_labels"]',NS)
        assert sum(t=='+' for t in texts)>=2 and '−' in texts
        for n in panel.findall('.//s:polyline',NS):assert n.get('data-role') in [None,'illustrative_prediction']
        a=np.asarray(Image.open(H/f'figures/Fig3_{layout}.png').convert('RGBA'));assert a.shape==ref.shape
        count=int(np.any(a!=ref,axis=2)[outside].sum());assert count==0,(layout,count)
        bounds=json.loads((H/f'verification/TEXT_BOUNDS_{layout}.json').read_text());collisions=[]
        for b in bounds:
            assert b['size_pt']>=5
            assert b['left']>=0 and b['right']<=156.24 and b['top']>=0 and b['bottom']<=330.55,b
        for a,b in itertools.combinations(bounds,2):
            dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
            if dx>.25 and dy>.25:collisions.append([a['text'],b['text'],dx,dy])
        assert not collisions,collisions
        assert all(n.get('font-family')=='Arial' for n in panel.findall('.//s:text',NS))
        assert '29,994; 15 groups' in texts and '29,987; 28 groups' in texts
        rows.append(dict(layout=layout,AP_values_and_guides_verified=checked,retained_ab_subtrees=173,changed_pixels_outside_c=count,
            schematic_semantics_verified=True,intervals_enrichment_and_titles_absent=True,shared_AP_title=True,
            text_characters=sum(map(len,texts)),text_objects=len(texts),font_sizes=sorted({b['size_pt'] for b in bounds}),text_collisions=collisions))
    previous=ET.parse(R/'audit/fig3c_annotation_enrichment_layout_20261110/figures/Fig3c_B.svg').getroot()
    oldchars=sum(len(''.join(n.itertext()).strip()) for n in previous.findall('.//s:text',NS))
    (H/'verification/VALIDATION.json').write_text(json.dumps(dict(status='PASS',layouts=rows,previous_AP_enrichment_characters=oldchars,
        no_new_scientific_evaluation=True,actual_final_size_PNG_comparison=True),indent=2)+'\n')
    print(json.dumps(dict(status='PASS',layouts=rows,previous_characters=oldchars),indent=2))
if __name__=='__main__':main()
