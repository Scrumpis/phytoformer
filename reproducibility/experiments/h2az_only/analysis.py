#!/usr/bin/env python3
"""Fixed-label cross-feature associations; never selects weights or thresholds."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

NAMES = ["Neither", "H3K4me3 only", "H3K27me3 only", "Both"]
MODELS = ["H2A.Z-only", "Full 176-track reference"]


def marked(values, fraction):
    """Fixed upper-tail signal definition, including all threshold ties and no zeros."""
    values = np.asarray(values)
    if not np.isfinite(values).all() or not 0 < fraction < 1:
        raise ValueError("Finite signals and fraction in (0,1) required")
    threshold = float(np.quantile(values, 1 - fraction))
    return (values >= threshold) & (values > 0), threshold


def categories(active, repressive):
    return np.asarray(active, dtype=np.int8) + 2 * np.asarray(repressive, dtype=np.int8)


def nearest_distance(points, tss):
    tss = np.sort(np.asarray(tss))
    if not len(tss):
        return np.full(len(points), np.inf)
    points = np.asarray(points)
    pos = np.searchsorted(tss, points)
    left = tss[np.clip(pos - 1, 0, len(tss) - 1)]
    right = tss[np.clip(pos, 0, len(tss) - 1)]
    return np.minimum(np.abs(points - left), np.abs(points - right))


def matched_effect(y, high, cat, strata, category, weights=None):
    """Standardize neither-mark background to the category's shared-support strata."""
    y, high, cat, strata = map(np.asarray, (y, high, cat, strata))
    weights = np.ones(len(y)) if weights is None else np.asarray(weights)
    target = (cat == category) & (weights > 0)
    background = (cat == 0) & (weights > 0)
    # Weighted sums permit whole-block bootstrap without pretending bins independent.
    t = pd.DataFrame(dict(s=strata[target], n=weights[target], y=y[target] * weights[target], h=high[target] * weights[target])).groupby("s").sum()
    b = pd.DataFrame(dict(s=strata[background], n=weights[background], y=y[background] * weights[background], h=high[background] * weights[background])).groupby("s").sum()
    common = t.index.intersection(b.index)
    total = float(t.n.sum())
    t, b = t.loc[common], b.loc[common]
    n = float(t.n.sum())
    if not n:
        return dict(mean_difference=np.nan, high_enrichment=np.nan, matched_fraction=0., matched_bins=0., background_mean=np.nan, target_mean=np.nan)
    target_mean = t.y.sum() / n
    background_mean = (b.y / b.n * t.n).sum() / n
    p = t.h.sum() / n
    p0 = (b.h / b.n * t.n).sum() / n
    return dict(mean_difference=float(target_mean - background_mean),
                high_enrichment=float(p / p0) if p0 > 0 else np.nan,
                matched_fraction=n / total if total else 0., matched_bins=n,
                background_mean=float(background_mean), target_mean=float(target_mean))


def read_genes(path):
    genes = {}
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            fields = line.rstrip().split("\t")
            if fields[2] != "gene" or fields[6] not in ("+", "-"):
                continue
            # GFF one-based closed -> zero-based TSS, including reverse-strand end.
            tss = int(fields[3]) - 1 if fields[6] == "+" else int(fields[4]) - 1
            genes.setdefault(fields[0], set()).add((tss, fields[6]))
    return {c: sorted(g) for c, g in genes.items()}


def read_fasta(path):
    sequences, parts, chrom = {}, [], None
    with open(path) as f:
        for line in f:
            if line.startswith(">"):
                if chrom is not None:
                    sequences[chrom] = "".join(parts).upper().encode()
                chrom, parts = line[1:].split()[0], []
            else:
                parts.append(line.strip())
    if chrom is not None:
        sequences[chrom] = "".join(parts).upper().encode()
    return sequences


def bin_signals(handles, chrom, start, end):
    if (end - start) % 128 or start < 0:
        raise ValueError("Only complete 128-bp coordinate bins are allowed")
    n = (end - start) // 128
    arrays, coverage = [], []
    for bw in handles:
        if chrom not in bw.chroms() or end > bw.chroms()[chrom]:
            arrays.append(np.full(n, np.nan))
            coverage.append(np.zeros(n, bool))
            continue
        values = np.asarray(bw.stats(chrom, start, end, type="mean", nBins=n, exact=True), dtype=float)
        cov = np.asarray(bw.stats(chrom, start, end, type="coverage", nBins=n, exact=True), dtype=float)
        arrays.append(values)
        coverage.append(np.isfinite(values) & (cov >= 1 - 1e-9))
    # All models and marks share the identical complete-coverage mask.
    return np.asarray(arrays), np.all(coverage, axis=0)


def read_regions(path):
    regions = []
    for line in Path(path).read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c, s, e = line.split()[:3]
        regions.append((c, int(s), int(e)))
    ordered = sorted(regions)
    if any(c == d and e > t for (c, s, e), (d, t, u) in zip(ordered, ordered[1:])):
        raise ValueError("Overlapping evaluation regions would duplicate observations")
    if not regions:
        raise ValueError("No evaluation regions")
    return regions


def correlation(x, y):
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return np.nan, np.nan
    return float(pearsonr(x, y).statistic), float(spearmanr(x, y).statistic)


def block_weights(frame, rng):
    weights = np.zeros(len(frame))
    for chrom, sub in frame.groupby("chrom", sort=True):
        blocks = np.unique(sub.block)
        sampled = rng.choice(blocks, len(blocks), replace=True)
        count = dict(zip(*np.unique(sampled, return_counts=True)))
        weights[sub.index] = [count.get(b, 0) for b in sub.block]
    return weights


def analyse(run):
    import pyBigWig
    if __package__:
        from .prepare import sha, verify_hash, rows
    else:
        from prepare import sha, verify_hash, rows
    manifest = json.loads((run / "run_manifest.json").read_text())
    if manifest["smoke_only"]:
        raise ValueError("Smoke predictions cannot support scientific analysis")
    cfg = manifest["config"]
    settings = cfg["analysis"]
    out = run / "analysis"
    out.mkdir(exist_ok=False)
    observed = rows(cfg["observed_manifest"])
    mark_paths = []
    for mark in ("H3K4me3", "H3K27me3"):
        selected = [r for r in observed if mark in r["description"]]
        if len(selected) != 1:
            raise ValueError(f"Exactly one canonical observed {mark} required")
        r = selected[0]
        verify_hash(r["file"], manifest["input_and_code_sha256"][r["file"]])
        mark_paths.append(r["file"])
    pred_rows = rows(run / "prediction/preds_list.tsv")
    if len(pred_rows) != 1:
        raise ValueError("Expected one H2A.Z-only output")
    paths = [pred_rows[0]["file"], cfg["full_prediction"], *mark_paths]
    verify_hash(cfg["full_prediction"], manifest["input_and_code_sha256"][cfg["full_prediction"]])
    handles = [pyBigWig.open(p) for p in paths]
    regions = read_regions(run / "aly_test.bed")
    genes = read_genes(cfg["aly_gff"])
    sequences = read_fasta(cfg["aly_fasta"])
    frames, region_qc = [], []
    for region, (chrom, start, end) in enumerate(regions):
        signals, valid = bin_signals(handles, chrom, start, end)
        starts = np.arange(start, end, 128)
        seq = np.frombuffer(sequences[chrom][start:end], dtype=np.uint8).reshape(-1, 128)
        acgt = np.isin(seq, list(b"ACGT")).all(axis=1)
        valid &= acgt
        gc = ((seq == ord("G")) | (seq == ord("C"))).mean(axis=1)
        distance = nearest_distance(starts + 64, [p for p, strand in genes.get(chrom, [])])
        frame = pd.DataFrame(dict(chrom=chrom, start=starts, end=starts + 128, region=region,
                                  distance=distance, gc=gc, block=starts // settings["block_bp"],
                                  prediction=signals[0], full=signals[1], h3k4me3=signals[2], h3k27me3=signals[3]))
        frames.append(frame[valid])
        region_qc.append(dict(chrom=chrom, start=start, end=end, bins=len(starts), valid_bins=int(valid.sum()), tss_annotation_available=chrom in genes))
    frame = pd.concat(frames, ignore_index=True)
    if len(frame) < 1000:
        raise ValueError(f"Insufficient common valid evaluation bins: {len(frame)}")
    pd.DataFrame(region_qc).to_csv(out / "valid_bin_qc.tsv", sep="\t", index=False)
    d = np.digitize(frame.distance, settings["distance_edges_bp"])
    gc = np.digitize(frame.gc, settings["gc_edges"])
    strata = {"chromosome": frame.chrom.to_numpy(),
              "promoter_distance": np.array([f"{c}:{x}" for c, x in zip(frame.chrom, d)]),
              "promoter_distance_gc": np.array([f"{c}:{x}:{g}" for c, x, g in zip(frame.chrom, d, gc)])}
    fractions = [settings["primary_mark_fraction"], *settings["sensitivity_mark_fractions"]]
    enrichments, summaries, thresholds, metrics, distributions = [], [], [], [], []
    for model, col in zip(MODELS, ["prediction", "full"]):
        for mark in ("h3k4me3", "h3k27me3"):
            r, rho = correlation(frame[col], frame[mark])
            metrics.append(dict(model=model, association="cross-feature association", observed=mark,
                                n=len(frame), pearson=r, spearman=rho, direct_h2az_available=False))
    r, rho = correlation(frame.prediction, frame.full)
    metrics.append(dict(model=MODELS[0], association="agreement with multi-assay H2A.Z reference",
                        observed="full-model H2A.Z", n=len(frame), pearson=r, spearman=rho, direct_h2az_available=False))
    # Same spatial sampling units for uncertainty in correlation and enrichment.
    for item in metrics:
        left = "prediction" if item["model"] == MODELS[0] else "full"
        right = "full" if item["observed"] == "full-model H2A.Z" else item["observed"]
        rng = np.random.default_rng(settings["seed"])
        draws = []
        for _ in range(settings["bootstrap_replicates"]):
            weights = block_weights(frame, rng).astype(int)
            ix = np.repeat(np.arange(len(frame)), weights)
            draws.append(correlation(frame[left].to_numpy()[ix], frame[right].to_numpy()[ix]))
        for j, key in enumerate(("pearson", "spearman")):
            arr = np.array([r[j] for r in draws])
            arr = arr[np.isfinite(arr)]
            item[key + "_finite_bootstraps"] = len(arr)
            item[key + "_low"], item[key + "_high"] = np.quantile(arr, [.025, .975]) if len(arr) else [np.nan, np.nan]
    for fraction in fractions:
        active, ta = marked(frame.h3k4me3, fraction)
        repressive, tr = marked(frame.h3k27me3, fraction)
        cat = categories(active, repressive)
        if fraction == fractions[0]:
            frame["category"] = cat
        thresholds.append(dict(mark_fraction=fraction, h3k4me3_threshold=ta, h3k27me3_threshold=tr,
                               h3k4me3_prevalence=active.mean(), h3k27me3_prevalence=repressive.mean()))
        for category, name in enumerate(NAMES):
            summaries.append(dict(mark_fraction=fraction, category=name, bins=int((cat == category).sum()), prevalence=float((cat == category).mean())))
        for model, col in zip(MODELS, ["prediction", "full"]):
            y = frame[col].to_numpy()
            high, cutoff = marked(y, settings["high_prediction_fraction"])
            for category, name in enumerate(NAMES):
                vals = y[cat == category]
                distributions.append(dict(mark_fraction=fraction, model=model, category=name, n=len(vals),
                                          mean=float(np.mean(vals)) if len(vals) else np.nan,
                                          median=float(np.median(vals)) if len(vals) else np.nan,
                                          q25=float(np.quantile(vals, .25)) if len(vals) else np.nan,
                                          q75=float(np.quantile(vals, .75)) if len(vals) else np.nan,
                                          high_cutoff=cutoff, high_prevalence=float(high[cat == category].mean()) if len(vals) else np.nan))
            for matching, s in strata.items():
                s = s.astype(object).copy()
                if matching != "chromosome":
                    # Preserve all valid bins in metrics/category prevalence, but
                    # never pretend unknown TSS distance is a valid far-away match.
                    s[(~np.isfinite(frame.distance)) & (cat > 0)] = "unannotated_target"
                for category in (1, 2, 3):
                    estimate = matched_effect(y, high, cat, s, category)
                    item = dict(mark_fraction=fraction, model=model, category=NAMES[category], matching=matching, **estimate)
                    # Recompute matching within every chromosome-stratified block resample.
                    if fraction == fractions[0]:
                        rng = np.random.default_rng(settings["seed"])
                        draws = [matched_effect(y, high, cat, s, category, block_weights(frame, rng))
                                 for _ in range(settings["bootstrap_replicates"])]
                        for key in ("mean_difference", "high_enrichment"):
                            arr = np.array([x[key] for x in draws])
                            arr = arr[np.isfinite(arr)]
                            item[key + "_finite_bootstraps"] = len(arr)
                            item[key + "_low"], item[key + "_high"] = np.quantile(arr, [.025, .975]) if len(arr) else [np.nan, np.nan]
                    enrichments.append(item)
    for name, table in [("metrics", metrics), ("enrichment", enrichments), ("categories", summaries),
                        ("thresholds", thresholds), ("signal_distributions", distributions)]:
        pd.DataFrame(table).to_csv(out / (name + ".tsv"), sep="\t", index=False)
    frame.to_csv(out / "bins.tsv.gz", sep="\t", index=False)
    # Strand-oriented TSS profiles; flanks must stay inside the same fixed test region.
    profiles = []
    for chrom, start, end in regions:
        subset = frame[(frame.chrom == chrom) & (frame.start >= start) & (frame.end <= end)]
        by_start = subset.set_index("start")
        for tss, strand in genes.get(chrom, []):
            if tss - 4096 < start or tss + 4096 > end:
                continue
            anchor = start + (tss - start) // 128 * 128
            if anchor not in by_start.index:
                continue
            values, valid = bin_signals(handles, chrom, tss - 4096, tss + 4096)
            if not valid.all():
                continue
            values = values if strand == "+" else values[:, ::-1]
            category = NAMES[int(by_start.loc[anchor, "category"])]
            for j, model in enumerate(MODELS):
                for k, v in enumerate(values[j]):
                    profiles.append(dict(chrom=chrom, tss=tss, strand=strand, category=category,
                                         model=model, offset=-4096 + 64 + 128 * k, signal=v))
    pd.DataFrame(profiles, columns=["chrom", "tss", "strand", "category", "model", "offset", "signal"]).to_csv(out / "tss_profiles.tsv.gz", sep="\t", index=False)
    chrom, start, end = settings["locus"]
    # Figure3b's exact pre-established illustration, truncated to complete 128-bp bins.
    plot_end = start + (end - start) // 128 * 128
    values, valid = bin_signals(handles, chrom, start, plot_end)
    locus = pd.DataFrame(dict(chrom=chrom, start=np.arange(start, plot_end, 128),
                              prediction=values[0], full=values[1], h3k4me3=values[2], h3k27me3=values[3], valid=valid))
    locus.to_csv(out / "illustrative_locus.tsv", sep="\t", index=False)
    for h in handles:
        h.close()
    report = dict(n_common_valid_bins=len(frame), regions=len(regions), settings=settings,
                  input_sha256={p: sha(p) for p in paths},
                  region_definition="upper-tail canonical transformed 128-bp observed signal; all cutoff ties included; zero excluded; not called peaks",
                  validity="identical full-coverage mask across two models and two observations; ACGT-only bins; no annotation restriction on correlations",
                  background="neither-mark bins on same chromosome and prescribed promoter-distance / GC strata; unmatched targets reported",
                  uncertainty="95% percentile bootstrap, fixed approximately 1-Mb blocks resampled within chromosome; thresholds fixed across resamples",
                  mappability="No mappability track identified; ACGT-only mask is not a mappability correction",
                  direct_h2az="No observed A. lyrata H2A.Z in canonical manifest",
                  interpretation="Enrichment supports association only; TSS profiles are descriptive, not a fitted context discriminator",
                  annotation_scope="gene TSS from v2.1 annotation on v1 scaffold sequence as in canonical project; unannotated scaffolds retained in correlations but unsupported in promoter matching",
                  bins_without_tss_annotation=int((~np.isfinite(frame.distance)).sum()))
    (out / "analysis_provenance.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "analysis_complete", "bins": len(frame), "out": str(out)}))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--run", type=Path, required=True)
    analyse(p.parse_args().run.resolve())
