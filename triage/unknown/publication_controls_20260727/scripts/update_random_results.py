#!/usr/bin/env python
"""Integrate the completed random replicate into isolated summary artifacts."""
import json,re
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
run=ROOT/"runs/random_full_model_rep1"
summary=json.loads((run/"evaluation/summary.json").read_text())
table=ROOT/"tables/pretraining_vs_random_summary.tsv"
d=pd.read_csv(table,sep="\t")
d=d[~((d.comparison_arm=="random_full_model") & (d.replicate==1))]
row={"comparison_arm":"random_full_model","initialization":"random","replicate":1,
     "nominal_tracks_per_assay":2,"actual_tracks":summary["tracks"]}
for k in ["mean_pearson","median_pearson","mean_spearman","median_spearman",
          "mean_poisson_nll_full","undefined_pearson_tracks",
          "undefined_spearman_tracks"]:
    row[k]=summary[k]
d=pd.concat([d,pd.DataFrame([row])],ignore_index=True)
d.to_csv(table,sep="\t",index=False)
pt=ROOT/"tables/pretraining_vs_random_per_track.tsv"
p=pd.read_csv(pt,sep="\t")
p=p[~((p.comparison_arm=="random_full_model") & (p.replicate==1))]
q=pd.read_csv(run/"evaluation/per_track_metrics.tsv",sep="\t")
q.insert(0,"replicate",1); q.insert(0,"comparison_arm","random_full_model")
pd.concat([p,q],ignore_index=True).to_csv(pt,sep="\t",index=False)
curve=ROOT/"tables/pretraining_vs_random_learning_curve.tsv"
c=pd.read_csv(curve,sep="\t")
c=c[~((c.comparison_arm=="random_full_model") & (c.replicate==1))]
rows=[]
for line in (run/"train/stdout_stderr.log").read_text(errors="replace").splitlines():
    m=re.match(r"\[Valid\] Epoch (\d+) - Avg Loss: ([0-9.eE+-]+)",line)
    if m: rows.append({"comparison_arm":"random_full_model","replicate":1,
                       "epoch":int(m.group(1)),
                       "validation_poisson_nll":float(m.group(2))})
pd.concat([c,pd.DataFrame(rows)],ignore_index=True).to_csv(curve,sep="\t",index=False)
fig,ax=plt.subplots(figsize=(7,4))
for (arm,rep),g in pd.read_csv(curve,sep="\t").groupby(["comparison_arm","replicate"]):
    if arm in {"finetuned","random_full_model"}:
        ax.plot(g.epoch,g.validation_poisson_nll,label=f"{arm} r{rep}")
ax.set(xlabel="epoch",ylabel="validation Poisson NLL"); ax.legend(fontsize=7)
fig.tight_layout()
for ext in ("png","pdf"): fig.savefig(ROOT/"figures"/f"pretraining_vs_random_learning_curve.{ext}")
plt.close(fig)
z=d[d.comparison_arm.isin(["finetuned","random_full_model"])]
fig,ax=plt.subplots(figsize=(6,4))
for arm,g in z.groupby("comparison_arm"):
    ax.scatter([arm]*len(g),g.mean_pearson,label=arm)
ax.set_ylabel("mean held-out Pearson"); fig.tight_layout()
for ext in ("png","pdf"): fig.savefig(ROOT/"figures"/f"pretraining_vs_random_summary.{ext}")
plt.close(fig)
pre=d[(d.comparison_arm=="finetuned")&(d.replicate==1)].iloc[0]
out={"comparison":"replicate_1_completed_training_policy",
     "pretrained":pre.to_dict(),"random":row,
     "delta_pretrained_minus_random":{
       "mean_pearson":float(pre.mean_pearson-row["mean_pearson"]),
       "median_pearson":float(pre.median_pearson-row["median_pearson"]),
       "mean_spearman":float(pre.mean_spearman-row["mean_spearman"]),
       "median_spearman":float(pre.median_spearman-row["median_spearman"]),
       "poisson_nll_random_minus_pretrained":float(row["mean_poisson_nll_full"]-pre.mean_poisson_nll_full)},
     "pretrained_termination_epoch":28,"random_termination_epoch":60,
     "random_selected_epoch":56,
     "interpretation":"preliminary support under matched training policy; one random replicate"}
(ROOT/"results/pretraining_vs_random_metrics.json").write_text(json.dumps(out,indent=2)+"\n")
