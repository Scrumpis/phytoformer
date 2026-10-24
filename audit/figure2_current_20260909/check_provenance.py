import json,hashlib,csv,subprocess
from pathlib import Path
import numpy as np
from scipy.stats import pearsonr
R=Path(__file__).resolve().parents[2];O=Path(__file__).parent
C=json.loads((R/'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text());F=Path(C['canonical_output_root']);E=Path(C['full_model']['evaluation'])
c=json.loads((R/'revalidation/figure2_publication/canonical_fig2c_20260831/fig2c_data_contract.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
checks={}
for v in c['canonical_files'].values():
 checks[v['path']]=sha(v['path']);assert checks[v['path']]==v['sha256']
for part,key in [('observed','evaluation_archive'),('zero_shot','prediction_tensor'),('zero_shot','prediction_provenance'),('fine_tuned','evaluation_provenance')]:
 p=c[part][key];checks[p]=sha(p);assert checks[p]==c[part][key+'_sha256']
with np.load(E/'predictions_and_targets.npz') as f:p=f['predictions'].reshape(-1,176);t=f['targets'].reshape(-1,176)
with (E/'per_track_metrics.tsv').open() as f:rs=list(csv.DictReader(f,delimiter='\t'))
x=np.array([float(pearsonr(p[:,i],t[:,i]).statistic) for i in range(176)]);y=np.array([float(r['pearson_r']) for r in rs]);assert np.array_equal(x,y)
checks['all_176_metrics_recomputed_from_npz_exact']=True
# Inventory historical full-model summaries separately, without assigning identity from proximity.
paths=subprocess.check_output(['rg','--files','/mnt/gs21/scratch/john7932/enformer/athaliana/finetune'],text=True).splitlines()
paths += ['/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727/held_out_test_evaluation/summary.json',str(R/'revalidation/fig2c_revalidation_20260828/historical_fp16_matched_evaluation/summary.json')]
summaries=[]
for path in paths:
 if not path.endswith('/summary.json'):continue
 d=json.loads(Path(path).read_text());summaries.append(dict(path=path,summary=d))
(O/'historical_full_summaries.json').write_text(json.dumps(summaries,indent=2))
(O/'additional_provenance_checks.json').write_text(json.dumps(checks,indent=2))
print(json.dumps(checks,indent=2))
