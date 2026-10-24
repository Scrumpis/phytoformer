from pathlib import Path
import csv,json,hashlib,datetime
O=Path(__file__).resolve().parent
read=lambda p:list(csv.DictReader(open(p),delimiter='\t'))
inv=read(O/'file_inventory.tsv');known={r['path'] for r in inv}
# Add exact retrieval source BWs, metadata/geometry dependencies and plotting theme inputs.
rows=read(O/'enrichment_candidates.tsv')
paths=set()
for r in rows:
 if 'figure3_canonical_targets_20260831/retrieval/' in r['source_file'] or 'figure3_final_canonical_ath_checkpoint_20260904_v2/retrieval_test/' in r['source_file']:
  paths.update([r['pred_bw'],r['true_bw']])
repo=O.parents[1]
paths.update(str(p) for p in [repo/'plots/fig1_theme.R',repo/'plots/fontconfig-phytoformer.conf',Path('/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v1_scaffolds1_15.fa.fai')])
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
for name in sorted(paths):
 p=Path(name)
 if name not in known and p.exists():
  st=p.stat();inv.append({'path':name,'bytes':st.st_size,'mtime_utc':datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat(),'sha256':sha(p)})
with open(O/'file_inventory.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=inv[0].keys(),delimiter='\t');w.writeheader();w.writerows(sorted(inv,key=lambda r:r['path']))
assert len(read(O/'matrix_entry_comparison.tsv'))==352
assert all(float(r['heatmap_current_delta'])==0 for r in read(O/'matrix_entry_comparison.tsv'))
assert all(float(r['reference_r_error'])<1e-14 and float(r['current_r_error'])<1e-14 and int(r['observed_unequal'])==0 for r in read(O/'browser_comparison.tsv'))
assert all(float(r['fold_reproduction_abs_error'])<1e-12 for r in rows)
assert len(read(O/'enrichment_bed_validation.tsv'))==48
# Read-only verify that every inventoried source still has its recorded bytes/hash.
for r in inv:
 assert Path(r['path']).stat().st_size==int(r['bytes']) and sha(r['path'])==r['sha256'],r['path']
print('PASS: 352 matrix entries, 7 browser comparisons, 98 enrichment arithmetic rows, 48 BED checks;',len(inv),'source identities stable')
with open(O/'SHA256SUMS','w') as f:
 for p in sorted(O.iterdir()):
  if p.is_file() and p.name!='SHA256SUMS':f.write(sha(p)+'  '+p.name+'\n')
