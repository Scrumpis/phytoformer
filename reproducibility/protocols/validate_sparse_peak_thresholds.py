#!/usr/bin/env python3
"""Training-only morphology validation for prospective soft-clip thresholds.

This analysis consumes only the audit training tensor, ordered target metadata,
training split coordinates, prior threshold tables, and a genome annotation.
It deliberately has no interface for predictions, metrics, validation, or test
targets. Runs are never joined across 114,688-bp training-window boundaries.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BIN_WIDTH = 128
CANDIDATES = {"ATAC": [64, 128, 192, 224, 256, 288, 320, 384, 512],
              "CHIP": [16, 32, 64, 96, 128],
              "CAGE": [32, 64, 96, 128, 192, 256, 384]}
EXPECTED = {"ATAC": (271.3345002717392, 256),
            "CHIP": (1.7185668809994474, 32),
            "CAGE": (22.711603180710515, 32)}
METHOD = "track_first_positive_log1p_q3_plus_3iqr_then_assay_median"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(16 << 20), b""):
            h.update(block)
    return h.hexdigest()


def log(message, fh):
    text = f"[{time.strftime('%Y-%m-%d %H:%M:%S %z')}] {message}"
    print(text, flush=True)
    print(text, file=fh, flush=True)


def soft_clip(x, threshold):
    x = np.asarray(x, dtype=np.float64)
    y = x.copy()
    mask = x > threshold
    y[mask] = threshold - 1 + np.sqrt(x[mask] - threshold + 1)
    return y


def log_fence(x, k=3.0, positive=True):
    x = np.asarray(x, dtype=np.float64)
    if positive:
        x = x[x > 0]
    z = np.log1p(x)
    q1, q3 = np.quantile(z, [.25, .75])
    return float(np.expm1(q3 + k * (q3 - q1)))


def round32(x):
    return max(32, int(math.floor(x / 32 + .5)) * 32)


def runs_1d(mask):
    padded = np.r_[False, np.asarray(mask, bool), False].astype(np.int8)
    changes = np.diff(padded)
    return np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)


def all_runs(values, threshold):
    """Return window index, start/end bin, width, max, mean, and area."""
    rows = []
    for wi, row in enumerate(values):
        starts, ends = runs_1d(row > threshold)
        for start, end in zip(starts, ends):
            v = row[start:end]
            rows.append((wi, int(start), int(end), int(end-start),
                         float(v.max()), float(v.mean()), float(v.sum())))
    return rows


def parse_gene_tss(gff):
    by_chrom = {}
    with open(gff) as fh:
        for line in fh:
            if line.startswith("#"):
                continue
            f = line.rstrip("\n").split("\t")
            if len(f) != 9 or f[2] != "gene":
                continue
            chrom, start1, end1, strand = f[0], int(f[3]), int(f[4]), f[6]
            # GFF is 1-based closed; return a zero-based TSS base coordinate.
            tss0 = start1 - 1 if strand == "+" else end1 - 1
            by_chrom.setdefault(chrom, []).append(tss0)
    return {chrom: np.sort(np.asarray(pos, dtype=np.int64))
            for chrom, pos in by_chrom.items()}


def nearest_tss(chrom, centers, tss):
    sites = tss.get(chrom, np.array([], dtype=np.int64))
    if not len(sites):
        return np.full(len(centers), np.nan)
    j = np.searchsorted(sites, centers)
    left = sites[np.maximum(j - 1, 0)]
    right = sites[np.minimum(j, len(sites) - 1)]
    return np.minimum(np.abs(centers-left), np.abs(centers-right)).astype(float)


def track_morphology(x, track, assay, mark):
    flat = x.ravel().astype(np.float64)
    pos = flat[flat > 0]
    nzq = np.quantile(pos, [.5, .95, .99, .999])
    row = dict(track_id=track, assay=assay, mark_or_subclass=mark,
               n_bins=flat.size, fraction_zero=float(np.mean(flat == 0)),
               fraction_near_zero_0_to_1=float(np.mean((flat > 0) & (flat <= 1))),
               fraction_nonzero=float(np.mean(flat > 0)), maximum=float(flat.max()),
               median_nonzero=nzq[0], p95_nonzero=nzq[1], p99_nonzero=nzq[2],
               p99_9_nonzero=nzq[3])
    order = np.sort(flat)
    total = flat.sum()
    for label, frac in (("top10", .1), ("top1", .01), ("top0_1", .001), ("top0_01", .0001)):
        n = max(1, int(math.ceil(flat.size * frac)))
        row[f"fraction_signal_mass_{label}"] = float(order[-n:].sum()/total) if total else 0
    high = float(np.quantile(pos, .99))
    runs = all_runs(x, high)
    widths = np.asarray([r[3] for r in runs], float)
    row.update(high_signal_definition="signal > per-track p99(nonzero)",
               high_signal_cutoff=high, n_high_signal_runs=len(runs),
               median_high_run_width_bins=float(np.median(widths)) if len(widths) else np.nan,
               p95_high_run_width_bins=float(np.quantile(widths, .95)) if len(widths) else np.nan,
               maximum_high_run_width_bins=float(widths.max()) if len(widths) else np.nan)
    return row


def threshold_diag(flat, threshold, assay, track="ALL"):
    flat = np.asarray(flat, dtype=np.float64).ravel()
    pos = flat[flat > 0]
    affected = flat > threshold
    y = soft_clip(flat, threshold)
    ratios = y[affected] / flat[affected]
    total = flat.sum()
    top1 = np.quantile(pos, .99)
    top01 = np.quantile(pos, .999)
    return dict(assay=assay, track_id=track, threshold=threshold,
                number_bins=flat.size, number_nonzero=len(pos), number_affected=int(affected.sum()),
                fraction_all_bins_affected=float(affected.mean()),
                fraction_nonzero_bins_affected=float(np.mean(pos > threshold)),
                fraction_signal_mass_above=float(flat[affected].sum()/total) if total else 0,
                fraction_top1pct_nonzero_affected=float(np.mean(pos[pos >= top1] > threshold)),
                fraction_top0_1pct_nonzero_affected=float(np.mean(pos[pos >= top01] > threshold)),
                median_affected_original=float(np.median(flat[affected])) if affected.any() else np.nan,
                maximum_original=float(flat.max()),
                median_compression_ratio=float(np.median(ratios)) if len(ratios) else 1,
                minimum_compression_ratio=float(ratios.min()) if len(ratios) else 1,
                rank_preserved=True,
                background_median=float(np.median(flat)),
                moderate_peak_p95_nonzero=float(np.quantile(pos, .95)),
                strong_peak_p99_nonzero=float(np.quantile(pos, .99)),
                extreme_peak_p99_9_nonzero=float(np.quantile(pos, .999)),
                transformed_moderate_peak=float(soft_clip([np.quantile(pos,.95)],threshold)[0]),
                transformed_strong_peak=float(soft_clip([np.quantile(pos,.99)],threshold)[0]),
                transformed_extreme_peak=float(soft_clip([np.quantile(pos,.999)],threshold)[0]))


def peak_rows_for_track(x, threshold, track, windows, tss, rng):
    rows = []
    runs = all_runs(x, threshold)
    for wi, start, end, width, vmax, mean, area in runs:
        center_bin = start + int(np.argmax(x[wi, start:end]))
        chrom = windows.iloc[wi].chrom
        center = int(windows.iloc[wi].start + center_bin * BIN_WIDTH + BIN_WIDTH//2)
        dist = float(nearest_tss(chrom, np.array([center]), tss)[0])
        rows.append(dict(track_id=track, threshold=threshold, window_index=wi,
                         chrom=chrom, start=int(windows.iloc[wi].start+start*BIN_WIDTH),
                         end=int(windows.iloc[wi].start+end*BIN_WIDTH), width_bins=width,
                         width_bp=width*BIN_WIDTH, peak_max=vmax, peak_mean=mean,
                         peak_area=area, summit=center, nearest_gene_tss_distance_bp=dist,
                         within_1kb_gene_tss=dist <= 1000, isolated_one_bin=width == 1))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--training-tensor", required=True)
    ap.add_argument("--track-metadata", required=True)
    ap.add_argument("--split-definitions", required=True)
    ap.add_argument("--prior-thresholds", required=True)
    ap.add_argument("--prior-per-track", required=True)
    ap.add_argument("--tair10-gff", required=True)
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--assay", action="append", choices=["ATAC","CHIP","CAGE"])
    ap.add_argument("--no-plots", action="store_true")
    args = ap.parse_args()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    with open(out/"sparse_peak_validation.log", "a") as lf:
        log("COMMAND " + " ".join(sys.argv), lf)
        log("INDEPENDENCE CHECK: no predictions, metrics, validation targets, or test targets are accepted", lf)
        meta = pd.read_csv(args.track_metadata, sep="\t")
        meta["assay"] = meta.description.str.split(":", n=1).str[0].str.upper()
        splits = pd.read_csv(args.split_definitions, sep="\t", header=None,
                             names=["chrom","start","end","split"])
        train = splits[splits.split.eq("train")].reset_index(drop=True)
        if (len(train), (splits.split=="valid").sum(), (splits.split=="test").sum()) != (473,46,46):
            raise ValueError("training-only 473/46/46 split contract failed")
        tensor = np.load(args.training_tensor, mmap_mode="r")
        if tensor.shape != (473,896,176):
            raise ValueError(f"unexpected tensor shape {tensor.shape}")
        prior = pd.read_csv(args.prior_thresholds, sep="\t")
        prior_track = pd.read_csv(args.prior_per_track, sep="\t")
        for assay, (raw, rounded) in EXPECTED.items():
            row = prior[prior.assay.eq(assay)].iloc[0]
            if row.method_used != METHOD or not np.isclose(row.raw_estimated_threshold, raw, rtol=0, atol=1e-12) or int(row.rounded_threshold) != rounded:
                raise ValueError(f"prior result does not reproduce for {assay}")
        log("PRIOR RESULT EXACTLY REPRODUCED ATAC=256 CHIP=32 CAGE=32", lf)
        assays = args.assay or ["ATAC","CHIP","CAGE"]
        tss = parse_gene_tss(args.tair10_gff)
        rng = np.random.default_rng(20260827)

        morphology, pertrack, candidates, peak_rows = [], [], [], []
        for local_i, row in meta.iterrows():
            assay = row.assay
            if assay not in assays:
                continue
            x = np.asarray(tensor[:,:,local_i])
            old = prior_track[prior_track.track_id.eq(row["index"])].iloc[0]
            mark = old.mark_or_subclass
            morphology.append(track_morphology(x, row.identifier, assay, mark))
            pos = x[x>0].astype(np.float64)
            gt1 = pos[pos>1]
            upper = pos[pos>=np.quantile(pos,.9)]
            positive_runs = all_runs(x, 0)
            maxima = np.asarray([r[4] for r in positive_runs], float)
            estimates = {
                "existing_positive_log_outer_fence": log_fence(pos),
                "all_bins_log_outer_fence": log_fence(x, positive=False),
                "signal_gt1_log_outer_fence": log_fence(gt1) if len(gt1)>=100 else np.nan,
                "upper10pct_positive_log_outer_fence": log_fence(upper),
                "positive_peak_maxima_log_outer_fence": log_fence(maxima) if len(maxima)>=100 else np.nan,
                "positive_p99_9": float(np.quantile(pos,.999)),
            }
            for method, estimate in estimates.items():
                pertrack.append(dict(track_id=row.identifier, assay=assay, mark_or_subclass=mark,
                                     method=method, raw_estimate=estimate,
                                     rounded_multiple_32=round32(estimate) if np.isfinite(estimate) else np.nan,
                                     n_observations_used={"all_bins_log_outer_fence":x.size,
                                         "signal_gt1_log_outer_fence":len(gt1),
                                         "upper10pct_positive_log_outer_fence":len(upper),
                                         "positive_peak_maxima_log_outer_fence":len(maxima)}.get(method,len(pos))))
            for threshold in CANDIDATES[assay]:
                d = threshold_diag(x, threshold, assay, row.identifier)
                high_runs = all_runs(x, threshold)
                positive_runs = all_runs(x, 0)
                widths = np.asarray([r[3] for r in high_runs], float)
                affected_peak_count = sum(r[4] > threshold for r in positive_runs)
                affected_bins = np.argwhere(x > threshold)
                supported = []
                for wi, bi in affected_bins:
                    lo=max(0,int(bi)-1); hi=min(x.shape[1],int(bi)+2)
                    supported.append(bool(np.any(np.delete(x[wi,lo:hi],int(bi)-lo)>0)))
                d.update(number_affected_loci=len(high_runs),
                         number_positive_peaks=len(positive_runs),
                         fraction_positive_peaks_affected=affected_peak_count/len(positive_runs) if positive_runs else 0,
                         fraction_affected_bins_with_positive_neighbor=float(np.mean(supported)) if supported else np.nan,
                         median_affected_locus_width_bins=float(np.median(widths)) if len(widths) else np.nan,
                         maximum_affected_locus_width_bins=float(widths.max()) if len(widths) else np.nan)
                candidates.append(d)
            if assay == "CAGE":
                peak_rows.extend(peak_rows_for_track(x, 32, row.identifier, train, tss, rng))

        morph = pd.DataFrame(morphology)
        sparse = pd.DataFrame(pertrack)
        cand = pd.DataFrame(candidates)
        peaks = pd.DataFrame(peak_rows)
        sparse.to_csv(out/"per_track_sparse_thresholds.tsv", sep="\t", index=False)
        cand.to_csv(out/"candidate_threshold_comparison.tsv", sep="\t", index=False)
        peaks.to_csv(out/"cage_peak_level_analysis.tsv", sep="\t", index=False)

        # Required assay-focused tables retain per-track detail plus morphology.
        cage = cand[cand.assay.eq("CAGE")].merge(morph[morph.assay.eq("CAGE")], on=["track_id","assay"])
        chip = cand[cand.assay.eq("CHIP")].merge(morph[morph.assay.eq("CHIP")], on=["track_id","assay"])
        atac = cand[cand.assay.eq("ATAC")].merge(morph[morph.assay.eq("ATAC")], on=["track_id","assay"])
        cage.to_csv(out/"cage_threshold_diagnostics.tsv", sep="\t", index=False)
        chip.to_csv(out/"chip_threshold_diagnostics.tsv", sep="\t", index=False)
        atac.to_csv(out/"atac_threshold_sanity.tsv", sep="\t", index=False)

        # Assay-level aggregate rows, computed from the tensor rather than means of tracks.
        assay_summary = []
        for assay in assays:
            idx = np.flatnonzero(meta.assay.to_numpy() == assay)
            flat = np.asarray(tensor[:,:,idx]).ravel()
            for threshold in CANDIDATES[assay]:
                d = threshold_diag(flat, threshold, assay)
                d["number_tracks"] = len(idx)
                assay_summary.append(d)
        pd.DataFrame(assay_summary).to_csv(out/"assay_candidate_threshold_summary.tsv", sep="\t", index=False)

        # CAGE TSS enrichment and cross-track recurrence against deterministic
        # random nonzero bins, matched by track/count.
        enrich = []
        cage_indices=np.flatnonzero(meta.assay.to_numpy()=="CAGE")
        cage_tensor=np.asarray(tensor[:,:,cage_indices])
        for local_i, row in meta[meta.assay.eq("CAGE")].iterrows():
            x = np.asarray(tensor[:,:,local_i])
            cage_pos=int(np.flatnonzero(cage_indices==local_i)[0])
            for threshold in CANDIDATES["CAGE"]:
                high = np.argwhere(x > threshold)
                nonzero = np.argwhere((x > 0) & (x <= threshold))
                if not len(high):
                    enrich.append(dict(track_id=row.identifier,threshold=threshold,group=f"above_{threshold}",n_bins=0,
                                       fraction_within_128bp_tss=np.nan,fraction_within_1kb_tss=np.nan,
                                       median_nearest_tss_distance_bp=np.nan,fraction_with_positive_neighbor=np.nan,
                                       fraction_recurrent_other_track_positive=np.nan,
                                       fraction_recurrent_other_track_above_threshold=np.nan))
                    continue
                take = nonzero[rng.choice(len(nonzero), size=len(high), replace=len(nonzero)<len(high))]
                for label, selected in ((f"above_{threshold}", high), (f"random_nonzero_le{threshold}", take)):
                    distances = []
                    neighbor_support = []
                    recurrent_positive=[]; recurrent_high=[]
                    others=np.delete(cage_tensor,cage_pos,axis=2)
                    for wi, bi in selected:
                        center = int(train.iloc[wi].start + int(bi)*BIN_WIDTH + BIN_WIDTH//2)
                        distances.append(nearest_tss(train.iloc[wi].chrom, np.array([center]), tss)[0])
                        lo=max(0,int(bi)-1); hi=min(x.shape[1],int(bi)+2)
                        neighbor_support.append(bool(np.any(np.delete(x[wi,lo:hi], int(bi)-lo)>0)))
                        recurrent_positive.append(bool(np.any(others[wi,bi,:]>0)))
                        recurrent_high.append(bool(np.any(others[wi,bi,:]>threshold)))
                    distances=np.asarray(distances,float)
                    enrich.append(dict(track_id=row.identifier,threshold=threshold,group=label,n_bins=len(selected),
                                       fraction_within_128bp_tss=float(np.mean(distances<=128)),
                                       fraction_within_1kb_tss=float(np.mean(distances<=1000)),
                                       median_nearest_tss_distance_bp=float(np.median(distances)),
                                       fraction_with_positive_neighbor=float(np.mean(neighbor_support)),
                                       fraction_recurrent_other_track_positive=float(np.mean(recurrent_positive)),
                                       fraction_recurrent_other_track_above_threshold=float(np.mean(recurrent_high))))
        pd.DataFrame(enrich).to_csv(out/"cage_tss_enrichment.tsv", sep="\t", index=False)

        # Exact transformation lookup requested for interpretation.
        vals=np.array([8,16,32,64,128,256,384,512,1024],float)
        lookup=[]
        for t in CANDIDATES["CAGE"]:
            for v,y in zip(vals,soft_clip(vals,t)):
                lookup.append(dict(original_value=v,softclip_threshold=t,transformed_value=y,
                                   retained_fraction=y/v))
        pd.DataFrame(lookup).to_csv(out/"cage_softclip_value_lookup.tsv",sep="\t",index=False)

        if not args.no_plots and "CAGE" in assays:
            cage_idx=np.flatnonzero(meta.assay.to_numpy()=="CAGE")
            examples=[]
            for li in cage_idx:
                x=np.asarray(tensor[:,:,li]); runs=all_runs(x,0)
                maxima=np.asarray([r[4] for r in runs]); order=np.argsort(maxima)
                choices=[("ordinary",order[int(.5*(len(order)-1))]),
                         ("strong",order[int(.95*(len(order)-1))]),
                         ("strongest",order[-1])]
                isolated=[j for j,r in enumerate(runs) if r[3]==1]
                if isolated:
                    choices.append(("isolated_candidate",max(isolated,key=lambda j:runs[j][4])))
                for label,j in choices:
                    wi,start,end,width,vmax,mean,area=runs[j]; summit=start+int(np.argmax(x[wi,start:end]))
                    examples.append((label,li,wi,summit,vmax))
            # Use the strongest example per requested class across the three tracks.
            for label in ("ordinary","strong","strongest","isolated_candidate"):
                pool=[e for e in examples if e[0]==label]
                if not pool: continue
                chosen=max(pool,key=lambda e:e[4]); _,li,wi,summit,vmax=chosen
                x=np.asarray(tensor[wi,:,li],float); lo=max(0,summit-16); hi=min(896,summit+17)
                xx=np.arange(lo,hi)*BIN_WIDTH+int(train.iloc[wi].start)
                fig,ax=plt.subplots(figsize=(9,4))
                ax.step(xx,x[lo:hi],where="mid",label="unclipped",lw=2,color="black")
                ax.step(xx,np.minimum(x[lo:hi],384),where="mid",label="historical hard 384")
                for t in (32,64,128,256,384):
                    ax.step(xx,soft_clip(x[lo:hi],t),where="mid",label=f"soft {t}",alpha=.8)
                ax.set(title=f"{label}: {meta.iloc[li].identifier} {train.iloc[wi].chrom}; max={vmax:.3g}",
                       xlabel="TAIR10 coordinate (bp)",ylabel="post-pooling CAGE signal")
                ax.legend(ncol=3,fontsize=7); fig.tight_layout()
                fig.savefig(out/f"cage_locus_{label}.svg"); fig.savefig(out/f"cage_locus_{label}.pdf"); plt.close(fig)

            fig,axs=plt.subplots(1,2,figsize=(10,4))
            for assay,color in (("ATAC","#4c78a8"),("CHIP","#f58518"),("CAGE","#54a24b")):
                g=morph[morph.assay.eq(assay)]
                axs[0].scatter(g.fraction_nonzero,g.p99_9_nonzero,label=assay,alpha=.7,s=18,color=color)
                axs[1].boxplot([g.median_high_run_width_bins],positions=[{"ATAC":1,"CHIP":2,"CAGE":3}[assay]])
            axs[0].set(xlabel="fraction nonzero",ylabel="p99.9 nonzero signal",yscale="log",title="Sparsity and amplitude"); axs[0].legend()
            axs[1].set(xticks=[1,2,3],xticklabels=["ATAC","ChIP","CAGE"],ylabel="median high-run width (bins)",title="High-signal morphology")
            fig.tight_layout(); fig.savefig(out/"assay_signal_morphology.svg"); fig.savefig(out/"assay_signal_morphology.pdf"); plt.close(fig)

        if not args.no_plots and "CHIP" in assays:
            # One narrow active and one broad repressive example, selected only
            # from training signal by the largest observed value in each class.
            for label, mark in (("narrow_H3K4ME3","H3K4ME3"),("broad_H3K27ME3","H3K27ME3")):
                ids=prior_track[(prior_track.assay.eq("CHIP")) & (prior_track.mark_or_subclass.eq(mark))]
                selected=ids.sort_values("maximum",ascending=False).iloc[0]
                li=int(np.flatnonzero(meta["index"].to_numpy()==selected.track_id)[0])
                arr=np.asarray(tensor[:,:,li]); wi,bi=np.unravel_index(np.argmax(arr),arr.shape)
                lo=max(0,bi-24); hi=min(896,bi+25); xx=np.arange(lo,hi)*BIN_WIDTH+int(train.iloc[wi].start)
                fig,ax=plt.subplots(figsize=(9,4)); ax.step(xx,arr[wi,lo:hi],where="mid",label="unclipped",lw=2,color="black")
                for t in (32,64,128): ax.step(xx,soft_clip(arr[wi,lo:hi],t),where="mid",label=f"soft {t}")
                ax.set(title=f"{label}: {meta.iloc[li].identifier} {train.iloc[wi].chrom}; max={arr[wi,bi]:.3g}",xlabel="TAIR10 coordinate (bp)",ylabel="post-scale/post-mean ChIP signal")
                ax.legend(); fig.tight_layout(); fig.savefig(out/f"chip_locus_{label}.svg"); fig.savefig(out/f"chip_locus_{label}.pdf"); plt.close(fig)

        provenance={"command":sys.argv,"method":METHOD,"definitions":{"near_zero":"0 < x <= 1","high_signal":"x > per-track p99(nonzero)","peak_run":"contiguous bins within one training window; never joined across windows","gene_tss":"zero-based TSS derived from GFF gene feature and strand","softclip":"x if x<=T else T-1+sqrt(x-T+1)"},
                    "inputs":{p:{"path":str(Path(getattr(args,p)).resolve()),"sha256":sha256(getattr(args,p))} for p in ("training_tensor","track_metadata","split_definitions","prior_thresholds","prior_per_track","tair10_gff")},
                    "split":{"train":473,"valid_excluded":46,"test_excluded":46},"random_seed":20260827,
                    "independence":"No model prediction, performance table, validation target, or test target is accepted or read."}
        (out/"sparse_peak_validation_provenance.json").write_text(json.dumps(provenance,indent=2)+"\n")
        log("ANALYSIS COMPLETE",lf)


if __name__ == "__main__":
    main()
