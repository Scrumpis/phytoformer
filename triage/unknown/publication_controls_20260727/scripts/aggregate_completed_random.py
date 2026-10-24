#!/usr/bin/env python
"""Aggregate paired pretrained/random controls after manual GPU completion."""
import json,re
from datetime import datetime,timezone
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
GRID=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_grid_lr1e-4_final_20260724")
SUB=Path("/mnt/gs21/scratch/john7932/enformer/athaliana/evaluation/subsets")
START="<!-- RANDOM_CONTROL_AGGREGATE_START -->"
END="<!-- RANDOM_CONTROL_AGGREGATE_END -->"

def validations(log):
    rows=[]
    for line in Path(log).read_text(errors="replace").splitlines():
        m=re.match(r"\[Valid\] Epoch (\d+) - Avg Loss: ([0-9.eE+-]+)",line)
        if m: rows.append((int(m.group(1)),float(m.group(2))))
    return rows
def last_global_step(log):
    values=[]
    for line in Path(log).read_text(errors="replace").splitlines():
        if '"event": "epoch_training_metrics"' in line:
            try: values.append(json.loads(line.split("[DIAGNOSTIC] ",1)[1])["global_optimizer_step"])
            except Exception: pass
    return max(values) if values else None
def elapsed(log):
    text=Path(log).read_text(errors="replace")
    a=re.search(r"start_utc=(\S+)",text); b=re.search(r"(?:completion|end)_utc=(\S+)",text)
    if not a or not b:return None
    return (pd.Timestamp(b.group(1))-pd.Timestamp(a.group(1))).total_seconds()
def random_dir(rep):
    candidates=[
      ROOT/f"runs/random_full_model_rep{rep}_restart_to_early_stop",
      ROOT/f"runs/random_full_model_rep{rep}"]
    return next((x for x in candidates if (x/"evaluation/summary.json").is_file()),None)
def pretrained_wall(rep):
    p=GRID/f"tair10_targets_2_rep{rep}/finetuned/attempts/attempt_1_seed42/train/provenance.tsv"
    d=dict(line.rstrip().split("\t",1) for line in p.read_text().splitlines() if "\t" in line)
    return (pd.Timestamp(d["completion_time"])-pd.Timestamp(d["start_time"])).total_seconds()

summary=[]; tracks=[]; curves=[]
for rep in (1,2,3):
    rd=random_dir(rep)
    if rd is None: continue
    rs=json.loads((rd/"evaluation/summary.json").read_text())
    rt=json.loads((rd/"train/training_summary.json").read_text())
    rmeta=json.loads((rd/"train/checkpoint_metadata.json").read_text())
    rlog=rd/"train/stdout_stderr.log"
    early="[INFO] Early stopping triggered." in rlog.read_text(errors="replace")
    if not early: raise ValueError(f"replicate {rep} did not genuinely early-stop")
    pd0=GRID/f"tair10_targets_2_rep{rep}/finetuned"
    ps=json.loads((pd0/"accepted_plotting_outputs/summary.json").read_text())
    ptrain=pd0/"attempts/attempt_1_seed42"
    pt=json.loads((ptrain/"training_summary.json").read_text())
    plog=ptrain/"train/stdout.log"
    selected=pd.read_csv(SUB/f"tair10_targets_2_rep{rep}.txt",sep="\t")
    ids=",".join(selected.identifier)
    for arm,s,t,meta,log,seed,wall in [
      ("pretrained",ps,pt,pt["checkpoint"],plog,42,pretrained_wall(rep)),
      ("random",rs,rt,rmeta,rlog,{1:42,2:43,3:44}[rep],elapsed(rlog))]:
        summary.append({
          "replicate":rep,"arm":arm,"selected_identifiers":ids,"seed":seed,
          "best_epoch":meta["checkpoint_epoch_one_based"],
          "termination_epoch":t["termination_epoch_one_based"],
          "optimizer_steps":last_global_step(log),"wall_time_seconds":wall,
          "mean_pearson":s["mean_pearson"],"median_pearson":s["median_pearson"],
          "mean_spearman":s["mean_spearman"],"median_spearman":s["median_spearman"],
          "poisson_nll":s["mean_poisson_nll_full"],
          "early_stopping_triggered":"[INFO] Early stopping triggered." in Path(log).read_text(errors="replace"),
          "termination_reason":"early_stopping" if "[INFO] Early stopping triggered." in Path(log).read_text(errors="replace") else "maximum_ceiling",
        })
        for epoch,val in validations(log):
            curves.append({"replicate":rep,"arm":arm,"epoch":epoch,"validation_poisson_nll":val})
    q=pd.read_csv(pd0/"accepted_plotting_outputs/per_track_metrics.tsv",sep="\t")
    q.insert(0,"arm","pretrained");q.insert(0,"replicate",rep);tracks.append(q)
    q=pd.read_csv(rd/"evaluation/per_track_metrics.tsv",sep="\t")
    q.insert(0,"arm","random");q.insert(0,"replicate",rep);tracks.append(q)
d=pd.DataFrame(summary)
if d.empty: raise SystemExit("no completed random evaluations")
for metric in ("mean_pearson","median_pearson","mean_spearman","median_spearman","poisson_nll"):
    pivot=d.pivot(index="replicate",columns="arm",values=metric)
    delta=(pivot["pretrained"]-pivot["random"] if metric!="poisson_nll"
           else pivot["random"]-pivot["pretrained"])
    d=d.merge(delta.rename(f"paired_advantage_{metric}"),left_on="replicate",right_index=True)
d.to_csv(ROOT/"tables/pretraining_vs_random_summary.tsv",sep="\t",index=False)
pd.concat(tracks,ignore_index=True).to_csv(ROOT/"tables/pretraining_vs_random_per_track.tsv",sep="\t",index=False)
pd.DataFrame(curves).to_csv(ROOT/"tables/pretraining_vs_random_learning_curve.tsv",sep="\t",index=False)
lines=["## Completed paired random-initialization controls","",
       d.to_markdown(index=False,floatfmt=".6g"),"",
       f"Updated `{datetime.now(timezone.utc).isoformat()}`. Positive correlation advantages and positive Poisson-NLL advantage favor pretraining."]
block=START+"\n"+"\n".join(lines)+"\n"+END
report=ROOT/"report/RESULTS.md"; text=report.read_text()
if START in text: text=text[:text.index(START)]+block+text[text.index(END)+len(END):]
else: text=text.rstrip()+"\n\n"+block+"\n"
report.write_text(text)
print(f"aggregated {d.replicate.nunique()} completed paired replicates")
