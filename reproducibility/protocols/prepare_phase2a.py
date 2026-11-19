#!/usr/bin/env python3
"""Prepare Phase 2A review, leakage lists, and frozen split definitions."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def read_tsv(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def write_tsv(path, fields, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)


def target_packet(audit, outdir):
    output = []
    for row in audit:
        flags = []
        triggers = []
        for name in ("mutant", "transgenic", "perturbation", "control"):
            if row[f"{name}_flag"] == "True": flags.append(name)
            if row[f"{name}_triggers"]: triggers.extend(row[f"{name}_triggers"].split(";"))
        if not flags and not row["inferred_genotype"] and not row["inferred_treatment"]:
            continue
        text = row["description"].lower()
        if "mutant" in flags or "transgenic" in flags:
            confidence, classification = "high", "likely_non_reference_genotype"
        elif any(token in text for token in ("_infected_", "aba_", "coldtreatment")):
            confidence, classification = "high", "deliberate_experimental_perturbation"
        elif "perturbation" in flags:
            confidence, classification = "medium", "ambiguous_environmental_condition"
        elif "control" in flags:
            confidence, classification = "high", "input_or_control_not_an_exclusion"
        else:
            confidence, classification = "low", "ambiguous_requires_review"
            flags.append("ambiguous")
        output.append({
            "target_index": row["target_index"], "identifier": row["identifier"],
            "assay": row["assay_class"], "full_description": row["description"],
            "inferred_genotype_ecotype": row["inferred_genotype"],
            "inferred_treatment": row["inferred_treatment"],
            "triggered_flags": ";".join(flags), "exact_triggering_text": ";".join(dict.fromkeys(triggers)),
            "confidence": confidence, "recommended_preliminary_classification": classification,
            "human_decision": "", "human_notes": "",
        })
    fields = list(output[0])
    write_tsv(outdir / "TARGET_REVIEW_DECISIONS.tsv", fields, output)
    return Counter(row["recommended_preliminary_classification"] for row in output), Counter(flag for row in output for flag in row["triggered_flags"].split(";") if flag)


def sequence_rows(path):
    rows = []
    with path.open() as handle:
        for sid, line in enumerate(handle):
            chrom, start, end, split = line.split()[:4]
            rows.append({"sequence_id": sid, "chromosome": chrom, "central_start": int(start), "central_end": int(end), "original_split": split})
    return rows


def selection_lists(sequences, overlaps, outdir):
    test_train, valid_train = set(), set()
    for row in overlaps:
        pair = [(int(row["sequence_id_a"]), row["split_a"]), (int(row["sequence_id_b"]), row["split_b"])]
        splits = {value for _, value in pair}
        if splits == {"test", "train"}:
            test_train.add(next(sid for sid, split in pair if split == "test"))
        if splits == {"valid", "train"}:
            valid_train.add(next(sid for sid, split in pair if split == "valid"))
    test_ids = {r["sequence_id"] for r in sequences if r["original_split"] == "test"}
    groups = {
        "test_overlapping_train.tsv": test_train,
        "test_not_overlapping_train.tsv": test_ids - test_train,
        "validation_overlapping_train.tsv": valid_train,
    }
    fields = ["sequence_id", "chromosome", "central_start", "central_end", "original_split"]
    by_id = {r["sequence_id"]: r for r in sequences}
    for name, ids in groups.items():
        write_tsv(outdir / name, fields, [by_id[sid] for sid in sorted(ids)])
    # Preserve the complete pair table as a Phase 2A-named machine-readable copy.
    fields = list(overlaps[0])
    write_tsv(outdir / "all_cross_fold_overlap_pairs.tsv", fields, overlaps)
    return {name: len(ids) for name, ids in groups.items()}


def fasta_lengths(path):
    lengths, current = {}, None
    with path.open() as handle:
        for line in handle:
            if line.startswith(">"):
                current = line[1:].split()[0]; lengths[current] = 0
            elif current is not None:
                lengths[current] += len(line.strip())
    return lengths


def gap_counts(path):
    counts, bp = Counter(), Counter()
    with path.open() as handle:
        for line in handle:
            chrom, start, end = line.split()[:3]
            counts[chrom] += 1; bp[chrom] += int(end) - int(start)
    return counts, bp


def frozen_splits(sequences, fasta, gaps, outdir):
    lengths = fasta_lengths(fasta); gap_n, gap_bp = gap_counts(gaps)
    definitions = {
        "primary": {"train": {"Chr1", "Chr2", "Chr4"}, "valid": {"Chr5"}, "test": {"Chr3"}},
        "sensitivity": {"train": {"Chr1", "Chr2", "Chr4"}, "valid": {"Chr3"}, "test": {"Chr5"}},
    }
    summary = []
    for name, mapping in definitions.items():
        assigned = []
        for row in sequences:
            split = next(split for split, chroms in mapping.items() if row["chromosome"] in chroms)
            assigned.append({**row, "assigned_split": split})
        write_tsv(outdir / f"chromosome_split_{name}.tsv", list(assigned[0]), assigned)
        for split, chroms in mapping.items():
            selected = [r for r in assigned if r["assigned_split"] == split]
            summary.append({
                "candidate": name, "split": split, "chromosomes": ",".join(sorted(chroms)),
                "central_examples": len(selected),
                "central_target_bp": sum(r["central_end"] - r["central_start"] for r in selected),
                "target_channels_per_example": 176,
                "assay_composition": "109 CHIP;64 ATAC;3 CAGE (constant for every example)",
                "chromosome_lengths": ";".join(f"{c}:{lengths[c]}" for c in sorted(chroms)),
                "gap_intervals": sum(gap_n[c] for c in chroms),
                "gap_bp": sum(gap_bp[c] for c in chroms),
                "input_cross_split_boundary": "false_chromosomes_are_disjoint",
            })
    write_tsv(outdir / "chromosome_split_summary.tsv", list(summary[0]), summary)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-audit", type=Path, required=True)
    parser.add_argument("--overlaps", type=Path, required=True)
    parser.add_argument("--sequences", type=Path, required=True)
    parser.add_argument("--fasta", type=Path, required=True)
    parser.add_argument("--gaps", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args(); args.outdir.mkdir(parents=True, exist_ok=True)
    classes, flags = target_packet(read_tsv(args.target_audit), args.outdir)
    sequences = sequence_rows(args.sequences); overlaps = read_tsv(args.overlaps)
    list_counts = selection_lists(sequences, overlaps, args.outdir)
    summary = frozen_splits(sequences, args.fasta, args.gaps, args.outdir)
    print(json.dumps({"target_classifications": classes, "target_flags": flags, "lists": list_counts, "split_rows": len(summary)}, default=dict, sort_keys=True))


if __name__ == "__main__": main()
