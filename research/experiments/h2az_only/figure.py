#!/usr/bin/env python3
"""Compact SVG/PDF supplement and learning curves, always using saved tables."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd


def style():
    # Use the same checked-in Arial fonts as the manuscript figures.
    repo = next(p for p in Path(__file__).resolve().parents if (p / 'finetune/finetune_enformer.py').is_file())
    # In a run snapshot fonts are copied under code/plots by prepare.py.
    for name in ("arial.ttf", "ArialBold.ttf"):
        path = repo / "plots" / name
        if not path.exists():
            raise FileNotFoundError(f"Required manuscript font: {path}")
        font_manager.fontManager.addfont(str(path))
    plt.rcParams.update({"font.family": "Arial", "font.size": 6, "axes.titlesize": 7,
                         "axes.labelsize": 6, "axes.linewidth": .5, "xtick.major.width": .5,
                         "ytick.major.width": .5, "svg.fonttype": "none", "pdf.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False})


def export(fig, stem):
    for suffix in ("svg", "pdf", "png"):
        path = stem.with_suffix("." + suffix)
        if path.exists():
            raise FileExistsError(f"Refusing figure overwrite: {path}")
        fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def learning(run):
    values = [json.loads(line) for line in (run / "numerical_diagnostics.jsonl").read_text().splitlines()]
    records = [dict(split="train" if r["event"] == "epoch_training_metrics" else "validation",
                    epoch=r["epoch_one_based"], poisson_nll=r["mean_poisson_nll"])
               for r in values if r["event"] in ("epoch_training_metrics", "epoch_validation_metrics")]
    if not records:
        raise ValueError("No epoch training/validation metrics")
    data = pd.DataFrame(records)
    data.to_csv(run / "learning_curves.tsv", sep="\t", index=False)
    fig, ax = plt.subplots(figsize=(3.5, 2.2))
    for split, sub in data.groupby("split"):
        ax.plot(sub.epoch, sub.poisson_nll, label=split, lw=.7)
    metadata = json.loads((run / "checkpoint_metadata.json").read_text())
    ax.axvline(metadata["checkpoint_epoch_one_based"], color=".4", ls=":", lw=.6)
    ax.set(xlabel="Epoch", ylabel="H2A.Z Poisson NLL")
    ax.legend(frameon=False)
    export(fig, run / "learning_curves")


def figure(run):
    out = run / "analysis"
    metrics = pd.read_csv(out / "metrics.tsv", sep="\t")
    enrichment = pd.read_csv(out / "enrichment.tsv", sep="\t")
    locus = pd.read_csv(out / "illustrative_locus.tsv", sep="\t")
    bins = pd.read_csv(out / "bins.tsv.gz", sep="\t")
    primary = json.loads((run / "run_manifest.json").read_text())["config"]["analysis"]["primary_mark_fraction"]
    colors = ["#3675A9", "#888888"]
    fig = plt.figure(figsize=(7.2, 3.2))
    grid = fig.add_gridspec(1, 3, width_ratios=[.95, 1.2, 1.35], wspace=.6)
    a = fig.add_subplot(grid[0])
    subset = metrics[metrics.association == "cross-feature association"]
    for j, (model, sub) in enumerate(subset.groupby("model", sort=False)):
        xx = np.arange(2) + (j - .5) * .28
        a.bar(xx, sub.pearson, width=.26, color=colors[j], label=model)
        a.vlines(xx, sub.pearson_low, sub.pearson_high, color="black", lw=.5)
    a.set(xticks=[0, 1], xticklabels=["H3K4me3", "H3K27me3"], ylabel="Pearson r (cross-feature)", title="Cross-species association")
    a.tick_params(axis="x", rotation=30)
    a.axhline(0, color="black", lw=.4)
    a.legend(frameon=False, fontsize=5, loc="upper left", bbox_to_anchor=(-.2, -.32))
    a.text(-.25, 1.08, "a", transform=a.transAxes, fontsize=8, weight="bold")
    b = fig.add_subplot(grid[1])
    sub = enrichment[(enrichment.mark_fraction == primary) & (enrichment.matching == "promoter_distance_gc")]
    for j, (model, data) in enumerate(sub.groupby("model", sort=False)):
        yy = data.high_enrichment.to_numpy()
        # Bootstrap intervals need not contain the point estimate; draw their endpoints directly.
        xx = np.arange(3) + (j - .5) * .15
        b.vlines(xx, data.high_enrichment_low, data.high_enrichment_high, color=colors[j], lw=.6)
        b.scatter(xx, yy, s=12, color=colors[j])
    b.axhline(1, color="black", lw=.5, ls=":")
    b.set(xticks=[0, 1, 2], xticklabels=["H3K4me3\nonly", "H3K27me3\nonly", "Both"],
          ylabel="High H2A.Z enrichment / matched neither", title="Promoter-distance + GC matched")
    b.text(-.3, 1.08, "b", transform=b.transAxes, fontsize=8, weight="bold")
    # All four category distributions are preserved in a companion QC plot/table.
    cgrid = grid[2].subgridspec(4, 1, hspace=.15)
    labels = ["H2A.Z-only prediction", "Full-model H2A.Z", "Observed H3K4me3", "Observed H3K27me3"]
    for j, (col, label) in enumerate(zip(["prediction", "full", "h3k4me3", "h3k27me3"], labels)):
        ax = fig.add_subplot(cgrid[j])
        ax.fill_between(locus.start / 1e6, 0, locus[col].where(locus.valid), color=[colors[0], colors[1], "#AA4B59", "#6363A6"][j], lw=0)
        ax.set_title(label, loc="left", fontsize=6, pad=1)
        ax.tick_params(labelsize=5)
        ax.set_ylim(bottom=0)
        if j < 3:
            ax.tick_params(labelbottom=False)
        else:
            ax.set_xlabel("scaffold_4 position (Mb); illustrative locus")
        if j == 0:
            ax.text(-.22, 1.5, "c", transform=ax.transAxes, fontsize=8, weight="bold")
    export(fig, out / "Supplement_H2AZ")
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7), layout="constrained")
    names = ["Neither", "H3K4me3 only", "H3K27me3 only", "Both"]
    for ax, col, title in zip(axes, ["prediction", "full"], ["H2A.Z-only", "Full 176-track reference"]):
        ax.boxplot([bins.loc[bins.category == k, col] for k in range(4)], showfliers=False,
                   widths=.5, medianprops={"color": "black"}, boxprops={"linewidth": .5})
        ax.set(xticks=np.arange(1, 5), xticklabels=names, ylabel="Predicted H2A.Z signal", title=title)
        ax.tick_params(axis="x", rotation=30)
    export(fig, out / "Category_distributions")
    profiles = pd.read_csv(out / "tss_profiles.tsv.gz", sep="\t")
    if len(profiles):
        means = profiles.groupby(["model", "category", "offset"]).signal.agg(["mean", "count"]).reset_index()
        means.to_csv(out / "tss_profile_means.tsv", sep="\t", index=False)
        fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7), layout="constrained")
        for ax, (model, data) in zip(axes, means.groupby("model", sort=False)):
            for name, sub in data.groupby("category"):
                ax.plot(sub.offset, sub["mean"], label=name + f" (n={sub['count'].iloc[0]})", lw=.7)
            ax.set(title=model + "; descriptive TSS profiles", xlabel="Oriented distance to gene TSS (bp)", ylabel="Predicted H2A.Z")
            ax.legend(frameon=False, fontsize=5)
        export(fig, out / "TSS_profiles_descriptive")
    relevant = enrichment[(enrichment.mark_fraction == primary) & (enrichment.model == "H2A.Z-only") &
                                (enrichment.matching == "promoter_distance_gc") & (enrichment.category.isin(names[1:3]))]
    supported = len(relevant) == 2 and bool(((relevant.mean_difference_low > 0) & (relevant.high_enrichment_low > 1) & (relevant.matched_fraction >= .8)).all())
    conclusion = {"both_context_associations_pass_prespecified_descriptive_gate": supported,
                  "gate": "Both only-mark categories: matched mean-difference 95% block-bootstrap lower bound >0, high-enrichment lower bound >1, shared-support fraction >=0.8",
                  "context_discrimination": "Not established by enrichment; TSS profiles descriptive only",
                  "direct_mark_prediction": "Only H2A.Z is produced; H3K4me3 and H3K27me3 are observed cross-feature associations",
                  "pretraining_contribution": "Unresolved until matched scratch/frozen-trunk controls",
                  "manuscript_inclusion": "Requires review of estimates, shared-support coverage, sensitivities and controls"}
    (out / "interpretation.json").write_text(json.dumps(conclusion, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--learning-only", action="store_true")
    a = p.parse_args()
    style()
    learning(a.run) if a.learning_only else figure(a.run)
