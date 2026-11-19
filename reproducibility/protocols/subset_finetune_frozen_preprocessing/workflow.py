#!/usr/bin/env python3
"""Content-addressed registry and fail-closed preflight for frozen subsets."""

import argparse, csv, glob, hashlib, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
DATA = Path(os.environ.get("PHYTOFORMER_DATA_ROOT", "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap"))
REFERENCE = Path(os.environ.get("PHYTOFORMER_REFERENCE_ROOT", "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap"))
HIST_SUBSETS = Path(os.environ.get("PHYTOFORMER_HISTORICAL_SUBSET_ROOT", "/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets"))
FASTA = Path(os.environ.get("PHYTOFORMER_FASTA", "/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa"))
BASE = Path(os.environ.get("PHYTOFORMER_BASE_MODEL", "/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c"))
OUTPUT_ROOT = Path(os.environ.get("PHYTOFORMER_SUBSET_OUTPUT_ROOT", "/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing"))
PYTHON = Path(os.environ.get("PYTHON_BIN", sys.executable))
TRAINER_COMMIT = "8cf4e01d1d01b22d02d05e1a54641085d541a2ab"

EXPECTED = {
 "targets.txt":"90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d",
 "sequences.bed":"ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0",
 "statistics.json":"d56584cf1c28dff4ac283c20a056d86e2c666d40443b6dfcabadf6e5722b09f5",
 "tfrecords/train-0.tfr":"71940734112e766331da17cfb9e92b01ee493d4eec81ec8c4bc97c30640509b1",
 "tfrecords/train-1.tfr":"8c4cab4fbd7551a31cd06a62fa0e6e639e50ccc5a863b469cf03c17eb211977e",
 "tfrecords/valid-0.tfr":"66eb87b0e11cb93822b2c70931a5af2bd65fa52b3a084cd0b8fdc443363c1600",
 "tfrecords/test-0.tfr":"04f30a43dad957dff541cb68055a4a637db653c5f70bfd9d96e4edf6d8f7bfc0",
}
BASE_SHA="99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c"
TRAINER_SHA="732596f91eb22f9358487286a4475db190d197e5461256ae3d5b751663d9ad67"
HELPER_SHA="6824c5b4852fd719090db2a06f7e3d449848307407f9b2623ed7615808cfbfbf"
EVALUATOR_SHA="dd619886102da6cd76b4103d70263e13cb50b8a40974c5ab4d25376437423d17"
SIZES=(1,2,4,8,16,32,64)

def sha(path):
 h=hashlib.sha256()
 with open(path,"rb") as f:
  for b in iter(lambda:f.read(8<<20),b""): h.update(b)
 return h.hexdigest()
def canon(x): return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def cid(prefix,x): return prefix+"_"+hashlib.sha256(canon(x)).hexdigest()[:16]
def rows(path):
 with open(path,newline="") as f:return list(csv.DictReader(f,delimiter="\t"))
def git(*args): return subprocess.check_output(["git","-C",str(REPO),*args],text=True).strip()
def blob(commit,path): return subprocess.check_output(["git","-C",str(REPO),"show",f"{commit}:{path}"])

def dataset_payload():
 return {"schema":1,"assembly":"TAIR10","geometry":{"input":196608,"target":896,"pool":128,"crop":40960},
  "splits":{"train":473,"valid":46,"test":46},"preprocessing":{"ATAC":{"clip_soft":256,"sum_stat":"sum","scale":1},"CHIP":{"clip_soft":608,"sum_stat":"sum","scale":1},"CAGE":{"clip_soft":64,"sum_stat":"sum","scale":1}},"files":EXPECTED}

def build():
 parent=rows(DATA/"targets.txt"); byid={r["identifier"]:(i,r) for i,r in enumerate(parent)}
 if len(parent)!=176 or len(byid)!=176: raise ValueError("frozen parent is not 176 unique targets")
 dp=dataset_payload(); did=cid("dataset",dp); registry=[]; tracks=[]
 for n in SIZES:
  for rep in (1,2,3):
   name=f"tair10_targets_{n}_rep{rep}"; old=rows(HIST_SUBSETS/f"{name}.txt")
   if len(old)!=2*n: raise ValueError(f"{name}: expected {2*n}, got {len(old)}")
   out=[]; ordered=[]; description_changes=0
   for j,o in enumerate(old):
    if o["identifier"] not in byid: raise ValueError(f"{name}: missing {o['identifier']}")
    pi,p=byid[o["identifier"]]
    if o["description"]!=p["description"]: description_changes += 1
    q=dict(p); q["index"]=str(j); out.append(q)
    ident={"parent_index":pi,"identifier":p["identifier"],"description":p["description"]}; ordered.append(ident)
    tracks.append({"subset":name,"subset_index":j,**ident,"assay":p["description"].split(":",1)[0].upper(),"historical_description":o["description"],"description_status":"unchanged" if o["description"]==p["description"] else "updated_from_frozen_parent"})
   sp={"schema":1,"parent_targets_sha256":EXPECTED["targets.txt"],"ordered_tracks":ordered}; sid=cid("subset",sp)
   path=ROOT/"subsets"/f"{name}.txt"
   with open(path,"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=parent[0].keys(),delimiter="\t",lineterminator="\n");w.writeheader();w.writerows(out)
   registry.append({"subset":name,"per_assay":n,"tracks":2*n,"subset_id":sid,"manifest":str(path.relative_to(REPO)),"manifest_sha256":sha(path),"historical_manifest_sha256":sha(HIST_SUBSETS/f"{name}.txt"),"description_updates_from_frozen_parent":description_changes,"parent_indices":",".join(str(x["parent_index"]) for x in ordered)})
 with open(ROOT/"subset_registry.tsv","w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=registry[0].keys(),delimiter="\t",lineterminator="\n");w.writeheader();w.writerows(registry)
 with open(ROOT/"subset_tracks.tsv","w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=tracks[0].keys(),delimiter="\t",lineterminator="\n");w.writeheader();w.writerows(tracks)
 (ROOT/"dataset_manifest.json").write_text(json.dumps({"dataset_id":did,**dp},indent=2,sort_keys=True)+"\n")
 print(f"dataset_id\t{did}"); print(f"subsets\t{len(registry)}")

def registry(): return {r["subset"]:r for r in rows(ROOT/"subset_registry.tsv")}
def config(entry,seed):
 return {"schema":1,"dataset_id":json.loads((ROOT/"dataset_manifest.json").read_text())["dataset_id"],"subset_id":entry["subset_id"],
 "pretrained_sha256":BASE_SHA,"trainer_commit":TRAINER_COMMIT,"trainer_sha256":TRAINER_SHA,"helper_sha256":HELPER_SHA,
 "seed":seed,"precision":"bf16","optimizer":"Adam(beta1=0.9,beta2=0.999,eps=1e-8)","learning_rate":0.0001,
 "batch_size":2,"gradient_accumulation":8,"epochs":100,"early_stopping":{"patience":8,"min_delta":0.001},
 "scheduler":"625-step warmup then ReduceLROnPlateau(factor=0.5,patience=2,min_lr=1e-6)","augmentation":{"reverse_complement":True,"jitter_bp":3},"crop_bp":40960,"gradient_clip_max_norm":0.2,"nonfinite_policy":"recover-last-good"}

def verify_core(full_records=False):
 dependency_check = subprocess.run(
  [str(PYTHON), "-c", "import torch,enformer_pytorch,tfrecord; from google.protobuf.internal import builder"],
  text=True, capture_output=True,
 )
 if dependency_check.returncode:
  detail=(dependency_check.stderr or dependency_check.stdout).strip().splitlines()
  raise RuntimeError(
   f"Python dependency preflight failed for {PYTHON}: "
   f"{detail[-1] if detail else 'unknown import error'}"
  )
 for rel,want in EXPECTED.items():
  p=DATA/rel
  if not p.is_file() or sha(p)!=want: raise ValueError(f"dataset identity failure: {p}")
 if sha(BASE/"pytorch_model.bin")!=BASE_SHA: raise ValueError("base model hash mismatch")
 if hashlib.sha256(blob(TRAINER_COMMIT,"finetune/finetune_enformer.py")).hexdigest()!=TRAINER_SHA: raise ValueError("trainer blob mismatch")
 if hashlib.sha256(blob(TRAINER_COMMIT,"finetune/training_utils.py")).hexdigest()!=HELPER_SHA: raise ValueError("helper blob mismatch")
 if sha(REPO/"reproducibility/protocols/evaluate_publication_checkpoint.py")!=EVALUATOR_SHA: raise ValueError("evaluator content changed; review and repin")
 cmd=[str(PYTHON),str(REPO/"reproducibility/protocols/preprocessing_ab_20260828/validate_dataset.py"),"--reference-root",str(REFERENCE),"--data-root",str(DATA),"--source-manifest",str(REPO/"reproducibility/protocols/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt"),"--candidate-manifest",str(REPO/"reproducibility/protocols/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt")]
 if full_records: cmd += ["--records","--fasta",str(FASTA)]
 else: cmd += ["--windows-only"]
 out=subprocess.check_output(cmd,text=True)
 if "STATUS: PASS" not in out: raise ValueError("leakage validator did not pass")

def preflight(name,seed,full_records=False,quiet=False,allow_existing=False):
 reg=registry();
 if name not in reg: raise ValueError(f"unknown subset {name}")
 e=reg[name]; verify_core(full_records)
 manifest=ROOT/"subsets"/Path(e["manifest"]).name  # Historical registry paths; identity is checked below.
 if sha(manifest)!=e["manifest_sha256"]: raise ValueError("subset manifest hash mismatch")
 rs=rows(manifest); inds=[int(x) for x in e["parent_indices"].split(",")]
 if len(rs)!=int(e["tracks"]) or len(inds)!=len(set(inds)): raise ValueError("subset cardinality/duplicate failure")
 parent=rows(DATA/"targets.txt")
 for j,(r,i) in enumerate(zip(rs,inds)):
  if int(r["index"])!=j or r["identifier"]!=parent[i]["identifier"] or r["description"]!=parent[i]["description"]: raise ValueError("subset order/identity failure")
 c=config(e,seed); rid=cid("run",c); out=OUTPUT_ROOT/name/rid
 if out.exists() and not allow_existing: raise FileExistsError(f"refusing existing run output: {out}")
 dirty=bool(git("status","--porcelain")); train=str(DATA/"tfrecords/train-*.tfr"); valid=str(DATA/"tfrecords/valid-*.tfr")
 if str(REFERENCE) in train+valid: raise ValueError("historical TFRecord path detected")
 result={"run_id":rid,"output":str(out),"subset":name,"subset_id":e["subset_id"],"tracks":int(e["tracks"]),"indices":inds,"config":c,"manifest":str(manifest),"manifest_sha256":e["manifest_sha256"]}
 result["repository_head_at_preflight"]=git("rev-parse","HEAD"); result["repository_dirty_at_preflight"]=dirty
 if out.exists() and allow_existing:
  saved=out/"run_manifest.json"
  if not saved.is_file(): raise ValueError(f"existing output lacks run_manifest.json: {out}")
  prior=json.loads(saved.read_text())
  for key in ("run_id","subset_id","indices","config","manifest_sha256"):
   if prior.get(key)!=result.get(key): raise ValueError(f"existing run manifest mismatch: {key}")
 if not quiet:
  print("SUBSET PREFLIGHT\n");print(f"subset: {name}\nsubset_id: {e['subset_id']}\ntracks: {e['tracks']}")
  print(f"\nTRAINER\npolicy: current_verified\nrepository_head: {result['repository_head_at_preflight']}\ngit_commit: {TRAINER_COMMIT}\ntrainer_sha256: {TRAINER_SHA}\nhelper_sha256: {HELPER_SHA}\ngit_dirty: {'YES' if dirty else 'NO'}")
  dm=json.loads((ROOT/"dataset_manifest.json").read_text());print(f"\nDATASET\ndataset_id: {dm['dataset_id']}\ntargets_sha256: {EXPECTED['targets.txt']}\nsequences_sha256: {EXPECTED['sequences.bed']}\nleakage_validation: PASS")
  print(f"\nTFR RESOLUTION\ntrain: {train}\nvalidation: {valid}\nsource_width: 176\nselected_width: {e['tracks']}\nhistorical_path_detected: NO")
  print(f"\nTRAINING\nseed: {seed}\nprecision: bf16\nbatch_size: 2\nlearning_rate: 0.0001\noptimizer: Adam\nscheduler: warmup625 + ReduceLROnPlateau\nepochs: 100\nearly_stopping: patience8/min_delta0.001\ncrop: 40960\naugmentation: reverse-complement + jitter3\ngradient_accumulation: 8")
  print(f"\nOUTPUT\nrun_id: {rid}\ndirectory: {out}\nexists: {'YES' if out.exists() else 'NO'}\n\nSTATUS: PASS")
 return result

def main():
 p=argparse.ArgumentParser();p.add_argument("--build",action="store_true");p.add_argument("--subset");p.add_argument("--all",action="store_true");p.add_argument("--seed",type=int,default=42);p.add_argument("--full-record-validation",action="store_true");p.add_argument("--json",action="store_true");p.add_argument("--allow-existing-output",action="store_true");a=p.parse_args()
 if a.build: build();return
 names=list(registry()) if a.all else [a.subset]
 if not names or names==[None]:p.error("choose --subset or --all")
 results=[]
 for name in names:
  r=preflight(name,a.seed,a.full_record_validation,quiet=a.json,allow_existing=a.allow_existing_output);results.append(r)
  if a.all and not a.json: print("\n"+"="*72+"\n")
 if a.json: print(json.dumps(results[0] if len(results)==1 else results,sort_keys=True))

if __name__=="__main__":
 try: main()
 except Exception as e:
  print(f"STATUS: FAIL\nERROR: {e}",file=sys.stderr);raise
