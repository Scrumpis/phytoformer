from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
repo=p.parent.parent
f=json.loads((p/'FREEZE.json').read_text())
assert f['status']=='FROZEN_USER_APPROVED'
for line in (p/'SHA256SUMS').read_text().splitlines():
 h,rel=line.split('  ',1);assert hashlib.sha256((p/rel).read_bytes()).hexdigest()==h,rel
for row in f['figure_artifacts']+f['numerical_source_tables']:
 q=repo/row['path']
 assert q.stat().st_size==row['bytes'] and hashlib.sha256(q.read_bytes()).hexdigest()==row['sha256'],str(q)
m=json.loads((repo/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
d=m['figure3_artwork_decision'];assert d['status']=='FROZEN_USER_APPROVED' and d['candidate_root']=='manuscript/figure3_candidate_v22'
record={x['path']:(x['sha256'],x['bytes']) for x in d['artifacts']}
for row in f['figure_artifacts']:assert record[row['path']]==(row['sha256'],row['bytes'])
print('PASS: frozen artwork, source, package, and canonical-manifest hashes')
