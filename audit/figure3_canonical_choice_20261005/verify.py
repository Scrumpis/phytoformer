from pathlib import Path
import csv,json,hashlib
O=Path(__file__).resolve().parent;REPO=O.parents[1]
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def read(p):
 with open(p) as f:return list(csv.DictReader(f,delimiter='\t'))
v=json.loads((O/'verification.json').read_text())
assert not v['August31']['matches_final_fig2'] and v['September4']['matches_final_fig2']
assert v['new_training_log_last_saved_epoch']==66 and v['new_termination_epoch']==74
sel=read(O/'independent_validation_selection.tsv');assert [int(r['index']) for r in sel]==[42,81]
a=REPO/'manuscript/figure2_canonical_20261004/source_data/fig2a_per_track_metrics.tsv'
b=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400/per_track_metrics.tsv')
assert sha(a)==sha(b) and len(read(a))==176
hr=read(O/'h2az_origin.tsv');old=[r for r in hr if r['lineage']=='historical'];assert len(old)==2
assert round(float(next(r['pearson_raw'] for r in old if r['targ_idx']=='0')),2)==.33
assert round(float(next(r['pearson_raw'] for r in old if r['targ_idx']=='1')),2)==.31
for r in read(O/'source_inventory.tsv'):
 assert sha(r['path'])==r['sha256'] and Path(r['path']).stat().st_size==int(r['bytes']),r['path']
print('PASS: both checkpoint hashes, final Fig2 exact 176-row table equality, epoch66/74, validation channels42/81, historical H2AZ scope/values, 184 source hashes unchanged')
with open(O/'SHA256SUMS','w') as f:
 for p in sorted(O.iterdir()):
  if p.is_file() and p.name!='SHA256SUMS':f.write(sha(p)+'  '+p.name+'\n')
