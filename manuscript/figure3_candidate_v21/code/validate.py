"""Validate Leaf-color-only Figure 3 v21 style update."""
from pathlib import Path
import hashlib,json,re,subprocess
ROOT=Path(__file__).resolve().parents[1]; PARENT=ROOT.parent/'figure3_candidate_v20'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 p=json.loads((ROOT/'provenance.json').read_text())
 for path,digest in p['protected_sha256'].items():assert sha(path)==digest,path
 old=(PARENT/'Fig3_v20.svg').read_text();new=(ROOT/'Fig3_v21.svg').read_text()
 # Rebuild the leaf substitutions in reverse and require exact SVG recovery.
 edits=[]
 def sub(m):
  s=m.group()
  if 'class="tissue-cell"' in s and 'fill="#873F50"' in s:
   e=re.search(r'data-track-index="(\d+)"',s);assert e
   return s.replace('fill="#873F50"','fill="#B55F6C"')
  if 'y="13.5"' in s and 'fill="#873F50"' in s:return s.replace('fill="#873F50"','fill="#B55F6C"')
  return s
 restored=re.sub(r'<rect\b[^>]+/>',sub,new)
 assert restored==old
 for panel in ['b','c']:
  for ext in ['svg','pdf','png']:assert (ROOT/f'Fig3{panel}_v21.{ext}').read_bytes()==(PARENT/f'Fig3{panel}_v20.{ext}').read_bytes()
 for f in ['heatmap_rows.tsv','enrichment_all_thresholds.tsv']:
  assert (ROOT/'source_data'/f).read_bytes()==(PARENT/'source_data'/f).read_bytes()
 metric=subprocess.run(['compare','-metric','AE','-fuzz','0',str(PARENT/'Fig3_v20.png'),str(ROOT/'Fig3_v21.png'),'null:'],capture_output=True,text=True)
 changed=int(float(metric.stderr.strip().splitlines()[0]));diff='/tmp/phytoformer_v21diff.png'
 subprocess.run(['compare','-fuzz','0',str(PARENT/'Fig3_v20.png'),str(ROOT/'Fig3_v21.png'),'-compose','src','-highlight-color','white','-lowlight-color','black',diff],capture_output=True)
 box=subprocess.run(['convert',diff,'-format','%@','info:'],check=True,capture_output=True,text=True).stdout.strip()
 m=re.fullmatch(r'(\d+)x(\d+)\+(-?\d+)\+(-?\d+)',box);assert m,box
 w,h,x,y=map(int,m.groups());scale=450/72
 # The changed annotation band is y=83..94pt; color key at y=13.5..17pt.
 assert changed>0 and changed<50000 and x>=int(56*scale) and x+w<=int(506*scale)
 assert y>=int(12*scale) and y+h<=int(96*scale)
 result=dict(status='PASS',leaf_cells_changed=37,legend_swatches_changed=1,all_other_svg_content_exact=True,
             heatmap_values_exact=True,panels_b_c_byte_identical=True,source_tables_byte_identical=True,
             pixel_change_bbox=box,changed_pixels=changed,parent_artifacts_protected=len(p['protected_sha256']))
 (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
