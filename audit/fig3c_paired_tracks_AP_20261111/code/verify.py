"""Check rendered values and illustrative geometry, never rerun the scientific analysis."""
from pathlib import Path
import csv,json,hashlib,itertools
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parents[1];R=H.parents[1];NS={'s':'http://www.w3.org/2000/svg'};ET.register_namespace('',NS['s'])
def read(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    for row in read(H/'source_data/SOURCE_PROVENANCE.tsv'):assert sha(Path(row['path']))==row['sha256'],row['path']
    source=H/'source_data/AP_PRIMARY_SUMMARY.tsv';assert source.read_bytes()==(R/'audit/fig3c_independent_publication_audit_20261110/results/AP_SUMMARY.tsv').read_bytes()
    ap=read(source);base=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    full=ET.parse(H/'figures/Fig3.svg').getroot();panel=ET.parse(H/'figures/Fig3c.svg').getroot()
    assert base.get('viewBox')==full.get('viewBox')=='0 0 510.24 470.55';assert panel.get('viewBox')=='0 0 156.24 330.55'
    retained=[ET.tostring(n) for n in base.findall('.//s:svg/s:g',NS)[0]];assert len(retained)==173
    assert [ET.tostring(n) for n in full.findall('.//s:svg/s:g',NS)[0]]==retained
    assert full.find('s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
    # Every root object outside c must also remain identical.
    assert [ET.tostring(n) for n in full if n.get('id')!='revised_panel_c']==[ET.tostring(n) for n in base if n.get('id')!='revised_panel_c']
    label=panel.find('.//s:text[@id="panel_c"]',NS);assert (float(label.get('x'))+354,float(label.get('y'))+140)==(355.97,148.58)
    texts=[''.join(n.itertext()).strip() for n in panel.findall('.//s:text',NS)]
    assert texts.count('H3K4me3')==texts.count('H3K27me3')==1
    for expected in ['Predicted','mean score','Measured','Peak cores','Genes','Observed','Average precision','Random AP']:assert texts.count(expected)==1
    assert texts.count('Marked')==texts.count('Unmarked')==2
    assert not any(t in ' '.join(texts).lower() for t in ['enrichment','reciprocal','correlation','interval precision','workflow','top-5','gene-associated ranking'])
    assert not panel.findall('.//s:image',NS) and not panel.findall('.//s:marker',NS)
    checked=0;geometry=json.loads((H/'source_data/ILLUSTRATIVE_GEOMETRY.json').read_text())
    for i,m in enumerate(['H3K4me3','H3K27me3']):
        x0=40+i*60;x1=x0+53
        for k in ['model_mean','position_mean','position_max','prevalence']:
            val=float(next(r['mean'] for r in ap if r['mark']==m and r['scoring']==k))
            if k=='prevalence':
                g=panel.find(f'.//s:line[@id="{m}_AP_reference"]',NS);actual=float(g.get('x1'));assert g.get('stroke-dasharray')
                lab=panel.find(f'.//s:text[@id="{m}_AP_reference_label"]',NS)
            else:
                g=panel.find(f'.//s:circle[@id="{m}_{k}_dot"]',NS);actual=float(g.get('cx'))
                lab=panel.find(f'.//s:text[@id="{m}_{k}_value"]',NS)
                assert g.get('fill')==({'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}[m] if k=='model_mean' else '#858585')
            assert abs(actual-(x0+(x1-x0)*val))<1e-10;assert lab.text==f'{val:.4f}';checked+=1
        ys=[float(panel.find(f'.//s:circle[@id="{m}_{k}_dot"]',NS).get('cy')) for k in ['model_mean','position_mean','position_max']]
        assert ys==[209,249,289]
        prediction=panel.find(f'.//s:path[@data-role="illustrative_prediction"][@data-mark="{m}"]',NS)
        measured=panel.find(f'.//s:path[@data-role="illustrative_experimental_signal"][@data-mark="{m}"]',NS)
        assert prediction.get('data-score-aggregation')=='eligible_base_weighted_region_mean'
        assert measured.get('fill')=='#F28E1C' and measured.get('data-label-source')=='independent_peak_cores_not_raw_signal_amplitude'
        meta=geometry[i];assert meta['mark']==m and meta['illustrative'] and meta['fictional_coordinates']
        assert meta['signal_span_pt']==[x0,x1]
        assert all(p['span_pt']==[x0,x1] for p in meta['profiles'])
        assert [p['role'] for p in meta['profiles']]==['prediction','experimental']
        assert [p['baseline_pt'] for p in meta['profiles']]==[73,107]
        for j,ex in enumerate(meta['examples']):
            lo,hi=ex['region_bp'];gs,ge=ex['gene_bp']
            if i==0:assert [lo,hi]==[ex['TSS_bp']-2000,ex['TSS_bp']+2000]
            else:assert [lo,hi]==[gs,ge]
            overlap=sum(max(0,min(hi,b)-max(lo,a)) for a,b in meta['experimental_cores_bp'])
            assert overlap==ex['core_overlap_toy_bp'] and int(overlap>=128)==ex['observed_label']
            r=panel.find(f'.//s:rect[@data-role="annotation_region"][@data-mark="{m}"][@data-example="{j}"]',NS)
            np.testing.assert_allclose([float(r.get('x')),float(r.get('x'))+float(r.get('width'))],[x0+53*lo/20000,x0+53*hi/20000],rtol=0,atol=1e-10)
            observed=panel.find(f'.//s:text[@id="{m}_observed_{j}"]',NS)
            assert observed.text==('Marked' if ex['observed_label'] else 'Unmarked')
        assert [e['observed_label'] for e in meta['examples']]==[1,0]
    bounds=json.loads((H/'verification/TEXT_BOUNDS.json').read_text());collisions=[]
    for b in bounds:assert b['size_pt']>=5 and b['left']>=0 and b['right']<=156.24 and b['top']>=0 and b['bottom']<=330.55,b
    for a,b in itertools.combinations(bounds,2):
        dx=min(a['right'],b['right'])-max(a['left'],b['left']);dy=min(a['bottom'],b['bottom'])-max(a['top'],b['top'])
        if dx>.25 and dy>.25:collisions.append([a['text'],b['text'],dx,dy])
    assert not collisions,collisions
    assert all(n.get('font-family')=='Arial' for n in panel.findall('.//s:text',NS))
    ref=np.asarray(Image.open(H/'source_data/BASE_ASSEMBLY.png').convert('RGBA'));actual=np.asarray(Image.open(H/'figures/Fig3.png').convert('RGBA'));assert actual.shape==ref.shape
    h,w=ref.shape[:2];x=(np.arange(w)+.5)/(450/72);y=(np.arange(h)+.5)/(450/72);outside=(x[None,:]<354)|(y[:,None]<140)
    changed=int(np.any(actual!=ref,axis=2)[outside].sum());assert changed==0,changed
    result=dict(status='PASS',AP_values_and_guides_verified=checked,retained_ab_subtrees=173,all_root_objects_outside_c_identical=True,
        changed_pixels_outside_c=changed,paired_tracks_same_coordinates=True,toy_annotation_and_peak_label_rules_verified=True,
        real_scientific_metrics_recomputed=False,AP_rows_pt=[209,249,289],schematic_bottom_pt=155,text_objects=len(texts),
        text_characters=sum(map(len,texts)),font_sizes=sorted({b['size_pt'] for b in bounds}),text_collisions=collisions)
    (H/'verification/VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
