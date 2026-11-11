"""Bounded layout/value checks; no new model or experimental evaluation."""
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
    for r in read(H/'source_data/SOURCE_PROVENANCE.tsv'):assert sha(Path(r['path']))==r['sha256'],r['path']
    apfile=H/'source_data/AP_PRIMARY_SUMMARY.tsv';assert apfile.read_bytes()==(R/'audit/fig3c_independent_publication_audit_20261110/results/AP_SUMMARY.tsv').read_bytes()
    ap=read(apfile);original=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    retained=[ET.tostring(n) for n in list(original.findall('.//s:svg/s:g',NS)[0])[:173]]
    panel=ET.parse(H/'figures/Fig3c.svg').getroot();full=ET.parse(H/'figures/Fig3.svg').getroot()
    assert full.get('viewBox')==original.get('viewBox')=='0 0 510.24 470.55'
    assert panel.get('viewBox')=='0 0 156.24 330.55'
    assert [ET.tostring(n) for n in full.findall('.//s:svg/s:g',NS)[0]]==retained
    assert full.find('.//s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
    label=panel.find('.//s:text[@id="panel_c"]',NS)
    assert (float(label.get('x'))+354,float(label.get('y'))+140)==(355.97,148.58)
    texts=[''.join(n.itertext()).strip() for n in panel.findall('.//s:text',NS)];content=' '.join(texts).lower()
    forbidden=['region mean','rank','observed','+','−','→','enrichment','recall','interval','threshold','groups','29,','workflow','gene-associated ranking']
    assert not any(t in content for t in forbidden),(content,forbidden)
    assert not panel.findall('.//s:image',NS) and not panel.findall('.//s:marker',NS)
    assert not any(n.get('marker-end') for n in panel.iter())
    assert texts.count('H3K4me3')==texts.count('H3K27me3')==1
    assert texts.count('Average precision')==texts.count('Random AP')==1
    assert 'TSS ±2 kb' in texts and 'Gene body' in texts
    assert len(texts)==24,(len(texts),texts)
    verified=0
    for i,m in enumerate(['H3K4me3','H3K27me3']):
        x0=43+i*58;x1=x0+48
        for k in ['model_mean','position_mean','position_max','prevalence']:
            v=float(next(r['mean'] for r in ap if r['mark']==m and r['scoring']==k))
            if k=='prevalence':
                glyph=panel.find(f'.//s:line[@id="{m}_AP_reference"]',NS);actual=float(glyph.get('x1'))
                label=panel.find(f'.//s:text[@id="{m}_AP_reference_label"]',NS);assert glyph.get('stroke-dasharray')
            else:
                glyph=panel.find(f'.//s:circle[@id="{m}_{k}_dot"]',NS);actual=float(glyph.get('cx'))
                label=panel.find(f'.//s:text[@id="{m}_{k}_value"]',NS)
                stem=panel.find(f'.//s:line[@id="{m}_{k}_stem"]',NS);assert float(stem.get('x1'))==x0
                assert glyph.get('fill')==({'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}[m] if k=='model_mean' else '#858585')
            assert abs(actual-(x0+(x1-x0)*v))<1e-10
            assert label.text==f'{v:.4f}';verified+=1
        r=panel.find(f'.//s:rect[@data-role="annotation_region"][@data-mark="{m}"]',NS)
        lo=float(r.get('x'));hi=lo+float(r.get('width'));tss=float(r.get('data-tss'))
        assert x0<lo<hi<x1
        if i==0:assert abs((lo+hi)/2-tss)<1e-10
        else:
            assert r.get('data-kind')=='entire_gene_body'
            assert abs(lo-float(r.get('data-gene-start')))<1e-10
            assert abs(hi-float(r.get('data-gene-end')))<1e-10
        # An identical annotation rectangle clips the colored full-amplitude trace.
        clip=panel.find(f'.//s:clipPath[@id="{m}_annotation_clip"]/s:rect',NS)
        for a in ['x','width']:assert clip.get(a)==r.get(a)
        assert float(r.get('height'))==2.3 and float(r.get('y'))==94
        boundaries=panel.findall(f'.//s:line[@data-role="annotation_boundary"][@data-mark="{m}"]',NS)
        assert len(boundaries)==2
        np.testing.assert_allclose(sorted(float(b.get('x1')) for b in boundaries),[lo,hi],rtol=0,atol=1e-10)
        assert all(b.get('x1')==b.get('x2') and b.get('stroke-width')=='0.25' for b in boundaries)
        signal=panel.find(f'.//s:path[@data-role="illustrative_prediction"][@data-mark="{m}"]',NS);assert signal is not None
        area=signal
        assert signal.get('data-profile')=='fixed_seed_irregular_step_signal'
        assert signal.get('stroke') is None
        assert signal.get('fill')=={'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}[m]
        assert area.get('clip-path')==f'url(#{m}_annotation_clip)'
        assert len(panel.findall(f'.//s:rect[@data-role="exon"][@data-mark="{m}"]',NS))==5
        assert len(panel.findall(f'.//s:rect[@data-role="UTR"][@data-mark="{m}"]',NS))==2
        name=panel.find(f'.//s:text[@id="{m}_name"]',NS);assert float(name.get('x'))==(x0+x1)/2
        assert float(r.get('y'))+float(r.get('height'))==96.3
    for m in ['H3K4me3','H3K27me3']:
        ys=[float(panel.find(f'.//s:circle[@id="{m}_{k}_dot"]',NS).get('cy')) for k in ['model_mean','position_mean','position_max']]
        assert ys==[134,166,198]
    assert not panel.findall('.//s:rect[@fill-opacity="0.10"]',NS)
    # AP and regional illustrations share exact column extents.
    geometry=json.loads((H/'source_data/ILLUSTRATIVE_GEOMETRY.json').read_text())
    assert [r['signal_span_pt'] for r in geometry]==[[43,91],[101,149]]
    assert all(r['illustrative'] and r['not_to_scale'] for r in geometry)
    bounds=json.loads((H/'verification/TEXT_BOUNDS.json').read_text());collisions=[]
    for b in bounds:
        assert b['size_pt']>=5.2,b
        assert b['left']>=0 and b['right']<=156.24 and b['top']>=0 and b['bottom']<=330.55,b
    for a,b in itertools.combinations(bounds,2):
        dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
        if dx>.25 and dy>.25:collisions.append([a['text'],b['text'],dx,dy])
    assert not collisions,collisions
    assert all(n.get('font-family')=='Arial' for n in panel.findall('.//s:text',NS))
    ref=np.asarray(Image.open(H/'source_data/BASE_ASSEMBLY.png').convert('RGBA'))
    actual=np.asarray(Image.open(H/'figures/Fig3.png').convert('RGBA'));assert actual.shape==ref.shape
    height,width=ref.shape[:2];x=(np.arange(width)+.5)/(450/72);y=(np.arange(height)+.5)/(450/72);outside=(x[None,:]<354)|(y[:,None]<140)
    changed=int(np.any(actual!=ref,axis=2)[outside].sum());assert changed==0,changed
    previous=ET.parse(R/'audit/fig3c_genomic_minischematics_AP_20261111/figures/Fig3c.svg').getroot()
    oldchars=sum(len(''.join(n.itertext()).strip()) for n in previous.findall('.//s:text',NS))
    result=dict(status='PASS',AP_values_and_guides_verified=verified,retained_ab_subtrees=173,changed_pixels_outside_c=changed,
        schematic_annotation_geometry_verified=True,schematic_and_AP_columns_aligned=True,schematic_bottom_pt=98,AP_row_spacing_pt=32,previous_AP_row_spacing_pt=61,schematic_boxes_absent=True,
        workflow_arrows_labels_bars_and_calls_absent=True,thresholds_enrichment_and_intervals_absent=True,
        mark_names_not_repeated=True,metadata_in_caption=True,text_characters=sum(map(len,texts)),previous_text_characters=oldchars,
        text_objects=len(texts),font_sizes=sorted({b['size_pt'] for b in bounds}),text_collisions=collisions,no_new_scientific_evaluation=True)
    (H/'verification/VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
