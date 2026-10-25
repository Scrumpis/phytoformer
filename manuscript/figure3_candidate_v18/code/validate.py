"""Bounded artifact checks for the two style-only edits."""
from pathlib import Path
import csv
import json
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from build import ROOT, REPO, PARENT, HEATMAP, color, sha

def main():
    provenance = json.loads((ROOT/'provenance.json').read_text())
    for path, digest in provenance['sources_sha256'].items():
        assert sha(path) == digest, path
    assert (ROOT/'source_data/heatmap_rows.tsv').read_bytes() == (HEATMAP/'rows.tsv').read_bytes()
    assert (ROOT/'source_data/enrichment_all_thresholds.tsv').read_bytes() == (PARENT/'results/enrichment_all_thresholds.tsv').read_bytes()
    rows = list(csv.DictReader((ROOT/'source_data/heatmap_rows.tsv').open(), delimiter='\t'))
    values = {(int(r['track_index']), mark): float(r[mark+'_correlation']) for r in rows for mark in ['H3K4me3','H3K27me3']}
    limit = max(abs(v) for v in values.values())
    old, new = (list(ET.parse(path).getroot().iter()) for path in [PARENT/'Fig3_v17.svg', ROOT/'Fig3_v18.svg'])
    assert len(old) == len(new)
    fills, labels, cells = 0, 0, set()
    for before, after in zip(old, new):
        assert before.tag == after.tag
        a, b = before.attrib.copy(), after.attrib.copy()
        if a != b:
            if before.tag.endswith('}rect'):
                assert {k:v for k,v in a.items() if k!='fill'} == {k:v for k,v in b.items() if k!='fill'}
                if a.get('class') == 'correlation-cell':
                    key = (int(a['data-track-index']), a['data-target'])
                    assert b['fill'] == color(values[key],limit)
                    cells.add(key)
                else:
                    assert a['y']=='12' and a['height']=='4' and a['width']=='0.465'
                fills += 1
            else:
                assert before.tag.endswith('}text') and before.text=='Observed' and after.text=='Measured'
                assert {k:v for k,v in a.items() if k not in ['textLength','lengthAdjust']} == b
                labels += 1
        assert before.text == after.text or (before.text=='Observed' and after.text=='Measured')
        assert before.tail == after.tail
    assert len(cells)==352 and fills==552 and labels==2
    for ext in ['svg','pdf','png']:
        assert (ROOT/f'Fig3c_v18.{ext}').read_bytes() == (PARENT/f'Fig3c_v17.{ext}').read_bytes()
    # PDF-compatible rendering must change no pixels outside the color fields and words.
    a = np.asarray(Image.open(PARENT/'Fig3_v17.png').convert('RGBA'))
    b = np.asarray(Image.open(ROOT/'Fig3_v18.png').convert('RGBA'))
    assert a.shape == b.shape
    changed = np.any(a != b,axis=2)
    allowed = np.zeros(changed.shape,dtype=bool)
    rectangles = [(58.97,30,504.26,81), (385.88,12,476.90,16),
                  (28,309,60,318), (28,430,60,440)]
    ratio=450/72
    for x0,y0,x1,y1 in rectangles:
        allowed[int(y0*ratio)-2:int(y1*ratio)+3,int(x0*ratio)-2:int(x1*ratio)+3]=True
    assert not (changed & ~allowed).any()
    assert not changed[875:,int(354*ratio):].any()
    assert changed[875:,:int(354*ratio)].sum()>0
    result=dict(status='PASS',correlation_values_unchanged=352,changed_fills=552,changed_labels=2,
                all_other_svg_attributes_and_text_identical=True,
                data_tables_byte_identical=True,protected_source_files_unchanged=len(provenance['sources_sha256']),
                integrated_panel_c_pixels_identical=True,standalone_panel_c_files_byte_identical=True,
                pixel_changes_confined_to_heatmap_colorbar_and_two_words=True,
                changed_pixels=int(changed.sum()),limits=[-limit,limit],palette=provenance['palette'])
    (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
