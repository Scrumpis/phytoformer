#!/usr/bin/env python
import hashlib,json,os,platform,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def cmd(x):
 try:return subprocess.run(x,text=True,capture_output=True,check=False).stdout.strip()
 except Exception as e:return f"ERROR: {e}"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(8<<20),b""):h.update(b)
 return h.hexdigest()
inputs=[
"/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot/eval_zero_shot/pairwise_metrics_updated_targets.tsv",
"/mnt/gs21/scratch/john7932/enformer/athaliana/zeroshot/preds_list.tsv",
"/mnt/gs21/scratch/john7932/enformer/athaliana/data/athaliana.Chr4_9292529-18585056.win4096.nonoverlap.bed",
"/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa",
"/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.gff",
"/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/statistics.json",
"/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/sequences.bed",
"/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/targets.txt",
]
for r in (1,2,3):
 inputs.append(f"/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets/tair10_targets_2_rep{r}.txt")
 inputs.append(f"/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724/tair10_targets_2_rep{r}/finetuned/attempts/attempt_1_seed42/tair10_targets_2_rep{r}_finetuned.pth")
m={"created_utc":datetime.now(timezone.utc).isoformat(),"root":str(ROOT),"git":{"commit":cmd(["git","rev-parse","HEAD"]),"branch":cmd(["git","branch","--show-current"]),"status_short":cmd(["git","status","--short"])},
"hardware":{"nvidia_smi":cmd(["nvidia-smi","--query-gpu=index,name,memory.total,driver_version","--format=csv,noheader"]),"cuda_visible_devices":os.getenv("CUDA_VISIBLE_DEVICES"),"cpu_count":os.cpu_count()},
"environment":{"python":sys.version,"platform":platform.platform(),"executable":sys.executable},
"inputs":[{"path":p,"exists":Path(p).is_file(),"size":Path(p).stat().st_size if Path(p).is_file() else None,"sha256":sha(p) if Path(p).is_file() else None} for p in inputs],
"canonical_model":{"constructor":"enformer_pytorch.from_pretrained + HeadAdapterWrapper(post_transformer_embed=False, output_activation=Softplus)","checkpoint_revision":"affe5713ae9017460706a44108289b13c5fee16c","checkpoint_weights_sha256":"99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"},
"seeds":{"controls":20260727,"canonical_training":42}}
p=ROOT/"run_manifest.json"
if p.exists(): raise FileExistsError(p)
p.write_text(json.dumps(m,indent=2)+"\n")
