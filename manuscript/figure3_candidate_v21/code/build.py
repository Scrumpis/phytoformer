"""Darken the Leaf tissue annotation color only from the v20 candidate."""
from pathlib import Path
import csv,hashlib,json,re,shutil,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parents[1]
PARENT=REPO/'manuscript/figure3_candidate_v20'; OLD='#B55F6C'; NEW='#873F50'
sys.dont_write_bytecode=True
sys.path.insert(0,str(REPO/'manuscript/figure3_candidate_v17/code'))
from render import export

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def recolor(svg,leaf_tracks):
 edits=[]; cell_count=legend_count=0
 def sub(m):
  nonlocal cell_count,legend_count
  orig=m.group(); e=ET.fromstring(orig)
  if e.get('class')=='tissue-cell' and int(e.get('data-track-index')) in leaf_tracks:
   assert e.get('fill','').lower()==OLD.lower(); cell_count+=1
  elif e.get('y')=='13.5' and e.get('height')=='3.5' and e.get('width')=='3.5' and e.get('fill','').lower()==OLD.lower():
   legend_count+=1
  else:return orig
  changed=re.sub(r'fill="#[0-9a-fA-F]{6}"',f'fill="{NEW}"',orig)
  assert changed!=orig; edits.append((orig,changed));return changed
 out=re.sub(r'<rect\b[^>]+/>',sub,svg)
 assert cell_count==37,(cell_count,leaf_tracks);assert legend_count==1,legend_count
 restore=out
 for before,after in reversed(edits):restore=restore.replace(after,before,1)
 assert restore==svg
 return out,edits

def main():
 assert not (ROOT/'Fig3_v21.svg').exists()
 src= PARENT/'source_data/heatmap_rows.tsv'
 rows=list(csv.DictReader(src.open(),delimiter='\t'))
 leaf={int(r['track_index']) for r in rows if r['tissue_context']=='leaf'}
 assert len(leaf)==37
 hashes={str(p):sha(p) for p in PARENT.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
 outputs=[]
 for name,w,h in [('Fig3_v21',510.24,470.55),('Fig3a_v21',510.24,140)]:
  old=(PARENT/f'{name.replace("v21","v20")}.svg').read_text()
  new,edits=recolor(old,leaf)
  p=ROOT/f'{name}.svg';p.write_text(new);export(p,w,h);outputs.append((old,new,edits))
 for panel in ('b','c'):
  for ext in ('svg','pdf','png'):shutil.copyfile(PARENT/f'Fig3{panel}_v20.{ext}',ROOT/f'Fig3{panel}_v21.{ext}')
 (ROOT/'source_data').mkdir(exist_ok=True)
 for f in ('heatmap_rows.tsv','enrichment_all_thresholds.tsv'):shutil.copyfile(PARENT/'source_data'/f,ROOT/'source_data'/f)
 p=json.loads((PARENT/'provenance.json').read_text())
 colors=dict(p['tissue_palette']);assert colors['leaf']==OLD;colors['leaf']=NEW
 (ROOT/'provenance.json').write_text(json.dumps(dict(parent=str(PARENT),protected_sha256=hashes,
   leaf_color_before=OLD,leaf_color_after=NEW,heatmap_negative_correlation_color='#D98C86',
   changed_leaf_tissue_cells=37,changed_leaf_legend_swatch=1,all_other_colors_and_data_unchanged=True,
   panel_b_c_byte_identical=True,final_tissue_palette=colors,
   export='existing librsvg/Cairo renderer; repository Arial font; PDF/SVG and 450dpi PNG'),indent=2)+'\n')
 print('PASS: changed 37 Leaf cells and one matching legend swatch only.')
if __name__=='__main__':main()
