from pathlib import Path
import hashlib,json,csv,statistics,math
root=Path(__file__).resolve().parents[1]
repo=root.parents[1]
a=json.loads((repo/'CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json').read_text())
assert repo/a['root']==root
for line in (root/'SHA256SUMS').read_text().splitlines():
 digest,name=line.split('  ',1)
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
for name,digest in a['figure_files'].items():
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
rows=list(csv.DictReader((root/a['source_table']).open(),delimiter='\t'))
assert len(rows)==176 and len({r['index'] for r in rows})==176
for r in rows:
 assert math.isclose(float(r['delta_r']),float(r['finetuned_pearson'])-float(r['scratch_pearson']),abs_tol=1e-14)
assert sum(float(r['delta_r'])>0 for r in rows)==176
assert math.isclose(statistics.mean(float(r['delta_r']) for r in rows),a['mean_delta'],abs_tol=1e-14)
s=(root/'Extended_Data_scratch_vs_fine_tuning.svg').read_text()
assert "x1='290.15'" not in s
assert "points='284.48,208.60 479.13,208.60 '" in s
assert '>CAGE-seq</text>' in s and '>CAGE</text>' not in s
assert s.count('Pearson’s ')==3 and 'mean Δr = 0.115' in s
candidate=repo/a['approved_candidate']
if candidate.exists():
 for name in a['figure_files']: assert (root/name).read_bytes()==(candidate/name).read_bytes()
print('PASS: package hashes, canonical authority, approved artwork equality when available, 176 paired rows, unchanged mean and requested axes/labels')
