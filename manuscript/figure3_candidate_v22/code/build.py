"""Parenthesize A. thaliana track-count annotations from v21."""
from pathlib import Path
import hashlib,json,re,shutil,sys
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parents[1]; PARENT=REPO/'manuscript/figure3_candidate_v21'
sys.dont_write_bytecode=True;sys.path.insert(0,str(REPO/'manuscript/figure3_candidate_v17/code'))
from render import export

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def change(svg):
 edits=[]
 def sub(m):
  before=m.group(0); n=re.search(r'>(n=\d+)</tspan>',before);assert n
  after=before.replace('>'+n.group(1)+'</tspan>','>('+n.group(1)+')</tspan>')
  assert after!=before;edits.append((before,after));return after
 out=re.sub(r'<text\b[^>]*>.*?</text>',lambda m:sub(m) if re.search(r'<tspan[^>]*>n=\d+</tspan>',m.group()) else m.group(),svg,flags=re.S)
 assert len(edits)==10,len(edits)
 restored=out
 for before,after in reversed(edits):assert restored.count(after)==1;restored=restored.replace(after,before,1)
 assert restored==svg
 return out,edits
def main():
 assert not (ROOT/'Fig3_v22.svg').exists()
 protected={str(p):sha(p) for p in PARENT.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
 for stem,w,h in [('Fig3_v22',510.24,470.55),('Fig3a_v22',510.24,140)]:
  out,edits=change((PARENT/f'{stem.replace("v22","v21")}.svg').read_text());path=ROOT/(stem+'.svg');path.write_text(out);export(path,w,h)
 for panel in ['b','c']:
  for ext in ['svg','pdf','png']:shutil.copyfile(PARENT/f'Fig3{panel}_v21.{ext}',ROOT/f'Fig3{panel}_v22.{ext}')
 (ROOT/'source_data').mkdir(exist_ok=True)
 for f in ['heatmap_rows.tsv','enrichment_all_thresholds.tsv']:shutil.copyfile(PARENT/'source_data'/f,ROOT/'source_data'/f)
 (ROOT/'provenance.json').write_text(json.dumps(dict(parent=str(PARENT),protected_sha256=protected,
  changed_count_annotations=10,format='n=x to (n=x)',track_names_and_counts_unchanged=True,
  v21_leaf_color_retained='#873F50',all_other_content_unchanged=True,panel_b_c_byte_identical=True,
  export='existing librsvg/Cairo renderer; repository Arial font; PDF/SVG and 450dpi PNG'),indent=2)+'\n')
 print('PASS: parenthesized 10 A. thaliana count annotations only.')
if __name__=='__main__':main()
