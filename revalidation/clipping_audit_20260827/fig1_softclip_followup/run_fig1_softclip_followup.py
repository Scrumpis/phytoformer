#!/usr/bin/env python3
"""Figure 1 evaluation-target sensitivity to Basenji soft clipping."""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re, sys, time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ACTIVE_MARKS=("H3K27AC","H3K36ME3","H3K4ME3","H3K9AC","H3K4ME1","H3K79ME2","H2AZ","H2A.Z","H2AFZ")
REPRESSIVE_MARKS=("H3K27ME3","H3K9ME2","H3K9ME3")
CATEGORY_ORDER=("Accessibility","Active histone","Repressive histone","Transcription","Other ChIP")
CONDITIONS=("canonical_hard","soft_same_threshold","soft_half_threshold","soft_double_threshold","no_clipping")

def sha256(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        while b:=f.read(16<<20): h.update(b)
    return h.hexdigest()

def log(msg,fh):
    s=f"[{time.strftime('%Y-%m-%d %H:%M:%S %z')}] {msg}"; print(s,flush=True); print(s,file=fh,flush=True)

def category(desc):
    t=desc.upper(); assay=t.split(":",1)[0]
    if assay=="ATAC": return "Accessibility"
    if assay=="CAGE": return "Transcription"
    if assay!="CHIP": raise ValueError(desc)
    if any(x in t for x in REPRESSIVE_MARKS): return "Repressive histone"
    if any(x in t for x in ACTIVE_MARKS): return "Active histone"
    return "Other ChIP"

def histone_mark(desc):
    if not desc.upper().startswith("CHIP:"): return "NA"
    aliases=["H3K27ME3","H3K4ME3","H3K36ME3","H3K27AC","H3K9AC","H3K9ME2","H3K9ME3","H3K4ME1","H3K79ME2","H2A.Z","H2AZ","H2AFZ"]
    u=desc.upper()
    for x in aliases:
        if x in u: return "H2AZ" if x in ("H2A.Z","H2AFZ") else x
    return "Other ChIP"

def centered_unit(x):
    x=np.asarray(x,dtype=np.float64)
    if x.ndim!=2 or not np.isfinite(x).all(): raise ValueError("nonfinite or nonmatrix correlation input")
    x=x-x.mean(0,keepdims=True); norms=np.sqrt(np.einsum("ij,ij->j",x,x)); valid=norms>0
    x[:,valid]/=norms[valid]; x[:,~valid]=0
    return x,valid

def correlation_matrix(pred,targ,block=128):
    if pred.shape[0]!=targ.shape[0]: raise ValueError("length mismatch")
    tn,tv=centered_unit(targ); out=np.full((pred.shape[1],targ.shape[1]),np.nan,dtype=np.float64)
    for s in range(0,pred.shape[1],block):
        pn,pv=centered_unit(pred[:,s:s+block]); v=pn.T@tn; v[~pv,:]=np.nan; v[:,~tv]=np.nan
        out[s:s+block]=np.clip(v,-1,1)
    return out

def soft_clip(x,t):
    y=x.astype(np.float32,copy=True); m=y>t; y[m]=t-1+np.sqrt(y[m]-t+1)
    y=np.clip(y,np.finfo(np.float16).min,np.finfo(np.float16).max).astype(np.float16)
    extreme=np.percentile(y,99.99999)
    return np.clip(y,-extreme,extreme).astype(np.float32)

def no_clip(x):
    y=np.clip(x,np.finfo(np.float16).min,np.finfo(np.float16).max).astype(np.float16)
    extreme=np.percentile(y,99.99999)
    return np.clip(y,-extreme,extreme).astype(np.float32)

def summary(a):
    return dict(mean=float(np.mean(a)),median=float(np.median(a)),standard_deviation=float(np.std(a)),
                p5=float(np.percentile(a,5)),p25=float(np.percentile(a,25)),p75=float(np.percentile(a,75)),
                p95=float(np.percentile(a,95)),minimum=float(np.min(a)),maximum=float(np.max(a)),n=int(a.size))

def margin_assoc(margin,changed):
    changed=np.asarray(changed,bool); tiny=margin<=.005; q25=margin<=np.quantile(margin,.25); q75=margin>=np.quantile(margin,.75)
    return dict(changed_count=int(changed.sum()),changed_fraction=float(changed.mean()),
        changed_with_tiny_margin_count=int(np.sum(changed&tiny)),changed_with_tiny_margin_fraction=float(np.mean(tiny[changed])) if changed.any() else np.nan,
        median_margin_changed=float(np.median(margin[changed])) if changed.any() else np.nan,
        median_margin_stable=float(np.median(margin[~changed])) if (~changed).any() else np.nan,
        change_fraction_bottom_margin_quartile=float(np.mean(changed[q25])),change_fraction_top_margin_quartile=float(np.mean(changed[q75])),
        point_biserial_margin_vs_change=float(stats.pointbiserialr(changed.astype(int),margin).statistic) if changed.any() and (~changed).any() else np.nan)

def z(v):
    s=np.std(v); return (v-np.mean(v))/s if s else np.zeros_like(v)

def main():
    ap=argparse.ArgumentParser()
    for a in ("predictions","canonical-targets","preclip-targets","canonical-matrix","plant-metadata","human-metadata","sequences-bed","severity","outdir"):
        ap.add_argument("--"+a,required=True)
    args=ap.parse_args(); out=Path(args.outdir); out.mkdir(parents=True,exist_ok=True)
    with open(out/"fig1_softclip_audit.log","a") as lf:
        log("ANALYSIS START command="+" ".join(sys.argv),lf)
        pred=np.load(args.predictions,mmap_mode="r"); hard=np.load(args.canonical_targets,mmap_mode="r")
        raw=np.load(args.preclip_targets,mmap_mode="r"); canonical=np.load(args.canonical_matrix)
        plants=pd.read_csv(args.plant_metadata,sep="\t"); humans=pd.read_csv(args.human_metadata,sep="\t")
        severity=pd.read_csv(args.severity,sep="\t").sort_values("track_id")
        windows=pd.read_csv(args.sequences_bed,sep="\t",header=None,names=["chrom","start","end","split"])
        test_windows=windows[windows.split.eq("test")].reset_index(drop=True)
        if pred.shape!=(46,896,5313) or hard.shape!=raw.shape or hard.shape!=(46,896,176) or canonical.shape!=(5313,176): raise ValueError("shape contract failed")
        if len(plants)!=176 or len(humans)!=5313 or len(test_windows)!=46: raise ValueError("metadata contract failed")
        if not all(np.isfinite(x).all() for x in (pred,hard,raw,canonical)): raise ValueError("nonfinite canonical input")
        plants["assay"]=plants.description.str.split(":",n=1).str[0].str.upper(); plants["category"]=plants.description.map(category); plants["histone_mark"]=plants.description.map(histone_mark)
        counts=plants.category.value_counts().to_dict()
        if counts!={"Active histone":67,"Accessibility":64,"Repressive histone":42,"Transcription":3}: raise ValueError(f"category mismatch {counts}")

        # Exact evaluator reproduction precedes alternatives.
        recalculated=correlation_matrix(pred.reshape(-1,5313),hard.reshape(-1,176))
        discrepancy=float(np.max(np.abs(recalculated-canonical)))
        if discrepancy>2e-14 or not np.array_equal(np.argmax(recalculated,axis=0),np.argmax(canonical,axis=0)): raise ValueError(f"canonical matrix discrepancy {discrepancy}")
        log(f"CANONICAL REPRODUCTION PASS max_abs_matrix_difference={discrepancy:.3g}; all 176 argmax identities exact",lf)

        arrays={"canonical_hard":hard}
        for name,factor in (("soft_same_threshold",1),("soft_half_threshold",.5),("soft_double_threshold",2)):
            a=np.empty_like(hard)
            for ti,row in plants.iterrows(): a[:,:,ti]=soft_clip(raw[:,:,ti],float(row["clip"])*factor)
            arrays[name]=a
        nc=np.empty_like(hard)
        for ti in range(176): nc[:,:,ti]=no_clip(raw[:,:,ti])
        arrays["no_clipping"]=nc

        matrices={"canonical_hard":canonical}; tops={}; rows=[]; cond_rows=[]
        for name in CONDITIONS:
            if name!="canonical_hard": matrices[name]=correlation_matrix(pred.reshape(-1,5313),arrays[name].reshape(-1,176))
            m=matrices[name]; order=np.argsort(-m,axis=0,kind="stable")[:3].T; tops[name]=order
            best=m[order[:,0],np.arange(176)]
            ar=summary(m.ravel()); br=summary(best)
            cond_rows.append({"condition":name,**{"all_pairs_"+k:v for k,v in ar.items()},**{"best_match_"+k:v for k,v in br.items()}})
            for ti,p in plants.iterrows():
                rows.append(dict(track_id=ti,plant_identifier=p.identifier,plant_description=p.description,assay=p.assay,category=p.category,histone_mark=p.histone_mark,
                    condition=name,best_human_index=int(order[ti,0]),best_human_identifier=humans.iloc[order[ti,0]].identifier,
                    best_human_description=humans.iloc[order[ti,0]].description,best_match_r=best[ti],
                    top3_human_indices=",".join(map(str,order[ti])),top3_human_identifiers=",".join(humans.iloc[order[ti]].identifier.astype(str)),
                    fraction_canonically_clipped=float(severity.iloc[ti].fraction_above_threshold)))
            log(f"condition complete {name}: best mean={best.mean():.10f} median={np.median(best):.10f}",lf)
        long=pd.DataFrame(rows); wide=plants[["index","identifier","description","assay","category","histone_mark"]].rename(columns={"index":"track_id","identifier":"plant_identifier","description":"plant_description"})
        canon_top=tops["canonical_hard"]; canon_best=canonical[canon_top[:,0],np.arange(176)]; canon_second=canonical[canon_top[:,1],np.arange(176)]; margins=canon_best-canon_second
        wide["fraction_canonically_clipped"]=severity.fraction_above_threshold.to_numpy(); wide["canonical_margin_best_minus_second"]=margins
        wide["canonical_best_human_identifier"]=humans.iloc[canon_top[:,0]].identifier.to_numpy(); wide["canonical_best_r"]=canon_best
        for name in CONDITIONS[1:]:
            g=long[long.condition.eq(name)].sort_values("track_id"); alt=tops[name]
            wide[f"{name}_best_human_identifier"]=g.best_human_identifier.to_numpy(); wide[f"{name}_best_r"]=g.best_match_r.to_numpy()
            wide[f"{name}_delta_r_soft_minus_hard"]=g.best_match_r.to_numpy()-canon_best
            wide[f"{name}_rank1_identity_changed"]=alt[:,0]!=canon_top[:,0]
            wide[f"{name}_same_top3_set"]=np.array([set(a)==set(b) for a,b in zip(alt,canon_top)])
            wide[f"{name}_top3_has_any_canonical_candidate"]=np.array([bool(set(a)&set(b)) for a,b in zip(alt,canon_top)])
            wide[f"{name}_top3_human_identifiers"]=[",".join(humans.iloc[a].identifier.astype(str)) for a in alt]
        wide.to_csv(out/"fig1_softclip_per_track.tsv",sep="\t",index=False)
        pd.DataFrame(cond_rows).to_csv(out/"fig1_softclip_conditions.tsv",sep="\t",index=False)

        # Stability overall, by assay/category, and histone mark where n>=2.
        stab=[]
        group_defs=[("overall","all",np.arange(176))]
        for col,gtype in (("assay","assay"),("category","biological_category"),("histone_mark","histone_mark")):
            for value,idx in plants.groupby(col).groups.items():
                idx=np.asarray(list(idx));
                if gtype!="histone_mark" or (value!="NA" and len(idx)>=2): group_defs.append((gtype,value,idx))
        for name in CONDITIONS[1:]:
            alt=tops[name]; changed=alt[:,0]!=canon_top[:,0]; assoc=margin_assoc(margins,changed)
            for gt,gv,idx in group_defs:
                same1=alt[idx,0]==canon_top[idx,0]
                same3=np.array([set(alt[i])==set(canon_top[i]) for i in idx])
                any3=np.array([bool(set(alt[i])&set(canon_top[i])) for i in idx])
                stab.append(dict(condition=name,group_type=gt,group=gv,n_tracks=len(idx),rank1_retained_count=int(same1.sum()),rank1_retained_fraction=float(same1.mean()),
                    same_top3_set_count=int(same3.sum()),same_top3_set_fraction=float(same3.mean()),any_canonical_top3_retained_count=int(any3.sum()),any_canonical_top3_retained_fraction=float(any3.mean()),
                    **(assoc if gt=="overall" else {})))
        pd.DataFrame(stab).to_csv(out/"fig1_softclip_identity_stability.tsv",sep="\t",index=False)

        # Category summaries and ranks (descending mean, stable alphabetical tie break).
        cats=[]
        for name in CONDITIONS:
            m=matrices[name]; best=np.max(m,axis=0)
            tmp=[]
            for cat in CATEGORY_ORDER:
                idx=np.where(plants.category.eq(cat))[0]
                if len(idx): tmp.append((cat,len(idx),float(best[idx].mean()),float(np.median(best[idx]))))
            rank={cat:i+1 for i,(cat,*_) in enumerate(sorted(tmp,key=lambda x:(-x[2],x[0])))}
            for cat,n,mean,median in tmp: cats.append(dict(condition=name,category=cat,n_tracks=n,mean_best_r=mean,median_best_r=median,rank_by_mean=rank[cat]))
        pd.DataFrame(cats).to_csv(out/"fig1_softclip_category_stability.tsv",sep="\t",index=False)

        # Hard-vs-primary-soft deltas and requested associations.
        softbest=np.max(matrices["soft_same_threshold"],axis=0); delta=softbest-canon_best; changed=tops["soft_same_threshold"][:,0]!=canon_top[:,0]
        assoc={"delta_summary":summary(delta),"fraction_clipped_vs_delta_spearman":float(stats.spearmanr(wide.fraction_canonically_clipped,delta).statistic),
               "fraction_clipped_vs_identity_change_point_biserial":float(stats.pointbiserialr(changed.astype(int),wide.fraction_canonically_clipped).statistic),
               "margin_identity_association":margin_assoc(margins,changed)}
        (out/"fig1_softclip_associations.json").write_text(json.dumps(assoc,indent=2,allow_nan=False)+"\n")

        # Deterministic representative selections.
        same=~changed; high_cut=np.quantile(canon_best,.75); substantial=wide.fraction_canonically_clipped.to_numpy()>=.1
        choices=[]; used=set()
        def pick(label,candidates,score):
            cand=[i for i in candidates if i not in used]
            if not cand: cand=list(candidates)
            i=max(cand,key=score); used.add(i); choices.append((label,i))
        pick("high_correlation_stable",np.where(same&(canon_best>=high_cut))[0],lambda i:canon_best[i])
        pick("high_correlation_identity_changed",np.where(changed&(canon_best>=high_cut))[0],lambda i:canon_best[i])
        pick("substantially_clipped_atac",np.where(plants.assay.eq("ATAC")&substantial)[0],lambda i:wide.fraction_canonically_clipped.iloc[i])
        pick("little_clipped_chip",np.where(plants.assay.eq("CHIP")&(wide.fraction_canonically_clipped.to_numpy()<=.001))[0],lambda i:canon_best[i])
        # Location alignment proxy: Spearman between canonical-best prediction and raw target.
        raw_rank=[]
        for i in range(176): raw_rank.append(stats.spearmanr(pred[:,:,canon_top[i,0]].ravel(),raw[:,:,i].ravel()).statistic)
        eligible=np.where((np.abs(delta)>=np.quantile(np.abs(delta),.75))&np.isfinite(raw_rank))[0]
        pick("large_pearson_change_good_rank_alignment",eligible,lambda i:raw_rank[i])
        ex=[]
        for label,ti in choices:
            pi=int(canon_top[ti,0]); candidates=[]
            for wi0 in range(46):
                for s0 in range(0,896-128+1,32):
                    e0=s0+128; p0=pred[wi0,s0:e0,pi]; r0=raw[wi0,s0:e0,ti]; h0=hard[wi0,s0:e0,ti]; q0=arrays["soft_same_threshold"][wi0,s0:e0,ti]
                    if min(np.std(p0),np.std(r0),np.std(h0),np.std(q0))==0: continue
                    prh=stats.pearsonr(p0,h0).statistic; prs=stats.pearsonr(p0,q0).statistic; spr=stats.spearmanr(p0,r0).statistic
                    clipped=int(np.sum(r0>float(plants.iloc[ti]["clip"])))
                    if label=="substantially_clipped_atac": score=(clipped,prs)
                    elif label=="large_pearson_change_good_rank_alignment": score=(spr,prs)
                    elif label=="high_correlation_identity_changed": score=(prs,prh)
                    else: score=(prh,prs)
                    candidates.append((score,wi0,s0))
            if not candidates: raise ValueError(f"No nonconstant representative segment for track {ti}")
            _,wi,s=max(candidates,key=lambda x:x[0]); e=s+128
            rv=raw[wi,s:e,ti]; hv=hard[wi,s:e,ti]; sv=arrays["soft_same_threshold"][wi,s:e,ti]; pv=pred[wi,s:e,pi]
            chrom,start,end,_=test_windows.iloc[wi]; bp0=int(start)+s*128
            ex.append(dict(example_role=label,track_id=ti,plant_identifier=plants.iloc[ti].identifier,assay=plants.iloc[ti].assay,category=plants.iloc[ti].category,
                fraction_canonically_clipped=wide.fraction_canonically_clipped.iloc[ti],canonical_human_identifier=humans.iloc[pi].identifier,
                canonical_best_r=canon_best[ti],soft_best_human_identifier=humans.iloc[tops["soft_same_threshold"][ti,0]].identifier,soft_best_r=softbest[ti],delta_best_r=delta[ti],identity_changed=changed[ti],
                canonical_margin=margins[ti],raw_target_max=float(rv.max()),hard_target_max=float(hv.max()),soft_target_max=float(sv.max()),prediction_max=float(pv.max()),
                pearson_prediction_raw=float(stats.pearsonr(pv,rv).statistic),pearson_prediction_hard=float(stats.pearsonr(pv,hv).statistic),pearson_prediction_soft=float(stats.pearsonr(pv,sv).statistic),
                spearman_prediction_raw=float(stats.spearmanr(pv,rv).statistic),hard_plateau_bins=int(np.sum(hv==float(plants.iloc[ti]["clip"]))),
                test_window_index=wi,chromosome=chrom,plot_start_bp=bp0,plot_end_bp=bp0+128*128))
            x=np.arange(s,e)*128+int(start)
            fig,axs=plt.subplots(2,1,figsize=(9,5),sharex=True,gridspec_kw={"height_ratios":[2,1]})
            axs[0].plot(x,rv,label="raw/unclipped",lw=1); axs[0].plot(x,hv,label="canonical hard",lw=1); axs[0].plot(x,sv,label="soft same threshold",lw=1)
            axs[0].set_ylabel("Plant target"); axs[0].set_yscale("symlog",linthresh=1); axs[0].legend(fontsize=8)
            axs[1].plot(x,z(pv),label="human prediction z",lw=1); axs[1].plot(x,z(rv),label="raw target z",lw=1,alpha=.8); axs[1].plot(x,z(sv),label="soft target z",lw=1,alpha=.8)
            axs[1].set(ylabel="Standardized",xlabel=f"{chrom} coordinate (bp)"); axs[1].legend(fontsize=8,ncol=3)
            fig.suptitle(f"{label}: {plants.iloc[ti].identifier} vs {humans.iloc[pi].identifier}",fontsize=10); fig.tight_layout()
            safe=re.sub(r"[^A-Za-z0-9_.-]+","_",label); fig.savefig(out/f"representative_{safe}.svg"); fig.savefig(out/f"representative_{safe}.pdf"); plt.close(fig)
        pd.DataFrame(ex).to_csv(out/"fig1_softclip_representative_examples.tsv",sep="\t",index=False)

        inputs=[args.predictions,args.canonical_targets,args.preclip_targets,args.canonical_matrix,args.plant_metadata,args.human_metadata,args.sequences_bed,args.severity]
        pd.DataFrame([dict(path=p,size_bytes=Path(p).stat().st_size,sha256=sha256(p)) for p in inputs]).to_csv(out/"input_provenance.tsv",sep="\t",index=False)
        log("ANALYSIS COMPLETE; no inference or retraining performed",lf)

if __name__=="__main__": main()
