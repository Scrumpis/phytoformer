"""Independent release checks; no writes to canonical inputs or table values."""
import csv, hashlib, json, math
from pathlib import Path
O=Path(__file__).resolve().parent
F=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
def rows(p,delimiter='\t'):
 with Path(p).open() as f:return list(csv.DictReader(f,delimiter=delimiter))
# Prove sources are unchanged after generation.
sources=json.loads((O/'source_files.json').read_text())
for p,v in sources.items():assert sha(p)==v['sha256'],p
# Independently verify the actual final Figure-3 validation-only channel choice.
selection=rows(F/'channel_selection_validation.tsv')
validation_path=F/'evaluation_validation/pairwise_metrics.csv';v=rows(validation_path,',')
for s in selection:
 candidates=[r for r in v if r['targ_identifier']==s['target_identifier'] and
             r['pred_description'].split(':')[1]==s['mark']]
 assert len(candidates)==int(s['n_candidates'])
 winner=max(candidates,key=lambda r:float(r['pearson']))
 assert winner['pred_identifier']==s['prediction_identifier']
 assert float(winner['pearson'])==float(s['validation_pearson'])
# Compare source files to the final Figure-3 inventory where recorded.
inventory=F/'provenance/final_file_inventory.sha256';pin={}
for line in inventory.read_text().splitlines():
 digest,name=line.split(None,1);pin[name.strip()]=digest
verified=0
for p in [F/'channel_selection_validation.tsv',validation_path,F/'provenance/run_identity.tsv',F/'evaluation_whole_genome/pairwise_metrics.csv']:
 assert pin[str(p)]==sha(p),p;verified+=1
for stem,n in [('Supplementary_Table_At176_scratch_vs_pretrained',176),('Supplementary_Table_At_targets_176',176),('Supplementary_Table_Alyrata_targets',2)]:
 r=rows(O/(stem+'.tsv'));assert len(r)==n
 assert [int(x['target_index']) for x in r]==list(range(n))
 assert len({x['identifier'] for x in r})==n
 assert r==rows(O/(stem+'.csv'),',')
paired=rows(O/'Supplementary_Table_At176_scratch_vs_pretrained.tsv')
for r in paired:
 for metric in ['pearson_r','spearman_rho','poisson_nll']:
  a=float(r['random_initialization_'+metric]);b=float(r['mammalian_pretrained_fine_tuned_'+metric]);d=float(r['delta_'+metric])
  assert math.isfinite(a) and math.isfinite(b) and math.isfinite(d) and b-a==d
 assert float(r['delta_pearson_r'])>0
from validate_extended_data import validate
extended=validate()
protected=json.loads((O/'clarification_baseline.json').read_text())['protected_supplementary_files']
for name,h in protected.items():assert sha(O/name)==h,name
report={'extended_data':extended,'supplementary_files_byte_unchanged':len(protected),'status':'PASS','all_original_sources_unchanged':len(sources),'Figure3_selector_independently_reproduced_from_validation_metrics':True,'Figure3_final_inventory_matches':verified,'table_order_uniqueness_deltas_csv_roundtrip':'PASS','extra_sources':{str(p):sha(p) for p in [validation_path,inventory]}}
with (O/'release_validation.json').open('w') as f:json.dump(report,f,indent=2)
print(json.dumps(report,indent=2))
