"""Presentation/fictional illustration checks; no underlying analysis rerun."""
from pathlib import Path
import csv,json,hashlib,itertools
import xml.etree.ElementTree as E
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parents[1];R=H.parents[1];NS={'s':'http://www.w3.org/2000/svg'};E.register_namespace('',NS['s'])
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def main():
    for r in read(H/'source_data/SOURCE_PROVENANCE.tsv'):assert sha(Path(r['path']))==r['sha256'],r['path']
    src=H/'source_data/AP_PRIMARY_SUMMARY.tsv';assert src.read_bytes()==(R/'audit/fig3c_independent_publication_audit_20261110/results/AP_SUMMARY.tsv').read_bytes()
    ap=read(src);base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    objects=[E.tostring(x) for x in base if x.get('id')!='revised_panel_c'];ref=np.asarray(Image.open(H/'source_data/BASE_ASSEMBLY.png').convert('RGBA'))
    h,w=ref.shape[:2];x=(np.arange(w)+.5)/(450/72);y=(np.arange(h)+.5)/(450/72);outside=(x[None,:]<354)|(y[:,None]<140)
    results=[]
    for layout in ['A','B']:
        p=E.parse(H/f'figures/Fig3c_{layout}.svg').getroot();full=E.parse(H/f'figures/Fig3_{layout}.svg').getroot()
        assert full.get('viewBox')==base.get('viewBox')=='0 0 510.24 470.55';assert p.get('viewBox')=='0 0 156.24 330.55'
        assert [E.tostring(z) for z in full if z.get('id')!='revised_panel_c']==objects
        assert full.find('s:g[@id="revised_panel_c"]',NS).get('transform')=='translate(354 140)'
        c=p.find('.//s:text[@id="panel_c"]',NS);assert (float(c.get('x'))+354,float(c.get('y'))+140)==(355.97,148.58)
        texts=[''.join(z.itertext()).strip() for z in p.findall('.//s:text',NS)]
        assert texts.count('H3K4me3')==texts.count('H3K27me3')==1
        assert texts.count('Marked')==texts.count('Unmarked')==2
        assert texts.count('Measured')==texts.count('Random AP')==texts.count('Average precision')==1
        forbidden=['Peak cores','Genes','Observed','mean score','Predicted','false positive','enrichment','Correlation','Top-5','Gene-associated ranking']
        assert not any(z in ' '.join(texts) for z in forbidden)
        assert not p.findall('.//s:rect[@data-role="minimal_gene_exon"]',NS)
        assert not p.findall('.//s:rect[@data-role="illustrative_experimental_core"]',NS)
        assert not p.findall('.//s:image',NS) and not p.findall('.//s:marker',NS)
        checked=0;metadata=json.loads((H/f'source_data/ILLUSTRATIVE_GEOMETRY_{layout}.json').read_text())
        for i,m in enumerate(['H3K4me3','H3K27me3']):
            x0,x1=(44+i*61,89+i*61) if layout=='A' else (53,140)
            for k in ['model_mean','position_mean','position_max','prevalence']:
                v=float(next(r['mean'] for r in ap if r['mark']==m and r['scoring']==k))
                if k=='prevalence':g=p.find(f'.//s:line[@id="{m}_AP_reference"]',NS);xx=float(g.get('x1'));label=p.find(f'.//s:text[@id="{m}_AP_reference_label"]',NS);assert g.get('stroke-dasharray')
                else:
                    g=p.find(f'.//s:circle[@id="{m}_{k}_dot"]',NS);xx=float(g.get('cx'));label=p.find(f'.//s:text[@id="{m}_{k}_value"]',NS)
                    assert g.get('fill')==({'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}[m] if k=='model_mean' else '#858585')
                assert abs(xx-(x0+(x1-x0)*v))<1e-10;assert label.text==f'{v:.4f}';checked+=1
            meta=metadata[i];assert meta['mark']==m and meta['fictional_coordinates'] and meta['illustrative']
            assert meta['peak_core_row_drawn'] is False
            assert [e['observed_label'] for e in meta['examples']]==[1,0]
            assert meta['examples'][1]['fictional_region_mean_for_drawing_check']>meta['examples'][0]['fictional_region_mean_for_drawing_check']
            for ex in meta['examples']:
                lo,hi=ex['region_bp'];gs,ge=ex['gene_bp']
                assert [lo,hi]==([ex['TSS_bp']-2000,ex['TSS_bp']+2000] if i==0 else [gs,ge])
                overlap=sum(max(0,min(hi,b)-max(lo,a)) for a,b in meta['independent_peak_cores_bp'])
                assert overlap==ex['core_overlap_toy_bp'] and int(overlap>=128)==ex['observed_label']
            for role in ['prediction','experimental']:
                path=p.find(f'.//s:path[@data-role="illustrative_{role}"][@data-mark="{m}"]',NS)
                assert path.get('clip-path')==f'url(#{m}_regions_clip)'
                if role=='experimental':assert path.get('fill')=='#F28E1C'
            assert len(p.findall(f'.//s:line[@data-role="gene_span"][@data-mark="{m}"]',NS))==2
        b=json.loads((H/f'verification/TEXT_BOUNDS_{layout}.json').read_text());collisions=[]
        for z in b:assert z['size_pt']>=5 and z['left']>=0 and z['right']<=156.24 and z['top']>=0 and z['bottom']<=330.55,z
        for a,z in itertools.combinations(b,2):
            dx=min(a['right'],z['right'])-max(a['left'],z['left']);dy=min(a['bottom'],z['bottom'])-max(a['top'],z['top'])
            if dx>.25 and dy>.25:collisions.append([a['text'],z['text'],dx,dy])
        assert not collisions,collisions
        arr=np.asarray(Image.open(H/f'figures/Fig3_{layout}.png').convert('RGBA'));assert arr.shape==ref.shape
        changed=int(np.any(arr!=ref,axis=2)[outside].sum());assert changed==0,changed
        results.append(dict(layout=layout,AP_values_verified=checked,root_objects_outside_c_identical=True,changed_pixels_outside_c=changed,
            core_row_exon_cartoons_extra_labels_absent=True,fictional_negative_ranked_above_positive=True,
            real_scientific_metrics_recomputed=False,text_objects=len(texts),text_characters=sum(map(len,texts)),text_collisions=collisions,
            font_sizes=sorted({z['size_pt'] for z in b})))
    (H/'verification/VALIDATION.json').write_text(json.dumps(dict(status='PASS',layouts=results),indent=2)+'\n');print(json.dumps(results,indent=2))
if __name__=='__main__':main()
