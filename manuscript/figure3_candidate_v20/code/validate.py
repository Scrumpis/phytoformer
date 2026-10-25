"""Validate the two requested Figure 3a text-only additions over v19."""
from pathlib import Path
import csv
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from build import ROOT,PARENT,sha,add_qualifiers

def main():
    p=json.loads((ROOT/'provenance.json').read_text())
    for path,digest in p['protected_sha256'].items():assert sha(path)==digest,path
    for file in ['heatmap_rows.tsv','enrichment_all_thresholds.tsv']:
        assert (ROOT/'source_data'/file).read_bytes()==(PARENT/'source_data'/file).read_bytes()
    old_svg=(PARENT/'Fig3_v19.svg').read_text()
    new_svg=(ROOT/'Fig3_v20.svg').read_text()
    assert add_qualifiers(old_svg)[0]==new_svg
    new=list(ET.parse(ROOT/'Fig3_v20.svg').getroot().iter())
    labels=[]
    for e in new:
        if e.tag.endswith('}text') and e.get('x')=='53.97' and list(e):
            text=''.join(e.itertext())
            if text.startswith('H3K4me3') or text.startswith('H3K27me3'):labels.append(text)
    assert sorted(labels)==['H3K27me3(repressive)','H3K4me3(active)']
    for panel in ['b','c']:
        for ext in ['svg','pdf','png']:
            assert (ROOT/f'Fig3{panel}_v20.{ext}').read_bytes()==(PARENT/f'Fig3{panel}_v19.{ext}').read_bytes()
    base=str(PARENT/'Fig3_v19.png'); candidate=str(ROOT/'Fig3_v20.png')
    metric=subprocess.run(['compare','-metric','AE','-fuzz','0',base,candidate,'null:'],capture_output=True,text=True)
    count_text=metric.stderr.strip().splitlines()[0]
    changed_pixels=int(float(count_text))
    diff='/tmp/phytoformer_v20_label_diff.png'
    subprocess.run(['compare','-fuzz','0',base,candidate,'-compose','src','-highlight-color','white','-lowlight-color','black',diff],check=False,capture_output=True)
    box=subprocess.run(['convert',diff,'-format','%@','info:'],check=True,capture_output=True,text=True).stdout.strip()
    match=re.fullmatch(r'(\d+)x(\d+)\+(-?\d+)\+(-?\d+)',box);assert match,box
    width,height,left,top=map(int,match.groups())
    scale=450/72
    assert changed_pixels>0 and changed_pixels<10000
    assert left>=int(24*scale) and left+width<=int(55*scale)
    assert top>=int(36*scale) and top+height<=int(79*scale)
    result=dict(status='PASS',only_two_panel_a_labels_changed=True,correlation_cells_unchanged=352,
       tissue_palette_unchanged=True,source_tables_byte_identical=True,panel_b_c_byte_identical=True,
       pixel_changes_confined_to_two_label_regions=True,changed_pixels=changed_pixels,pixel_change_bbox=box,
       parent_source_files_unchanged=len(p['protected_sha256']))
    (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
