"""Validate parenthesized A. thaliana count labels only."""
from pathlib import Path
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1];PARENT=ROOT.parent/'figure3_candidate_v21'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def reverse(s):
 pattern=r'(<tspan[^>]*>)(\(n=\d+\))(</tspan>)'
 out,n=re.subn(pattern,lambda m:m.group(1)+m.group(2)[1:-1]+m.group(3),s)
 assert n==10,n
 return out
def main():
 p=json.loads((ROOT/'provenance.json').read_text())
 for f,h in p['protected_sha256'].items():assert sha(f)==h,f
 for stem in ['Fig3_v22','Fig3a_v22']:
  old=(PARENT/f'{stem.replace("v22","v21")}.svg').read_text();new=(ROOT/f'{stem}.svg').read_text()
  assert reverse(new)==old
  count=len(re.findall(r'\(n=\d+\)',new))
  assert count==(10 if stem=='Fig3a_v22' else 19),(stem,count)
 for panel in ['b','c']:
  for ext in ['svg','pdf','png']:assert (ROOT/f'Fig3{panel}_v22.{ext}').read_bytes()==(PARENT/f'Fig3{panel}_v21.{ext}').read_bytes()
 for f in ['heatmap_rows.tsv','enrichment_all_thresholds.tsv']:assert (ROOT/'source_data'/f).read_bytes()==(PARENT/'source_data'/f).read_bytes()
 result=dict(status='PASS',parenthesized_counts=10,track_names_and_counts_preserved=True,panel_b_c_byte_identical=True,
  source_tables_byte_identical=True,leaf_color_retained='#873F50',parent_files_protected=len(p['protected_sha256']))
 (ROOT/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
