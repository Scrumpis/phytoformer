#!/usr/bin/env python3
"""Independent, fail-closed audit of the submission Figure 1c source data.

This script only reads production artifacts and writes beneath audit/fig1c.
It deliberately does not import Figure 1 correlation or classification helpers.
"""
from pathlib import Path
import csv, hashlib, json, re
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FIG1 = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v3")
SRC = FIG1 / "source_data"
HUMAN = REPO / "preprocess/targets_human.txt"
PLANT = Path("/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt")
NULL = REPO / "publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy"
PLOTS = HERE / "plots"

def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(8<<20),b""): h.update(b)
    return h.hexdigest()

def assay(desc): return desc.split(":",1)[0].upper()
def plant_mark(desc):
    a=assay(desc)
    if a in {"ATAC","CAGE"}: return a
    if a=="CHIP" and ":" in desc: return desc.split(":",2)[1].strip().replace("H2AZ","H2A.Z")
    return "UNRECOGNIZED"

ACTIVE={"H3K4ME3","H3K36ME3","H3K27AC","H3K9AC","H3K4ME1"}
def plant_current(desc):
    a=assay(desc); u=desc.upper()
    if a=="ATAC": return "Accessibility", "assay == ATAC"
    if a=="CAGE": return "Transcription", "assay == CAGE"
    if any(x in u for x in ("H3K27ME3","H3K9ME2","H3K9ME3")): return "Repressive histone", "legacy repressive substring"
    if any(x in u for x in ("H3K27AC","H3K36ME3","H3K4ME3","H3K9AC","H3K4ME1","H3K79ME2","H2AZ","H2A.Z","H2AFZ")): return "Active histone", "legacy active substring"
    return "Other ChIP", "legacy fallback"
def plant_proposed(desc):
    a=assay(desc); m=plant_mark(desc); u=m.upper()
    if a=="ATAC": return "Accessibility", "exact assay"
    if a=="CAGE": return "Transcription", "exact assay"
    if a!="CHIP": return "Unclassified", "unsupported assay"
    if u in ACTIVE: return "Active-associated histone marks", "exact PTM allow-list"
    if u=="H2A.Z": return "H2A.Z", "exact histone-variant target"
    if u=="H3K27ME3": return "Repressive-associated histone marks", "exact PTM allow-list"
    if u=="H3": return "Total H3 / nucleosome occupancy", "exact total-H3 target"
    return "Unclassified", "no proposed ontology rule"

def strip_tag(x): return re.sub(r"^(?:eGFP-|3xFLAG-)","",x,flags=re.I)
ACTIVE_H={"H3K4ME3","H3K36ME3","H3K27AC","H3K9AC","H3K4ME1","H3K4ME2","H3K79ME1","H3K79ME2","H3K4AC","H3K14AC","H3K18AC","H3K23AC","H3K56AC","H4K5AC","H4K8AC","H4K12AC","H2AK5AC","H2AK9AC","H2BK5AC","H2BK12AC","H2BK15AC","H2BK20AC","H2BK120AC"}
REPRESS_H={"H3K27ME3","H3K9ME3","H3K9ME2","H4K20ME3"}
VARIANTS={"H2AFZ","H2AZ","H2A.Z","H3F3A","MACROH2A1","MACROH2A2"}
ARCH={"CTCF","CTCFL","RAD21","SMC3","STAG1","STAG2","ZNF143"}
POL_PREFIX=("POLR2","RNAPII","TAF","GTF2","TBP","SUPT","MED","PAF1")
RNA_PREFIX=("HNRNP","SRSF","RBFOX","U2AF","SF3","PRPF","RBM","DDX","SNRNP","PTBP","PCBP","TARDBP","FUS","NONO","SFPQ","SYNCRIP","KHSRP")
EPI_PREFIX=("EZH","SUZ12","EED","RNF2","BMI1","HDAC","KDM","KMT","SETD","SMARC","CHD","ARID","DNMT","TET","BRD","EP300","CREBBP","KAT","SIRT","EHMT","SETDB","CBX","MTA","GATAD","RCOR","SIN3","NCOR","ASH","RBBP","PHF","PRDM","EP400")
def human_class(desc):
    a=assay(desc)
    if a in {"DNASE","ATAC"}: return "Accessibility", a+" assay"
    if a=="CAGE": return "Transcription / CAGE", "CAGE assay"
    if a!="CHIP": return "Other / unclassified", "unsupported assay"
    raw=desc.split(":",2)[1].strip(); x=strip_tag(raw); u=x.upper()
    if u in ACTIVE_H: return "Active-associated histone PTM", "exact histone PTM allow-list"
    if u in REPRESS_H: return "Repressive-associated histone PTM", "exact histone PTM allow-list"
    if u in VARIANTS: return "Histone variant", "exact histone-variant allow-list"
    if u in {".","","H3","H4","ACTIVE","ABCAM"}: return "Other / unclassified", "control/non-specific target"
    if u in ARCH or u.startswith("RAD21"): return "Architectural / cohesin", "exact/prefix architectural allow-list"
    if u.startswith(POL_PREFIX): return "RNA polymerase / transcription machinery", "transcription-machinery prefix"
    if u.startswith(RNA_PREFIX): return "RNA-binding / splicing", "RNA-processing prefix"
    if u.startswith(EPI_PREFIX): return "Chromatin remodeler / epigenetic regulator", "chromatin-regulator prefix"
    if re.match(r"^H[234][A-Z0-9.]*?(?:AC|ME[123]|PH)$",u): return "Other / unclassified", "histone PTM outside biological allow-lists"
    return "TF / cofactor", "protein-target default after exclusions"

def write(df,name): df.to_csv(HERE/name,sep="\t",index=False)
def stats(x):
    x=np.asarray(x,float)
    return dict(n=len(x),mean=x.mean(),median=np.median(x),minimum=x.min(),maximum=x.max(),q25=np.quantile(x,.25),q75=np.quantile(x,.75))

def main():
    HERE.mkdir(parents=True,exist_ok=True); PLOTS.mkdir(exist_ok=True)
    p=pd.read_csv(PLANT,sep="\t"); h=pd.read_csv(HUMAN,sep="\t")
    mat=np.load(SRC/"fig1_pearson_matrix.npy")
    pair=pd.read_csv(SRC/"fig1_pairwise_metrics.tsv",sep="\t")
    stored=pd.read_csv(SRC/"fig1_best_matches_by_plant_category.tsv",sep="\t")
    assert sha(PLANT)=="90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d"
    assert len(h)==5313 and len(p)==176 and mat.shape==(len(h),len(p))
    assert len(pair)==mat.size and pair[["pred_idx","targ_idx"]].duplicated().sum()==0
    assert pair.pred_idx.nunique()==len(h) and pair.targ_idx.nunique()==len(p)
    assert np.isfinite(pair.pearson).all() and np.isfinite(mat).all()
    expect_i=np.repeat(np.arange(len(h)),len(p)); expect_j=np.tile(np.arange(len(p)),len(h))
    assert np.array_equal(pair.pred_idx.to_numpy(),expect_i) and np.array_equal(pair.targ_idx.to_numpy(),expect_j)
    # Decimal TSV serialization is allowed one last-place parse difference.
    assert np.allclose(pair.pearson.to_numpy(),mat.ravel(),rtol=0,atol=5e-16)
    win=mat.argmax(0); vals=mat[win,np.arange(len(p))]
    assert len(stored)==176 and stored.plant_target_index.nunique()==176
    assert np.array_equal(stored.human_pred_index.to_numpy(),win)
    assert np.allclose(stored.best_pearson.to_numpy(),vals,rtol=0,atol=5e-16)

    pa=[]
    for _,r in p.iterrows():
        cur,cr=plant_current(r.description); prop,pr=plant_proposed(r.description)
        include=prop not in {"Total H3 / nucleosome occupancy","Unclassified"}
        pa.append(dict(index=int(r["index"]),identifier=r.identifier,raw_description=r.description,
          assay_technology=assay(r.description),parsed_target_mark=plant_mark(r.description),
          current_biological_category=cur,proposed_biological_category=prop,
          included_in_fig1c=bool(cur!="Other ChIP"),exclusion_reason="" if cur!="Other ChIP" else "production plot filters Other ChIP",
          parser_rule_responsible=f"current: {cr}; proposed: {pr}",notes="proposed main comparison: included" if include else "proposed main comparison: excluded"))
    pa=pd.DataFrame(pa); write(pa,"plant_track_category_audit.tsv")
    unknown=pa[pa.proposed_biological_category=="Unclassified"]
    assert unknown.empty, unknown.to_string()

    ha=[]
    for _,r in h.iterrows():
        a=assay(r.description); target=r.description.split(":",2)[1].strip() if a=="CHIP" else a
        cat,rule=human_class(r.description)
        ha.append(dict(index=int(r["index"]),identifier=r.identifier,raw_description=r.description,
          assay_technology=a,parsed_target=target,biological_category=cat,parser_rule=rule,
          notes="reviewed conservative ontology; non-histone proteins never inferred as histone PTMs"))
    ha=pd.DataFrame(ha); write(ha,"human_track_category_audit.tsv")

    rows=[]
    for j in range(len(p)):
        pr=pa.iloc[j]; hr=ha.iloc[win[j]]
        rows.append(dict(plant_identifier=pr.identifier,plant_description=pr.raw_description,
          plant_mark=pr.parsed_target_mark,plant_category=pr.proposed_biological_category,
          human_identifier=hr.identifier,human_description=hr.raw_description,human_target=hr.parsed_target,
          human_category=hr.biological_category,pearson_r=vals[j],rank=1,plant_target_index=j,human_pred_index=int(win[j])))
    allw=pd.DataFrame(rows); write(allw,"best_match_winners_all_176.tsv")
    eligible=allw[allw.plant_category!="Total H3 / nucleosome occupancy"].copy()
    assert len(eligible)==175
    write(eligible,"best_match_winners.tsv")

    ct=eligible.groupby(["human_category","plant_category"]).size().rename("winner_count").reset_index()
    recip=eligible.groupby("plant_category").size().rename("recipient_count")
    ct=ct.merge(recip,on="plant_category"); ct["percentage_within_plant_category"]=100*ct.winner_count/ct.recipient_count
    write(ct,"best_match_donor_recipient_crosstab.tsv")
    avail=ha.biological_category.value_counts().rename_axis("human_category").reset_index(name="available_outputs")
    avail["available_fraction"]=avail.available_outputs/len(ha)
    enrich=ct.merge(avail,on="human_category"); enrich["winner_fraction"]=enrich.winner_count/enrich.recipient_count
    enrich["enrichment_vs_availability"]=enrich.winner_fraction/enrich.available_fraction
    write(enrich,"human_category_winner_enrichment.tsv")

    mapping={"Accessibility":"Accessibility","Active-associated histone marks":"Active-associated histone PTM",
      "H2A.Z":"Histone variant","Repressive-associated histone marks":"Repressive-associated histone PTM",
      "Transcription":"Transcription / CAGE"}
    same=[]
    hcats=ha.biological_category.to_numpy()
    for j,r in eligible.iterrows():
        pc=r.plant_category; hc=mapping[pc]; ids=np.flatnonzero(hcats==hc); k=ids[np.argmax(mat[ids,int(r.plant_target_index)])]
        same.append({**r.to_dict(),"same_class_human_category":hc,"same_class_human_identifier":h.iloc[k].identifier,
          "best_same_class_r":mat[k,int(r.plant_target_index)],"delta_r":r.pearson_r-mat[k,int(r.plant_target_index)]})
    same=pd.DataFrame(same); write(same,"same_class_vs_best_overall.tsv")
    ss=same.groupby("plant_category").agg(n=("delta_r","size"),median_best_overall_r=("pearson_r","median"),median_best_same_class_r=("best_same_class_r","median"),median_delta_r=("delta_r","median"),same_class_is_overall_winner=("delta_r",lambda x:int(np.isclose(x,0,atol=1e-15).sum()))).reset_index()
    write(ss,"same_class_vs_best_overall_summary.tsv")

    tk=[]
    elig_targets=eligible.plant_target_index.astype(int).to_numpy()
    for k in (1,5,10,25):
        for j in elig_targets:
            ids=np.argpartition(mat[:,j],-k)[-k:]
            for cat,n in pd.Series(hcats[ids]).value_counts().items():
                tk.append(dict(k=k,plant_category=pa.iloc[j].proposed_biological_category,human_category=cat,count=int(n)))
    tk=pd.DataFrame(tk).groupby(["k","plant_category","human_category"],as_index=False)["count"].sum()
    den=eligible.groupby("plant_category").size(); tk["top_k_slots"]=tk.apply(lambda x:int(den[x.plant_category])*int(x.k),axis=1)
    tk["proportion"]=tk["count"]/tk.top_k_slots; tk=tk.merge(avail,on="human_category"); tk["enrichment_vs_availability"]=tk.proportion/tk.available_fraction
    write(tk,"topk_donor_category_composition.tsv")

    assert NULL.exists(), f"Missing empirical null: {NULL}"
    null=np.load(NULL,mmap_mode="r"); assert null.shape==mat.shape and np.isfinite(null).all()
    nm=null.max(0); ns=[]
    for cat,sub in allw.groupby("plant_category"):
        ids=sub.plant_target_index.astype(int).to_numpy();
        ns.append({"plant_category":cat,**{"observed_"+k:v for k,v in stats(vals[ids]).items()},**{"null_"+k:v for k,v in stats(nm[ids]).items()},"fraction_observed_gt_paired_null":float(np.mean(vals[ids]>nm[ids]))})
    ns.append({"plant_category":"All 176",**{"observed_"+k:v for k,v in stats(vals).items()},**{"null_"+k:v for k,v in stats(nm).items()},"fraction_observed_gt_paired_null":float(np.mean(vals>nm))})
    write(pd.DataFrame(ns),"max_selected_empirical_null_summary.tsv")
    pd.DataFrame({"plant_target_index":range(176),"plant_identifier":p.identifier,"plant_category":pa.proposed_biological_category,"observed_max_r":vals,"null_max_r":nm,"observed_minus_null":vals-nm}).to_csv(HERE/"max_selected_empirical_null_per_target.tsv",sep="\t",index=False)

    marks=pa.groupby(["assay_technology","parsed_target_mark","current_biological_category","proposed_biological_category"]).size().rename("n").reset_index()
    write(marks,"plant_mark_frequency.tsv")
    exact=allw.groupby(["plant_mark","plant_category"]).pearson_r.agg(["count","mean","median","min","max"]).reset_index(); write(exact,"exact_mark_best_match_summary.tsv")
    write(ha[ha.biological_category=="Other / unclassified"],"human_other_unclassified.tsv")

    # Audit-only graphics.
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    order=eligible.groupby("plant_category").pearson_r.median().sort_values(ascending=False).index.tolist()
    fig,ax=plt.subplots(figsize=(8,4.5)); data=[eligible.loc[eligible.plant_category==x,"pearson_r"] for x in order]
    for i,(lab,d) in enumerate(zip(order,data),1):
        if len(d)>=4: ax.violinplot(d,positions=[i],widths=.75,showextrema=False)
        rng=np.random.default_rng(i); ax.scatter(i+rng.uniform(-.11,.11,len(d)),d,s=8,alpha=.75)
        ax.hlines(np.median(d),i-.18,i+.18,color="black",lw=1.2)
    ax.axhline(0,color=".5",lw=.7); ax.set_xticks(range(1,len(order)+1),[f"{x}\n(n={len(d)})" for x,d in zip(order,data)],rotation=25,ha="right"); ax.set_ylabel("Pearson r"); ax.set_title("Audit candidate A: recipient classes (total H3 excluded)"); fig.tight_layout()
    for ext in ("png","pdf","svg"): fig.savefig(PLOTS/f"candidate_A_recipient_classes.{ext}",dpi=300)
    plt.close(fig)
    for val,name,title in [("percentage_within_plant_category","raw_proportions","Winner percentage"),("enrichment_vs_availability","normalized_enrichment","Winner enrichment / availability")]:
        tab=(ct if val in ct else enrich).pivot(index="human_category",columns="plant_category",values=val).fillna(0)
        fig,ax=plt.subplots(figsize=(9,5)); im=ax.imshow(tab,aspect="auto",cmap="viridis"); ax.set_xticks(range(tab.shape[1]),tab.columns,rotation=30,ha="right"); ax.set_yticks(range(tab.shape[0]),tab.index); fig.colorbar(im,ax=ax,label=title); ax.set_title("Audit candidate B: "+title); fig.tight_layout();
        for ext in ("png","pdf","svg"): fig.savefig(PLOTS/f"candidate_B_{name}.{ext}",dpi=300)
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4.5)); mo=exact.sort_values("median",ascending=False).plant_mark.tolist(); md=[allw.loc[allw.plant_mark==x,"pearson_r"] for x in mo]; ax.boxplot(md,labels=[f"{x}\n(n={len(d)})" for x,d in zip(mo,md)],showfliers=False); ax.set_ylabel("Best-match Pearson r"); ax.set_title("Audit candidate C: exact recipient marks"); ax.tick_params(axis="x",rotation=35); fig.tight_layout()
    for ext in ("png","pdf","svg"): fig.savefig(PLOTS/f"candidate_C_exact_marks.{ext}",dpi=300)
    plt.close(fig)

    out={"figure1_root":str(FIG1),"manifest":str(PLANT),"manifest_sha256":sha(PLANT),"matrix_sha256":sha(SRC/"fig1_pearson_matrix.npy"),"pairwise_sha256":sha(SRC/"fig1_pairwise_metrics.tsv"),"null_path":str(NULL),"null_sha256":sha(NULL),"dimensions":{"human":len(h),"plant":len(p),"pairs":len(pair)},"assertions":"PASS"}
    (HERE/"audit_manifest.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))

if __name__=="__main__": main()
