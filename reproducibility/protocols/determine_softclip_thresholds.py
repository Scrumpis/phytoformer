#!/usr/bin/env python3
"""Select prospective assay-level soft-clip thresholds from training signal only.

Primary rule (specified before viewing training estimates): for each track,
compute Q3 + 3*IQR on positive log1p(post-scale, post-pooling signal), transform
back with expm1, take the assay median across tracks, and round half-up to the
nearest positive multiple of 32. No model outputs or metrics are accepted.
"""
from __future__ import annotations
import argparse, hashlib, json, math, multiprocessing as mp, os, re, subprocess, sys, time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyBigWig

PRIMARY_METHOD="track_first_positive_log1p_q3_plus_3iqr_then_assay_median"
ASSAYS=("ATAC","CHIP","CAGE")

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        while b:=f.read(16<<20): h.update(b)
    return h.hexdigest()

def log(msg,fh):
    s=f"[{time.strftime('%Y-%m-%d %H:%M:%S %z')}] {msg}"; print(s,flush=True); print(s,file=fh,flush=True)

def subclass(desc):
    u=desc.upper()
    if not u.startswith("CHIP:"): return "NA"
    for m in ("H3K27ME3","H3K4ME3","H3K36ME3","H3K27AC","H3K9AC","H3K9ME2","H3K9ME3","H3K4ME1","H3K79ME2","H2A.Z","H2AZ","H2AFZ"):
        if m in u: return "H2AZ" if m in ("H2A.Z","H2AFZ") else m
    return "Other ChIP"

def chromatin_class(desc):
    m=subclass(desc)
    if m in ("H3K27ME3","H3K9ME2","H3K9ME3"): return "repressive"
    if m=="NA": return "not_ChIP"
    return "active_or_other"

def read_inputs(metadata,splits,assay_filter):
    m=pd.read_csv(metadata,sep="\t")
    if m["index"].tolist()!=list(range(len(m))): raise ValueError("metadata indices are not contiguous/order-preserving")
    m["assay"]=m.description.str.split(":",n=1).str[0].str.upper()
    if not set(m.assay)<=set(ASSAYS): raise ValueError(f"unsupported assays {set(m.assay)-set(ASSAYS)}")
    if assay_filter: m=m[m.assay.isin(assay_filter)].copy()
    w=pd.read_csv(splits,sep="\t",header=None,names=["chrom","start","end","split"])
    if set(w.split)!={"train","valid","test"}: raise ValueError(f"unexpected split labels {set(w.split)}")
    train=w[w.split.eq("train")].reset_index(drop=True)
    if len(train)!=473 or (w.split.eq("valid").sum(),w.split.eq("test").sum())!=(46,46): raise ValueError("corrected 473/46/46 split contract failed")
    if not ((train.end-train.start)==114688).all(): raise ValueError("training target span is not 114,688 bp")
    return m,w,train

def bw_bins(bw,chrom,start,end,n_bins,stat):
    v=bw.stats(chrom,int(start),int(end),type=stat,nBins=n_bins,exact=True)
    return np.fromiter((0 if x is None or not np.isfinite(x) else x for x in v),dtype=np.float32,count=n_bins)

def extract_track(payload):
    ti,path,stat,scale,windows,n_bins=payload; a=np.empty((len(windows),n_bins),np.float32); bw=pyBigWig.open(path)
    for i,(chrom,start,end) in enumerate(windows): a[i]=bw_bins(bw,chrom,start,end,n_bins,stat)*scale
    bw.close(); return ti,a

def positive_log_fence(x,k=3.0):
    p=np.asarray(x)[np.asarray(x)>0]
    if p.size<100: raise ValueError("fewer than 100 positive observations")
    z=np.log1p(p); q1,q3=np.quantile(z,[.25,.75]); return float(np.expm1(q3+k*(q3-q1)))

def positive_log_mad_fence(x,k=6.0):
    p=np.asarray(x)[np.asarray(x)>0]; z=np.log1p(p); med=np.median(z); mad=np.median(np.abs(z-med))
    return float(np.expm1(med+k*1.4826*mad))

def round32(x): return max(32,int(math.floor(x/32+0.5))*32)

def soft_clip(x,t):
    y=np.asarray(x,dtype=np.float64).copy(); mask=y>t; y[mask]=t-1+np.sqrt(y[mask]-t+1); return y

def diagnostics(x,t):
    x=np.asarray(x,dtype=np.float64); mask=x>t; mass=x.sum(); y=soft_clip(x,t); n=x.size
    order=np.sort(x)
    def top_aff(frac):
        k=max(1,int(math.ceil(n*frac))); return float(np.mean(order[-k:]>t))
    return dict(threshold=float(t),number_above=int(mask.sum()),fraction_entering_softclip=float(mask.mean()),
        signal_mass_above=float(x[mask].sum()),fraction_signal_mass_above=float(x[mask].sum()/mass) if mass>0 else 0,
        minimum_above=float(x[mask].min()) if mask.any() else np.nan,median_above=float(np.median(x[mask])) if mask.any() else np.nan,
        p95_above=float(np.percentile(x[mask],95)) if mask.any() else np.nan,maximum=float(x.max()),maximum_to_threshold=float(x.max()/t) if t>0 else np.inf,
        softclipped_maximum=float(y.max()),maximum_compression_ratio=float(y.max()/x.max()) if x.max()>0 else 1,
        fraction_top_1pct_affected=top_aff(.01),fraction_top_0_1pct_affected=top_aff(.001),fraction_top_0_01pct_affected=top_aff(.0001),
        fraction_values_below_or_equal_threshold_unchanged=float(np.mean(y[x<=t]==x[x<=t])),rank_preserved_by_formula=True)

def git_info(root):
    try:
        return {"branch":subprocess.check_output(["git","rev-parse","--abbrev-ref","HEAD"],cwd=root,text=True).strip(),"commit":subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()}
    except Exception: return {"branch":"unavailable","commit":"unavailable"}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--track-metadata",required=True,help="Ordered target TSV containing file, scale, sum_stat, description")
    ap.add_argument("--split-definitions",required=True,help="Corrected sequences.bed with train/valid/test labels")
    ap.add_argument("--output-dir",required=True)
    ap.add_argument("--assay",action="append",choices=ASSAYS,help="Optional repeated assay filter")
    ap.add_argument("--outer-fence-k",type=float,default=3.0)
    ap.add_argument("--rounding-multiple",type=int,default=32)
    ap.add_argument("--workers",type=int,default=min(16,os.cpu_count() or 1))
    ap.add_argument("--dry-run",action="store_true",help="Validate metadata/splits and report planned inputs without opening BigWigs")
    ap.add_argument("--no-plots",action="store_true")
    ap.add_argument("--resume-training-tensor",action="store_true",help="Reuse an existing complete audit-only training tensor after shape validation")
    args=ap.parse_args()
    if args.rounding_multiple!=32: raise ValueError("Canonical specification requires multiples of 32")
    out=Path(args.output_dir); out.mkdir(parents=True,exist_ok=True)
    with open(out/"threshold_selection.log","a") as lf:
        log("COMMAND "+" ".join(sys.argv),lf); m,w,train=read_inputs(args.track_metadata,args.split_definitions,args.assay)
        log(f"INDEPENDENCE CHECK: accepted CLI inputs are metadata, split definitions, output/control parameters only; train={len(train)} valid_excluded={(w.split=='valid').sum()} test_excluded={(w.split=='test').sum()}",lf)
        log(f"PREDECLARED PRIMARY METHOD {PRIMARY_METHOD}; outer_fence_k={args.outer_fence_k}; round_multiple=32",lf)
        if args.dry_run:
            log(f"DRY RUN PASS tracks={len(m)} assays={m.assay.value_counts().to_dict()}; no BigWig opened",lf); return
        n_bins=896; shape=(len(train),n_bins,len(m)); tensor_path=out/"training_preclip_signal.float32.npy"
        resume_missing=None
        if args.resume_training_tensor and tensor_path.exists() and np.load(tensor_path,mmap_mode="r").shape==shape:
            signal=np.load(tensor_path,mmap_mode="r+")
            complete=np.any(signal!=0,axis=(0,1)); resume_missing=np.where(~complete)[0]
            if len(resume_missing)==0: log(f"Reusing complete training tensor {tensor_path}",lf)
            else: log(f"Resuming interrupted training tensor: complete={int(complete.sum())} missing={len(resume_missing)}",lf)
        else:
            if tensor_path.exists(): raise FileExistsError(f"Refusing existing tensor without --resume-training-tensor: {tensor_path}")
            signal=np.lib.format.open_memmap(tensor_path,mode="w+",dtype="float32",shape=shape)
            windows=list(train[["chrom","start","end"]].itertuples(index=False,name=None))
            resume_missing=np.arange(len(m))
        if resume_missing is not None and len(resume_missing)>0:
            windows=list(train[["chrom","start","end"]].itertuples(index=False,name=None)); payload=[]
            for local_i in resume_missing:
                r=m.iloc[local_i]; stat="sum" if r.sum_stat=="sum" else "mean"; payload.append((local_i,r.file,stat,float(r.scale),windows,n_bins))
            with mp.get_context("spawn").Pool(args.workers) as pool:
                for done,(ti,a) in enumerate(pool.imap_unordered(extract_track,payload),1):
                    signal[:,:,ti]=a
                    if done%10==0 or done==len(payload): log(f"Exact resumed extraction {done}/{len(payload)} missing tracks",lf)
            signal.flush()
        if not np.isfinite(signal).all() or np.min(signal)<0: raise ValueError("training preclip tensor contains nonfinite or negative values")

        per=[]
        for li,(_,r) in enumerate(m.iterrows()):
            x=np.asarray(signal[:,:,li]).ravel(); pos=x[x>0]
            primary=positive_log_fence(x,args.outer_fence_k); q=np.percentile(x,[0,50,90,95,99,99.5,99.9,99.99,100])
            per.append(dict(track_id=int(r["index"]),identifier=r.identifier,assay=r.assay,mark_or_subclass=subclass(r.description),chromatin_class=chromatin_class(r.description),
                source_experiment=r.identifier,processing_group=f"scale={r.scale};pool={r.sum_stat};width=128",n_observations=x.size,n_positive=pos.size,
                positive_fraction=pos.size/x.size,minimum=q[0],median=q[1],p90=q[2],p95=q[3],p99=q[4],p99_5=q[5],p99_9=q[6],p99_99=q[7],maximum=q[8],
                primary_candidate_threshold=primary,candidate_p99_9=float(q[6]),candidate_positive_log_median_plus_6mad=positive_log_mad_fence(x),
                input_path=r.file,scale=float(r.scale),pooling=r.sum_stat))
        pt=pd.DataFrame(per); pt.to_csv(out/"per_track_thresholds.tsv",sep="\t",index=False)

        assay_rows=[]; neighbors=[]; methods=[]; heter=[]
        for assay in ASSAYS:
            idx=np.where(m.assay.to_numpy()==assay)[0]
            if not len(idx): continue
            x=np.asarray(signal[:,:,idx]).ravel(); g=pt[pt.assay.eq(assay)]; raw=float(np.median(g.primary_candidate_threshold)); rounded=round32(raw)
            pooled=positive_log_fence(x,args.outer_fence_k); medq=float(np.median(g.candidate_p99_9)); medmad=float(np.median(g.candidate_positive_log_median_plus_6mad))
            d=diagnostics(x,rounded)
            assay_rows.append(dict(assay=assay,number_of_tracks=len(idx),number_of_training_windows=len(train),bins_per_window=n_bins,
                number_of_training_observations=x.size,raw_estimated_threshold=raw,rounded_threshold=rounded,
                fraction_entering_softclip_region=d["fraction_entering_softclip"],fraction_signal_mass_above_threshold=d["fraction_signal_mass_above"],
                method_used=PRIMARY_METHOD,notes="positive signal; post-scale/post-128bp-pooling; training split only; assay median of track estimates"))
            for method,value in (("primary_track_first_log_outer_fence",raw),("pooled_assay_log_outer_fence",pooled),("track_first_median_p99_9",medq),("track_first_median_log_median_plus_6mad",medmad)):
                methods.append(dict(assay=assay,method=method,raw_threshold=value,rounded_multiple_32=round32(value),ratio_to_primary=value/raw))
            candidates=sorted(set([max(0,rounded-32),rounded,rounded+32]))
            for t in candidates:
                if t==0:
                    dd=diagnostics(x,1e-12); dd["threshold"]=0; note="zero is the adjacent mathematical multiple but would place every positive value in the nonlinear region"
                else: dd=diagnostics(x,t); note="selected" if t==rounded else "neighbor"
                neighbors.append(dict(assay=assay,selected_rounded_threshold=rounded,candidate_threshold=t,note=note,**dd))
            vals=g.primary_candidate_threshold.to_numpy(); heter.append(dict(assay=assay,n_tracks=len(vals),median=np.median(vals),q1=np.quantile(vals,.25),q3=np.quantile(vals,.75),iqr=np.quantile(vals,.75)-np.quantile(vals,.25),
                mean=np.mean(vals),standard_deviation=np.std(vals),coefficient_of_variation=np.std(vals)/np.mean(vals) if np.mean(vals)>0 else np.nan,minimum=np.min(vals),maximum=np.max(vals),fold_range=np.max(vals)/np.min(vals) if np.min(vals)>0 else np.inf))
        ath=pd.DataFrame(assay_rows); ath.to_csv(out/"softclip_thresholds.tsv",sep="\t",index=False)
        pd.DataFrame(neighbors).to_csv(out/"threshold_neighbor_sensitivity.tsv",sep="\t",index=False)
        pd.DataFrame(methods).to_csv(out/"threshold_method_comparison.tsv",sep="\t",index=False)
        pd.DataFrame(heter).to_csv(out/"assay_threshold_heterogeneity.tsv",sep="\t",index=False)
        chip=[]
        cg=pt[pt.assay.eq("CHIP")]
        for col,group_type in (("mark_or_subclass","histone_mark"),("chromatin_class","chromatin_class")):
            for value,g in cg.groupby(col):
                v=g.primary_candidate_threshold.to_numpy(); chip.append(dict(group_type=group_type,group=value,n_tracks=len(v),median=np.median(v),q1=np.quantile(v,.25),q3=np.quantile(v,.75),minimum=np.min(v),maximum=np.max(v)))
        pd.DataFrame(chip).to_csv(out/"chip_subclass_thresholds.tsv",sep="\t",index=False)

        if not args.no_plots:
            rng=np.random.default_rng(42)
            for assay in ath.assay:
                idx=np.where(m.assay.to_numpy()==assay)[0]; x=np.asarray(signal[:,:,idx]).ravel(); positive=x[x>0]
                if len(positive)>2_000_000: positive=rng.choice(positive,2_000_000,replace=False)
                raw=float(ath.loc[ath.assay.eq(assay),"raw_estimated_threshold"].iloc[0]); rounded=int(ath.loc[ath.assay.eq(assay),"rounded_threshold"].iloc[0])
                fig,axs=plt.subplots(1,2,figsize=(10,4)); axs[0].hist(np.log1p(positive),bins=160,color="#4c78a8"); axs[0].axvline(np.log1p(raw),color="#e45756",label="raw estimate"); axs[0].axvline(np.log1p(rounded),color="black",ls="--",label="rounded"); axs[0].set(xlabel="log1p pooled/scaled signal",ylabel="observations",title=f"{assay} positive training distribution"); axs[0].legend(fontsize=8)
                vals=pt.loc[pt.assay.eq(assay),"primary_candidate_threshold"]; axs[1].boxplot(vals,vert=True); axs[1].scatter(np.ones(len(vals))+rng.normal(0,.025,len(vals)),vals,s=12,alpha=.6); axs[1].axhline(raw,color="#e45756"); axs[1].axhline(rounded,color="black",ls="--"); axs[1].set_yscale("log"); axs[1].set(ylabel="track candidate threshold",xticks=[1],xticklabels=[assay],title="Track-first candidates"); fig.tight_layout(); fig.savefig(out/f"{assay.lower()}_threshold_diagnostics.svg"); fig.savefig(out/f"{assay.lower()}_threshold_diagnostics.pdf"); plt.close(fig)
                grid=np.arange(32,max(rounded+96,160)+1,32); fr=[np.mean(x>t) for t in grid]; mass=[x[x>t].sum()/x.sum() for t in grid]
                fig,ax=plt.subplots(figsize=(6,4)); ax.plot(grid,fr,"o-",label="fraction observations"); ax.plot(grid,mass,"s-",label="fraction signal mass"); ax.axvline(rounded,color="black",ls="--",label="selected"); ax.set(xlabel="Candidate threshold",ylabel="Fraction",title=f"{assay} training-tail sensitivity"); ax.legend(); fig.tight_layout(); fig.savefig(out/f"{assay.lower()}_neighbor_sensitivity.svg"); fig.savefig(out/f"{assay.lower()}_neighbor_sensitivity.pdf"); plt.close(fig)

        provenance={"command":sys.argv,"git":git_info(Path(__file__).resolve().parents[2]),"python":sys.version,"packages":{"numpy":np.__version__,"pandas":pd.__version__,"pyBigWig":pyBigWig.__version__,"matplotlib":matplotlib.__version__},
            "primary_method":PRIMARY_METHOD,"parameters":{"outer_fence_k":args.outer_fence_k,"rounding_multiple":32,"workers":args.workers},
            "split":{"training_windows":473,"validation_windows_excluded":46,"test_windows_excluded":46,"training_bins_per_track":473*896,"split_sha256":sha256(args.split_definitions)},
            "inputs":{"track_metadata":{"path":str(Path(args.track_metadata).resolve()),"sha256":sha256(args.track_metadata)},"split_definitions":{"path":str(Path(args.split_definitions).resolve()),"sha256":sha256(args.split_definitions)}},
            "independence":"No model prediction, metric, validation-target, or test-target input is accepted or read."}
        (out/"threshold_selection_provenance.json").write_text(json.dumps(provenance,indent=2)+"\n")
        log("ANALYSIS COMPLETE thresholds="+json.dumps(dict(zip(ath.assay,ath.rounded_threshold.astype(int)))),lf)

if __name__=="__main__": main()
