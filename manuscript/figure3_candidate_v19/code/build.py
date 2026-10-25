"""Update only tissue annotation and legend fills from the latest Figure 3 candidate."""
from pathlib import Path
import csv
import hashlib
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT.parents[1]
PARENT=REPO/'manuscript/figure3_candidate_v18'
COLOR_SOURCE=REPO/'manuscript/figure3_candidate_v16/provenance.json'
ORIGINAL=json.loads(COLOR_SOURCE.read_text())['tissue_colors']
# Capture the original values before applying the reciprocal seed/pollen swap.
CAPTURED_SWAP={'seed': ORIGINAL['seed'], 'pollen': ORIGINAL['pollen']}
FINAL=dict(ORIGINAL)
FINAL.update({'leaf':'#B55F6C','root':'#9B7A56','guard cell':'#81718F',
              'pollen':CAPTURED_SWAP['seed'],'seed':CAPTURED_SWAP['pollen']})
sys.dont_write_bytecode=True
sys.path.insert(0,str(PARENT.parent/'figure3_candidate_v17/code'))
from render import export

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def recolor(source, tissue_by_track):
    counts={'tissue_cells':0,'legend_keys':0}
    edits=[]
    boxes=[]
    def replace(match):
        original=match.group()
        e=ET.fromstring(original)
        if e.get('class')=='tissue-cell':
            label=tissue_by_track[int(e.get('data-track-index'))]
            counts['tissue_cells']+=1
        elif all(e.get(k)==v for k,v in [('y','13.5'),('height','3.5'),('width','3.5')]):
            # The compact color keys in the tissue legend use the unchanged source swatches.
            label=next((t for t,c in ORIGINAL.items() if c.lower()==e.get('fill','').lower()),None)
            assert label is not None, e.attrib
            counts['legend_keys']+=1
        else:
            return original
        fill=FINAL[label]
        if fill.lower()==e.get('fill','').lower():
            return original
        changed,n=re.subn(r'fill="#[0-9a-fA-F]{6}"',f'fill="{fill}"',original)
        assert n==1
        edits.append((original,changed))
        boxes.append([float(e.get('x')),float(e.get('y')),
                      float(e.get('x'))+float(e.get('width')),
                      float(e.get('y'))+float(e.get('height'))])
        return changed
    result=re.sub(r'<rect\b[^>]+/>',replace,source)
    assert counts=={'tissue_cells':176,'legend_keys':11},counts
    return result,edits,boxes,counts

def main():
    assert not (ROOT/'Fig3_v19.svg').exists(),'Create a fresh candidate instead of overwriting.'
    protected=[p for p in PARENT.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    protected += [COLOR_SOURCE]
    hashes={str(p):sha(p) for p in protected}
    data=list(csv.DictReader((PARENT/'source_data/heatmap_rows.tsv').open(),delimiter='\t'))
    assert len(data)==176
    track_tissue={int(r['track_index']):r['tissue_context'] for r in data}
    assert set(track_tissue.values())==set(ORIGINAL)
    old_full=(PARENT/'Fig3_v18.svg').read_text()
    old_a=(PARENT/'Fig3a_v18.svg').read_text()
    full,edits,boxes,counts=recolor(old_full,track_tissue)
    panel_a,a_edits,a_boxes,a_counts=recolor(old_a,track_tissue)
    assert len(edits)==70 and len(a_edits)==70
    restored=full
    for before,after in reversed(edits):
        assert restored.count(after)==1
        restored=restored.replace(after,before)
    assert restored==old_full
    for stem,svg,w,h in [('Fig3_v19',full,510.24,470.55),('Fig3a_v19',panel_a,510.24,140)]:
        path=ROOT/(stem+'.svg')
        assert not path.exists()
        path.write_text(svg)
        export(path,w,h)
    # Panel b/c are carried forward byte-for-byte, including editable vector originals.
    for panel in ['b','c']:
        for ext in ['svg','pdf','png']:
            shutil.copyfile(PARENT/f'Fig3{panel}_v18.{ext}',ROOT/f'Fig3{panel}_v19.{ext}')
    (ROOT/'source_data').mkdir(exist_ok=False)
    for name in ['heatmap_rows.tsv','enrichment_all_thresholds.tsv']:
        src=PARENT/'source_data'/name
        if not src.exists():src=PARENT/'results'/name
        shutil.copyfile(src,ROOT/'source_data'/name)
    prov=dict(parent=str(PARENT),protected_sha256=hashes,
              original_tissue_colors=ORIGINAL,captured_seed_pollen_before_swap=CAPTURED_SWAP,
              final_tissue_colors=FINAL,total_tissue_cells=176,changed_tissue_cells=65,
              total_legend_keys=11,changed_legend_keys=5,changed_fills=70,changed_regions_pt=boxes,
              tissue_order_and_assignments_unchanged=True,pearson_and_correlation_colors_unchanged=True,
              panel_b_c_files_byte_identical=True,
              export='existing librsvg/Cairo renderer; repository Arial font; PDF/SVG and450dpi PNG')
    (ROOT/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
    print('PASS: updated176 tissue-strip and11 legend-key positions;65+5 fills visibly change.')
    print('Original seed/pollen:',CAPTURED_SWAP)
    print('Final mapping:',FINAL)

if __name__=='__main__':main()
