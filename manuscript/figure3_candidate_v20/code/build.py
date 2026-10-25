"""Add requested active/repressive qualifiers to v19 Figure 3a labels only."""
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
PARENT=REPO/'manuscript/figure3_candidate_v19'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PARENT.parent/'figure3_candidate_v17/code'))
from render import export

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def add_qualifiers(svg):
    edits=[]
    for name,qualifier,y in [('H3K4me3','(active)',42.5),('H3K27me3','(repressive)',68.5)]:
        candidates=list(re.finditer(r'<text\b([^>]*)>'+name+r'</text>',svg))
        matches=[]
        for candidate in candidates:
            test=ET.fromstring(candidate.group())
            if test.get('x')=='53.97' and test.get('y') in ('44.5','70.5'):matches.append(candidate)
        assert len(matches)==1,(name,len(matches))
        match=matches[0];attrs=match.group(1)
        node=ET.fromstring('<text'+attrs+'>'+name+'</text>')
        assert node.get('x')=='53.97' and float(node.get('y')) in (44.5,70.5)
        x=node.get('x');node.attrib.pop('y')
        replacement=ET.tostring(node,encoding='unicode')
        replacement=replacement.replace(f'>{name}</text>',f'><tspan x="{x}" y="{y}">{name}</tspan><tspan x="{x}" y="{y+6}">{qualifier}</tspan></text>')
        edits.append((match.group(),replacement))
    changed=svg
    for before,after in edits:
        assert changed.count(before)==1
        changed=changed.replace(before,after)
    restored=changed
    for before,after in reversed(edits):restored=restored.replace(after,before)
    assert restored==svg
    return changed,edits

def main():
    assert not (ROOT/'Fig3_v20.svg').exists()
    protected=[p for p in PARENT.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    hashes={str(p):sha(p) for p in protected}
    full=(PARENT/'Fig3_v19.svg').read_text()
    panel_a=(PARENT/'Fig3a_v19.svg').read_text()
    full_new,edits=add_qualifiers(full)
    a_new,a_edits=add_qualifiers(panel_a)
    assert len(edits)==len(a_edits)==2
    for stem,svg,w,h in [('Fig3_v20',full_new,510.24,470.55),('Fig3a_v20',a_new,510.24,140)]:
        path=ROOT/(stem+'.svg');assert not path.exists();path.write_text(svg);export(path,w,h)
    for panel in ['b','c']:
        for ext in ['svg','pdf','png']:
            shutil.copyfile(PARENT/f'Fig3{panel}_v19.{ext}',ROOT/f'Fig3{panel}_v20.{ext}')
    for name in ['heatmap_rows.tsv','enrichment_all_thresholds.tsv']:
        src=PARENT/'source_data'/name
        if not src.exists():src=PARENT/'results'/name
        shutil.copyfile(src,ROOT/'source_data'/name)
    for path,digest in hashes.items():assert sha(path)==digest,path
    prov=json.loads((PARENT/'provenance.json').read_text())
    (ROOT/'provenance.json').write_text(json.dumps(dict(parent=str(PARENT),protected_sha256=hashes,
       tissue_palette=prov['final_tissue_colors'],seed_pollen_original=prov['captured_seed_pollen_before_swap'],
       panel_a_qualifiers={'H3K4me3':'(active)','H3K27me3':'(repressive)'},
       changed_text_elements=2,labels_stacked_within_existing_rows=True,
       correlation_values_and_all_tissue_colors_unchanged=True,panel_b_c_files_byte_identical=True,
       export='existing librsvg/Cairo renderer; repository Arial font; PDF/SVG and450dpi PNG'),indent=2)+'\n')
    print('PASS: only two H3K labels gained active/repressive qualifiers.')

if __name__=='__main__':main()
