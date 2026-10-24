#!/usr/bin/env python
"""Run CPU controls from persisted canonical artifacts; never writes outside ROOT."""
import argparse, csv, hashlib, json, os, platform, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import pyBigWig
from scipy.stats import spearmanr
import matplotlib.pyplot as plt
from control_utils import *

EXT = Path("/mnt/gs21/scratch/john7932/enformer/athaliana")
ZS = EXT/"zeroshot/eval_zero_shot"
BED = EXT/"data/athaliana.Chr4_9292529-18585056.win4096.nonoverlap.bed"
FASTA = EXT/"data/GCF_000001735.4_TAIR10.1_genomic_clean.fa"
GFF = EXT/"data/GCF_000001735.4_TAIR10.1_genomic_clean.gff"
GRID = EXT/"revalidation/subset_grid_lr1e-4_final_20260724"
SEED=20260727

def stamp(): return datetime.now(timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(8<<20),b""): h.update(b)
    return h.hexdigest()
def write_tsv(name, df):
    p=safe_output(ROOT/"tables"/name); df.to_csv(p,sep="\t",index=False); return p
def write_json(name, obj):
    p=safe_output(ROOT/name); p.write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n"); return p
def assay(s): return str(s).split(":",1)[0].upper().replace("DNASE","ATAC")
def bw_vector(path, regions, binsize=512, chrom_alias=None, coordinate_offset=0):
    vals=[]; bw=pyBigWig.open(str(path))
    try:
        chroms=bw.chroms()
        for chrom,start,end,*_ in regions:
            c=chrom if chrom in chroms else (chrom_alias or chrom)
            offset = 0 if chrom in chroms else coordinate_offset
            nbin=(end-start)//binsize
            row=bw.stats(c,start-offset,end-offset,type="mean",
                         nBins=nbin,exact=True)
            row=[0.0 if v is None else v for v in row]
            vals.extend(row)
    finally: bw.close()
    return np.asarray(vals,float)
def load_regions():
    out=[]
    for line in BED.read_text().splitlines():
        x=line.split("\t"); out.append((x[0],int(x[1]),int(x[2]),*x[3:]))
    return out

def pretraining_summary():
    rows=[]; per=[]
    for rep in (1,2,3):
      for typ in ("finetuned","linear_probe"):
        d=GRID/f"tair10_targets_2_rep{rep}"/typ/"accepted_plotting_outputs"
        s=json.loads((d/"summary.json").read_text())
        rows.append({"comparison_arm":typ,"initialization":"mammalian_pretrained",
          "replicate":rep,"nominal_tracks_per_assay":2,"actual_tracks":s["tracks"],
          **{k:s.get(k) for k in ["mean_pearson","median_pearson","mean_spearman","median_spearman","mean_poisson_nll_full","undefined_pearson_tracks","undefined_spearman_tracks"]}})
        q=pd.read_csv(d/"per_track_metrics.tsv",sep="\t")
        q.insert(0,"replicate",rep); q.insert(0,"comparison_arm",typ); per.append(q)
    write_tsv("pretraining_vs_random_summary.tsv",pd.DataFrame(rows))
    write_tsv("pretraining_vs_random_per_track.tsv",pd.concat(per,ignore_index=True))
    curve=[]
    for rep in (1,2,3):
      log=GRID/f"tair10_targets_2_rep{rep}/finetuned/attempts/attempt_1_seed42/train/stdout.log"
      for line in log.read_text(errors="replace").splitlines():
        if line.startswith("[Valid] Epoch"):
          z=line.replace("[Valid] Epoch ","").replace(" - Avg Loss: ",",").split(",")
          curve.append({"comparison_arm":"finetuned","replicate":rep,"epoch":int(z[0]),"validation_poisson_nll":float(z[1])})
    c=pd.DataFrame(curve); write_tsv("pretraining_vs_random_learning_curve.tsv",c)
    fig,ax=plt.subplots(figsize=(6,4))
    for (arm,rep),g in c.groupby(["comparison_arm","replicate"]): ax.plot(g.epoch,g.validation_poisson_nll,label=f"{arm} r{rep}")
    ax.set(xlabel="epoch",ylabel="validation Poisson NLL"); ax.legend(fontsize=7); fig.tight_layout()
    for ext in ("png","pdf"): fig.savefig(safe_output(ROOT/"figures"/f"pretraining_vs_random_learning_curve.{ext}"))
    plt.close(fig)
    d=pd.DataFrame(rows); fig,ax=plt.subplots(figsize=(5,4))
    for arm,g in d.groupby("comparison_arm"): ax.scatter([arm]*len(g),g.mean_pearson,label=arm)
    ax.set_ylabel("mean test Pearson"); fig.tight_layout()
    for ext in ("png","pdf"): fig.savefig(safe_output(ROOT/"figures"/f"pretraining_vs_random_summary.{ext}"))
    plt.close(fig)
    return rows

def null_and_covariates(perms):
    regions=load_regions(); lengths=[(r[2]-r[1])//512 for r in regions]
    pairs=pd.read_csv(ZS/"pairwise_metrics_updated_targets.tsv",sep="\t",usecols=["targ_identifier","targ_path","targ_desc","pred_identifier","pred_path","pred_desc","pearson"])
    best=pairs.loc[pairs.groupby("targ_identifier").pearson.idxmax()].reset_index(drop=True)
    # Resolve relative prediction paths against zero-shot root.
    predroot=EXT/"zeroshot"
    P=[]; T=[]
    for _,r in best.iterrows():
        P.append(bw_vector(predroot/r.pred_path,regions,
                          chrom_alias="Chr4:9292529-18585056",
                          coordinate_offset=9292529))
        T.append(bw_vector(Path(r.targ_path),regions))
    P=np.stack(P,1); T=np.stack(T,1)
    raw=np.diag(pearson_matrix(P,T))
    # Eight-bin windows permit shifts 2..6; exclude 0, 1, and 7-bin shifts.
    shifts=circular_shifts(lengths,perms,SEED,min_shift=2)
    null=[]
    for row in shifts:
        ps=shift_regions(P,lengths,row)
        null.append(np.diag(pearson_matrix(ps,T)))
    null=np.asarray(null)
    dist=pd.DataFrame({"permutation":np.repeat(np.arange(perms),len(best)),"target":np.tile(best.targ_identifier,perms),"pearson":null.ravel()})
    write_tsv("zero_shot_null_distributions.tsv",dist)
    stats={"best_match_mean":float(raw.mean()),"best_match_max":float(raw.max()),"best_match_q90":float(np.quantile(raw,.9))}
    ns={"best_match_mean":null.mean(1),"best_match_max":null.max(1),"best_match_q90":np.quantile(null,.9,axis=1)}
    sm=[]
    for k,v in stats.items(): sm.append({"statistic":k,"observed":v,"null_mean":float(ns[k].mean()),"null_ci025":float(np.quantile(ns[k],.025)),"null_ci975":float(np.quantile(ns[k],.975)),"empirical_p":empirical_p(v,ns[k]),"permutations":perms})
    write_tsv("zero_shot_null_summary.tsv",pd.DataFrame(sm))
    # Label null: matched assay mean minus mismatched assay mean over all pairwise rows.
    pairs["pa"]=pairs.pred_desc.map(assay); pairs["ta"]=pairs.targ_desc.map(assay)
    obs=float(pairs.loc[pairs.pa==pairs.ta,"pearson"].mean()-pairs.loc[pairs.pa!=pairs.ta,"pearson"].mean())
    rng=np.random.default_rng(SEED); cats=pairs[["pred_identifier","pa"]].drop_duplicates()
    lab=[]
    for i in range(perms):
        mp=dict(zip(cats.pred_identifier,rng.permutation(cats.pa)))
        same=pairs.pred_identifier.map(mp).to_numpy()==pairs.ta.to_numpy()
        lab.append(float(pairs.pearson.to_numpy()[same].mean()-pairs.pearson.to_numpy()[~same].mean()))
    write_tsv("zero_shot_assay_label_permutations.tsv",pd.DataFrame({"permutation":range(perms),"matched_minus_mismatched":lab}))
    metrics={"seed":SEED,"permutations":perms,"spatial":sm,"assay_label":{"observed":obs,"null_mean":float(np.mean(lab)),"empirical_p":empirical_p(obs,lab)},"pairs":len(pairs),"best_targets":len(best)}
    write_json("results/zero_shot_null_metrics.json",metrics)
    fig,ax=plt.subplots(figsize=(6,4)); ax.hist(ns["best_match_mean"],30); ax.axvline(stats["best_match_mean"],color="red"); ax.set_xlabel("mean best-match Pearson")
    fig.tight_layout()
    for ext in ("png","pdf"): fig.savefig(safe_output(ROOT/"figures"/f"zero_shot_observed_vs_null.{ext}"))
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,4)); ax.hist(lab,30); ax.axvline(obs,color="red"); ax.set_xlabel("matched − mismatched assay mean")
    fig.tight_layout()
    for ext in ("png","pdf"): fig.savefig(safe_output(ROOT/"figures"/f"zero_shot_assay_enrichment_null.{ext}"))
    plt.close(fig)
    # Sequence-only covariates, cross-fitted by evaluation window (annotation fixed effects unavailable within one chromosome).
    seqs={}; name=None
    for line in FASTA.read_text().splitlines():
        if line.startswith(">"): name=line[1:].split()[0]; seqs[name]=[]
        else: seqs[name].append(line.strip().upper())
    seqs={k:"".join(v) for k,v in seqs.items()}
    cov=[]; groups=[]
    for gi,(chrom,start,end,*_) in enumerate(regions):
      for a in range(start,end,512):
        s=seqs[chrom][a:min(a+512,end)]; n=max(1,len(s))
        cov.append({"chrom":chrom,"start":a,"end":min(a+512,end),"gc_fraction":(s.count("G")+s.count("C"))/n,"n_fraction":sum(c not in "ACGT" for c in s)/n,"window_id":gi})
        groups.append(gi)
    cv=pd.DataFrame(cov); write_tsv("genomic_covariates.tsv",cv)
    X=cv[["gc_fraction","n_fraction"]].to_numpy(); groups=np.asarray(groups)
    Pr,Pfit=crossfit_ridge_residuals(X,P,groups,alpha=1.0); Tr,Tfit=crossfit_ridge_residuals(X,T,groups,alpha=1.0)
    residual=np.diag(pearson_matrix(Pr,Tr))
    tab=pd.DataFrame({"target_identifier":best.targ_identifier,"prediction_identifier":best.pred_identifier,"target_assay":best.targ_desc.map(assay),"prediction_assay":best.pred_desc.map(assay),"raw_pearson":raw,"residualized_pearson":residual,"delta":residual-raw})
    write_tsv("raw_vs_residualized_correlations.tsv",tab)
    ag=tab.assign(matched=tab.target_assay==tab.prediction_assay).groupby("matched")[["raw_pearson","residualized_pearson"]].agg(["mean","median","count"]).reset_index()
    ag.columns=["_".join(map(str,c)).strip("_") for c in ag.columns]; write_tsv("raw_vs_residualized_assay_groups.tsv",ag)
    cs=pd.DataFrame([{"pairs":len(tab),"raw_mean":raw.mean(),"residualized_mean":residual.mean(),"mean_change":(residual-raw).mean(),"covariate_only_target_mean_pearson":np.diag(pearson_matrix(Tfit,T)).mean(),"covariates":"GC_fraction,N_fraction","crossfit_unit":"evaluation_window"}])
    write_tsv("covariate_control_summary.tsv",cs)
    write_json("results/covariate_control_metrics.json",{"seed":SEED,"pairs":len(tab),"bins":len(cv),"covariates":["gc_fraction","n_fraction"],"crossfit_unit":"evaluation_window","raw_mean":float(raw.mean()),"residualized_mean":float(residual.mean())})
    fig,ax=plt.subplots(figsize=(5,5)); ax.scatter(raw,residual,s=12); ax.axline((0,0),slope=1,color="grey"); ax.set(xlabel="raw Pearson",ylabel="residualized Pearson"); fig.tight_layout()
    for ext in ("png","pdf"): fig.savefig(safe_output(ROOT/"figures"/f"raw_vs_residualized_zero_shot.{ext}"))
    plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,4)); ax.boxplot([raw,residual],labels=["raw","residualized"]); ax.set_ylabel("best-pair Pearson"); fig.tight_layout()
    for ext in ("png","pdf"): fig.savefig(safe_output(ROOT/"figures"/f"raw_vs_residualized_assay_structure.{ext}"))
    plt.close(fig)
    return metrics

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--permutations",type=int,default=100); args=ap.parse_args()
    print(json.dumps({"command":sys.argv,"start":stamp(),"seed":SEED,"root":str(ROOT)},indent=2),flush=True)
    a=pretraining_summary(); z=null_and_covariates(args.permutations)
    print(json.dumps({"end":stamp(),"exit_status":0,"pretraining_rows":len(a),"zero_shot":z},indent=2),flush=True)
if __name__=="__main__": main()
