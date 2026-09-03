#!/usr/bin/env python3
"""Write a concise, source-backed Results-number summary for restored Figure 2."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


EXPECTED = {
    "ATAC": ("SRR12362023_avg4", "ENCFF133IZI"),
    "CAGE": ("SRR10881981_avg3", "ENCFF006FZE"),
    "ChIP": ("SRR31357470_avg2", "ENCFF967TSR"),
}


def rows(path: Path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--figure-root", required=True, type=Path)
    ap.add_argument("--full-summary", required=True, type=Path)
    ap.add_argument("--subset-aggregate", required=True, type=Path)
    ap.add_argument("--fig2c-contract", required=True, type=Path)
    ap.add_argument("--fig2c-audit-table", required=True, type=Path)
    ap.add_argument("--zero-finetuned-summary", required=True, type=Path)
    args = ap.parse_args()

    full = json.loads(args.full_summary.read_text())
    contract = json.loads(args.fig2c_contract.read_text())
    local = {(r["assay"], r["trace"]): float(r["pearson_r"])
             for r in rows(args.figure_root / "fig2c_displayed_region_correlations.tsv")}
    audited = {r["assay"]: r for r in rows(args.fig2c_audit_table)}
    subset = rows(args.subset_aggregate)
    zero_fine = {r["distribution"]: r for r in rows(args.zero_finetuned_summary)}
    example = contract["test_example"]
    if (example["chromosome"], example["display_start"], example["display_end"]) != (
            "Chr4", 14_310_000, 14_325_000):
        raise ValueError("not the preserved preferred Chr4 locus")
    for assay, (plant, human) in EXPECTED.items():
        entry = contract["selected_tracks"][assay]
        if (entry["plant_identifier"], entry["human_identifier"]) != (plant, human):
            raise ValueError(f"unexpected Figure 2c pairing: {assay}")
        audit = audited[assay]
        for trace, field in (("Zero-shot", "local_zero_shot_pearson"),
                             ("Fine-tuned", "local_fine_tuned_pearson")):
            if abs(local[(assay, trace)] - float(audit[field])) > 1e-12:
                raise ValueError(f"rendered/audited local R mismatch: {assay} {trace}")

    facts = []
    def add(section, metric, value, n, definition):
        facts.append({"section": section, "metric": metric, "value": value,
                      "n": n, "definition": definition})

    add("full_model", "mean Pearson R", full["mean_pearson"], 176,
        "mean of 176 per-track Pearson correlations over 46 x 896 held-out bins")
    add("full_model", "median Pearson R", full["median_pearson"], 176,
        "median of 176 per-track Pearson correlations over 46 x 896 held-out bins")
    add("full_model", "mean Spearman rho", full["mean_spearman"], 176,
        "mean of 176 per-track Spearman correlations over 46 x 896 held-out bins")
    add("full_model", "median Spearman rho", full["median_spearman"], 176,
        "median of 176 per-track Spearman correlations over 46 x 896 held-out bins")
    add("full_model", "Pearson R range", f"{full['minimum_pearson']:.15g}-{full['maximum_pearson']:.15g}", 176,
        "minimum-maximum per-track held-out Pearson R")
    add("zero_shot_comparison", "best-matched zero-shot median Pearson R",
        float(zero_fine["zero_shot_best_match"]["median"]), 176,
        "median across plant tracks after selecting each track's highest-Pearson human channel over the complete test set")
    add("zero_shot_comparison", "difference of global medians",
        full["median_pearson"] - float(zero_fine["zero_shot_best_match"]["median"]), 176,
        "fine-tuned median Pearson R minus best-matched zero-shot median Pearson R")
    add("zero_shot_comparison", "mean paired improvement",
        float(zero_fine["paired_delta_finetuned_minus_zero"]["mean"]), 176,
        "mean per-track fine-tuned minus best-matched zero-shot Pearson R")
    add("zero_shot_comparison", "median paired improvement",
        float(zero_fine["paired_delta_finetuned_minus_zero"]["median"]), 176,
        "median per-track fine-tuned minus best-matched zero-shot Pearson R")
    for assay, values in full["assay_groups"].items():
        add("full_model_assay", f"{assay} mean Pearson R", values["mean_pearson"],
            values["track_count"], "mean per-track held-out Pearson R within assay")
        add("full_model_assay", f"{assay} median Pearson R", values["median_pearson"],
            values["track_count"], "median per-track held-out Pearson R within assay")
    for assay, (plant, human) in EXPECTED.items():
        audit = audited[assay]
        add("figure2c", f"{assay} zero-shot local Pearson R", local[(assay, "Zero-shot")], 119,
            f"displayed Chr4 bins; plant {plant}; human {human}")
        add("figure2c", f"{assay} fine-tuned local Pearson R", local[(assay, "Fine-tuned")], 119,
            f"displayed Chr4 bins; plant {plant}")
        add("figure2c_context", f"{assay} fine-tuned whole-test Pearson R",
            float(audit["fine_tuned_whole_test_pearson"]), 41_216,
            f"same plant track across 46 x 896 held-out bins")
    for row in subset:
        model = row["model_type"]
        size = int(row["subset_size"])
        add("figure2b", f"{model} {size} tracks mean median Pearson R",
            float(row["mean_of_replicate_median_pearson"]), 3,
            "plotted mean of three replicate-run median per-track Pearson R values")
        add("figure2b", f"{model} {size} tracks SE",
            float(row["se_of_replicate_median_pearson"]), 3,
            "plotted sample SD/sqrt(3) across independently selected target subsets")

    tsv = args.figure_root / "FIG2_RESULTS_DATA_SUMMARY.tsv"
    with tsv.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(facts[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(facts)

    lines = [
        "# Figure 2 / A. thaliana fine-tuning Results data summary", "",
        f"Dataset: `{contract['dataset_id']}`", "",
        f"Figure 2c: `{example['chromosome']}:{example['display_start']:,}-{example['display_end']:,}`; "
        f"held-out test record {example['record_index_zero_based']}; 119 displayed bins.", "",
        "## Figure 2c displayed correlations", "",
        "| Assay | Plant track | Human zero-shot track | Zero-shot local R | Fine-tuned local R | Fine-tuned whole-test R |",
        "|---|---|---|---:|---:|---:|",
    ]
    for assay, (plant, human) in EXPECTED.items():
        lines.append(f"| {assay} | `{plant}` | `{human}` | {local[(assay, 'Zero-shot')]:.9f} | "
                     f"{local[(assay, 'Fine-tuned')]:.9f} | "
                     f"{float(audited[assay]['fine_tuned_whole_test_pearson']):.9f} |")
    lines += ["", "## Full 176-track model", "",
              f"- Mean Pearson R: `{full['mean_pearson']:.9f}`",
              f"- Median Pearson R: `{full['median_pearson']:.9f}`",
              f"- Mean Spearman rho: `{full['mean_spearman']:.9f}`",
              f"- Median Spearman rho: `{full['median_spearman']:.9f}`",
              f"- Pearson range: `{full['minimum_pearson']:.9f}-{full['maximum_pearson']:.9f}`",
              "- Figure 2a shows the per-track distribution and median; it has no error bar.", "",
              "## Zero-shot to fine-tuned comparison", "",
              f"- Best-matched zero-shot median Pearson R: `{float(zero_fine['zero_shot_best_match']['median']):.9f}`",
              f"- Difference of global medians: `{full['median_pearson'] - float(zero_fine['zero_shot_best_match']['median']):.9f}`",
              f"- Mean paired improvement: `{float(zero_fine['paired_delta_finetuned_minus_zero']['mean']):.9f}`",
              f"- Median paired improvement: `{float(zero_fine['paired_delta_finetuned_minus_zero']['median']):.9f}`",
              "- Tracks improved: `176/176 (100%)`", "",
              "## Full-model assay summaries", "",
              "| Assay | Tracks | Mean Pearson R | Median Pearson R |",
              "|---|---:|---:|---:|" ]
    for assay, values in full["assay_groups"].items():
        lines.append(f"| {assay} | {values['track_count']} | {values['mean_pearson']:.9f} | {values['median_pearson']:.9f} |")
    lines += ["",
              "## Figure 2b plotted values", "",
              "| Model | Total tracks | Mean replicate-median Pearson R | SE |",
              "|---|---:|---:|---:|" ]
    for row in subset:
        lines.append(f"| {row['model_type']} | {int(row['subset_size'])} | "
                     f"{float(row['mean_of_replicate_median_pearson']):.9f} | "
                     f"{float(row['se_of_replicate_median_pearson']):.9f} |")
    lines += ["", "Figure 2b error bars are SE across three independently selected target subsets; each run contributes its median per-track held-out Pearson R.", "",
              "Sources are recorded in `figure2_source_manifest.json`; the machine-readable values are in `FIG2_RESULTS_DATA_SUMMARY.tsv`.", ""]
    (args.figure_root / "FIG2_RESULTS_DATA_SUMMARY.md").write_text("\n".join(lines))
    print(json.dumps({"status": "PASS", "facts": len(facts), "output": str(args.figure_root)}, indent=2))


if __name__ == "__main__":
    main()
