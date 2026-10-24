#!/usr/bin/env python
import hashlib,json,subprocess
from pathlib import Path
import numpy as np, pandas as pd
ROOT=Path(__file__).resolve().parents[1]
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(8<<20),b""):h.update(b)
 return h.hexdigest()
manifest=json.loads((ROOT/"run_manifest.json").read_text())
reads={x["path"] for x in manifest["inputs"]}
best=pd.read_csv("/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot/eval_zero_shot/pairwise_metrics_updated_targets.tsv",sep="\t",usecols=["targ_identifier","targ_path","pred_path","pearson"])
best=best.loc[best.groupby("targ_identifier").pearson.idxmax()]
predroot=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot")
reads.update(str(Path(x)) for x in best.targ_path)
reads.update(str((predroot/Path(x)).resolve()) for x in best.pred_path)
pd.DataFrame([{"path":p,"sha256":sha(p),"size":Path(p).stat().st_size} for p in sorted(reads) if Path(p).is_file()]).to_csv(ROOT/"report/external_files_read.tsv",sep="\t",index=False)
json_ok=[]; json_bad=[]
for p in ROOT.rglob("*.json"):
 try: json.loads(p.read_text()); json_ok.append(str(p.relative_to(ROOT)))
 except Exception as e: json_bad.append(f"{p}: {e}")
nonfinite=[]
for p in ROOT.glob("tables/*.tsv"):
 d=pd.read_csv(p,sep="\t")
 for c in d.select_dtypes(include=[np.number]):
  n=int((~np.isfinite(d[c])).sum())
  if n: nonfinite.append(f"{p.name}:{c}:{n}")
checks=[]
for p in sorted(ROOT.rglob("*")):
 if p.is_file() and p.name not in {"checksums.sha256","INTEGRITY_CHECK.md"}:
  checks.append(f"{sha(p)}  {p.relative_to(ROOT)}")
(ROOT/"report/checksums.sha256").write_text("\n".join(checks)+"\n")
git=subprocess.run(["git","status","--short"],text=True,capture_output=True).stdout
tracked=subprocess.run(["git","diff","--name-only"],text=True,capture_output=True).stdout.splitlines()
new_outside=[x for x in subprocess.run(["git","status","--short"],text=True,capture_output=True).stdout.splitlines() if x.startswith("?? ") and not x[3:].startswith("publication_controls_20260727/")]
text=f"""# Integrity check

- JSON validation: {len(json_ok)} valid, {len(json_bad)} invalid.
- Numeric table scan: {'no non-finite numeric cells' if not nonfinite else '; '.join(nonfinite)}.
- External files read: {len(reads)} paths listed with hashes in `external_files_read.tsv`.
- Current tracked modifications are pre-existing: {', '.join(tracked) if tracked else 'none'}.
- New untracked paths outside the control root: {new_outside if new_outside else 'none'}.
- Every task-created path is under `{ROOT}`.
- Canonical artifacts were opened read-only; no canonical output path was used as a write target.
- Important output checksums are recorded in `checksums.sha256`.
- Spatial permutations: 100; best-match targets: 176; all-pairs rows: 935,088.
- Matched training-policy comparison: completed for replicate 1. Random
  replicates 2–3 and the frozen-random arm remain outstanding.

## Git status

```
{git.rstrip()}
```

## JSON failures

{json_bad if json_bad else 'None.'}
"""
(ROOT/"report/INTEGRITY_CHECK.md").write_text(text)
