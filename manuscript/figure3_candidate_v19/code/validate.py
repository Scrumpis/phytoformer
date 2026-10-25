"""Check that only the requested tissue strips and legend swatches changed."""
from pathlib import Path
import csv
import json
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from build import ROOT,PARENT,FINAL,ORIGINAL,CAPTURED_SWAP,sha

def main():
    prov=json.loads((ROOT/'provenance.json').read_text())
    for path,digest in prov['protected_sha256'].items():assert sha(path)==digest,path
    assert prov['captured_seed_pollen_before_swap']=={'seed':'#E6D999','pollen':'#A9A96F'}
    assert prov['final_tissue_colors']==FINAL
    assert ORIGINAL['seed']=='#E6D999' and ORIGINAL['pollen']=='#A9A96F'
    rows=list(csv.DictReader((ROOT/'source_data/heatmap_rows.tsv').open(),delimiter='\t'))
    oldrows=list(csv.DictReader((PARENT/'source_data/heatmap_rows.tsv').open(),delimiter='\t'))
    assert (ROOT/'source_data/heatmap_rows.tsv').read_bytes()==(PARENT/'source_data/heatmap_rows.tsv').read_bytes()
    assert (ROOT/'source_data/enrichment_all_thresholds.tsv').read_bytes()==(PARENT/'source_data/enrichment_all_thresholds.tsv').read_bytes()
    assert len(rows)==len(oldrows)==176
    before=list(ET.parse(PARENT/'Fig3_v18.svg').getroot().iter())
    after=list(ET.parse(ROOT/'Fig3_v19.svg').getroot().iter())
    assert len(before)==len(after)
    track_context={int(r['track_index']):r['tissue_context'] for r in rows}
    changed_cells=set(); changed_legend=0
    for x,y in zip(before,after):
        assert x.tag==y.tag and x.text==y.text and x.tail==y.tail
        a,b=x.attrib.copy(),y.attrib.copy()
        if a==b:continue
        assert x.tag.endswith('}rect') and {k:v for k,v in a.items() if k!='fill'}=={k:v for k,v in b.items() if k!='fill'}
        label=None
        if a.get('class')=='tissue-cell':
            label=track_context[int(a['data-track-index'])]
            changed_cells.add(int(a['data-track-index']))
        else:
            assert a.get('y')=='13.5' and a.get('width')=='3.5' and a.get('height')=='3.5'
            label=next(t for t,c in ORIGINAL.items() if c.lower()==a['fill'].lower())
            changed_legend+=1
        assert b['fill']==FINAL[label],(label,a,b)
    expected={int(r['track_index']) for r in rows if FINAL[r['tissue_context']]!=ORIGINAL[r['tissue_context']]}
    assert changed_cells==expected and len(changed_cells)==65 and changed_legend==5
    for r,o in zip(rows,oldrows):
        assert r['track_index']==o['track_index'] and r['tissue_context']==o['tissue_context']
        for key in ['H3K4me3_correlation','H3K27me3_correlation']:
            assert r[key]==o[key]
    for panel in ['b','c']:
        for ext in ['svg','pdf','png']:
            assert (ROOT/f'Fig3{panel}_v19.{ext}').read_bytes()==(PARENT/f'Fig3{panel}_v18.{ext}').read_bytes()
    a=np.asarray(Image.open(PARENT/'Fig3_v18.png').convert('RGBA'))
    b=np.asarray(Image.open(ROOT/'Fig3_v19.png').convert('RGBA'))
    assert a.shape==b.shape
    changed=np.any(a!=b,axis=2)
    allowed=np.zeros(changed.shape,dtype=bool)
    ratio=450/72
    for x0,y0,x1,y1 in prov['changed_regions_pt']:
        allowed[int(y0*ratio)-2:int(y1*ratio)+3,int(x0*ratio)-2:int(x1*ratio)+3]=True
    assert not (changed & ~allowed).any()
    assert not changed[875:,:].any()
    result=dict(status='PASS',changed_tissue_cells=65,changed_legend_swatch_fills=5,
        captured_original_seed_color=CAPTURED_SWAP['seed'],captured_original_pollen_color=CAPTURED_SWAP['pollen'],
        final_colors=FINAL,correlation_values_unchanged=352,source_tables_byte_identical=True,
        panel_b_c_files_byte_identical=True,changed_pixels_confined_to_tissue_annotations=True,
        parent_artifacts_unchanged=len(prov['protected_sha256']),changed_pixels=int(changed.sum()))
    (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
