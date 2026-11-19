#!/usr/bin/env python3
"""Generate publication revalidation metadata without changing source artifacts."""

import argparse
import csv
import itertools
import re
from collections import Counter, defaultdict
from pathlib import Path


TRIGGERS = {
    # Underscores delimit fields in the curated descriptions but count as word
    # characters to regex \b, so token boundaries explicitly exclude only
    # letters and digits.
    "mutant": [r"(?<![A-Za-z0-9])mutant(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])ddm1(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])hta6?7?12(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])H1866K(?![A-Za-z0-9])"],
    "transgenic": [r"\btransgenic\b", r"\boverexpress(?:ion|ed)?\b", r"(?<![A-Za-z0-9])35S(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])GFP(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])EYFP(?![A-Za-z0-9])"],
    "perturbation": [r"(?<![A-Za-z0-9])infect(?:ed|ion)?(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])DC3000(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])Avr(?:Rpm1|Rpt2)(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])stress(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])treated?(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])ABA(?![A-Za-z0-9])", r"(?<![A-Za-z0-9])cold(?:treatment)?(?![A-Za-z0-9])"],
    "control": [r"\bcontrol\b", r"\bmock\b", r"\buntreated\b", r"\bwild[ -]?type\b", r"\bWT\b", r"\bCol-?0\b"],
}

GENOTYPES = [r"Col-?0", r"wild[ -]?type", r"\bWT\b", r"ddm1", r"hta6?7?12", r"H1866K"]
TREATMENTS = [r"ABA[^|,;]*", r"abscisic acid[^|,;]*", r"cold[^|,;]*", r"DC3000[^|,;]*", r"Avr(?:Rpm1|Rpt2)[^|,;]*", r"mock", r"untreated", r"control"]


def matches(text, patterns):
    found = []
    for pattern in patterns:
        found.extend(m.group(0) for m in re.finditer(pattern, text, flags=re.I))
    return list(dict.fromkeys(found))


def assay(description):
    return description.split(":", 1)[0].strip().upper()


def write_target_audit(source, output):
    with source.open(newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    fields = [
        "target_index", "identifier", "assay_class", "description", "accession",
        "inferred_genotype", "inferred_treatment", "mutant_flag", "transgenic_flag",
        "perturbation_flag", "control_flag", "mutant_triggers", "transgenic_triggers",
        "perturbation_triggers", "control_triggers", "review_class",
    ]
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t")
        writer.writeheader()
        for row in rows:
            text = row["description"]
            hits = {name: matches(text, pats) for name, pats in TRIGGERS.items()}
            genotype = matches(text, GENOTYPES)
            treatment = matches(text, TREATMENTS)
            if hits["mutant"] or hits["transgenic"]:
                review = "likely_non_reference"
            elif hits["perturbation"]:
                review = "perturbed_or_ambiguous"
            elif hits["control"]:
                review = "control_keyword_not_a_violation"
            else:
                review = "no_keyword_evidence"
            writer.writerow({
                "target_index": row["index"], "identifier": row["identifier"],
                "assay_class": assay(text), "description": text,
                "accession": row["identifier"].split("_", 1)[0],
                "inferred_genotype": ";".join(genotype),
                "inferred_treatment": ";".join(treatment),
                "mutant_flag": bool(hits["mutant"]),
                "transgenic_flag": bool(hits["transgenic"]),
                "perturbation_flag": bool(hits["perturbation"]),
                "control_flag": bool(hits["control"]),
                "mutant_triggers": ";".join(hits["mutant"]),
                "transgenic_triggers": ";".join(hits["transgenic"]),
                "perturbation_triggers": ";".join(hits["perturbation"]),
                "control_triggers": ";".join(hits["control"]),
                "review_class": review,
            })
    return rows


def write_subset_audit(rows, output):
    atac = [r for r in rows if assay(r["description"]) == "ATAC"]
    groups = defaultdict(list)
    for row in atac:
        groups[row["description"]].append(row)
    with output.open("w", newline="") as handle:
        fields = ["description", "kept_index", "kept_identifier", "removed_index", "removed_identifier"]
        writer = csv.DictWriter(handle, fields, delimiter="\t")
        writer.writeheader()
        for description, grouped in groups.items():
            for removed in grouped[1:]:
                writer.writerow({
                    "description": description,
                    "kept_index": grouped[0]["index"], "kept_identifier": grouped[0]["identifier"],
                    "removed_index": removed["index"], "removed_identifier": removed["identifier"],
                })
    return {
        "total_atac": len(atac),
        "unique_atac_identifiers": len({r["identifier"] for r in atac}),
        "unique_atac_descriptions": len(groups),
        "description_dedup_removed": sum(len(v) - 1 for v in groups.values()),
        "row_sampling_can_select_64": len({r["identifier"] for r in atac}) >= 64,
    }


def read_sequences(path):
    rows = []
    with path.open() as handle:
        for seq_id, line in enumerate(handle):
            chrom, start, end, split = line.split()[:4]
            start, end = int(start), int(end)
            rows.append({"id": seq_id, "chrom": chrom, "start": start, "end": end, "split": split})
    return rows


def write_overlaps(rows, output, context=40960):
    overlaps = []
    for left, right in itertools.combinations(rows, 2):
        if left["chrom"] != right["chrom"] or left["split"] == right["split"]:
            continue
        ls, le = left["start"] - context, left["end"] + context
        rs, re_ = right["start"] - context, right["end"] + context
        overlap = min(le, re_) - max(ls, rs)
        if overlap > 0:
            overlaps.append((left, right, ls, le, rs, re_, overlap))
    fields = [
        "chromosome", "sequence_id_a", "split_a", "central_start_a", "central_end_a",
        "input_start_a", "input_end_a", "sequence_id_b", "split_b", "central_start_b",
        "central_end_b", "input_start_b", "input_end_b", "overlap_bp",
        "fraction_input_a", "fraction_input_b",
    ]
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t")
        writer.writeheader()
        for a, b, ais, aie, bis, bie, ov in overlaps:
            writer.writerow({
                "chromosome": a["chrom"], "sequence_id_a": a["id"], "split_a": a["split"],
                "central_start_a": a["start"], "central_end_a": a["end"],
                "input_start_a": ais, "input_end_a": aie,
                "sequence_id_b": b["id"], "split_b": b["split"],
                "central_start_b": b["start"], "central_end_b": b["end"],
                "input_start_b": bis, "input_end_b": bie, "overlap_bp": ov,
                "fraction_input_a": f"{ov / (aie - ais):.9f}",
                "fraction_input_b": f"{ov / (bie - bis):.9f}",
            })
    return overlaps


def write_candidates(rows, output):
    chroms = sorted({r["chrom"] for r in rows})
    counts = Counter(r["chrom"] for r in rows)
    coverage = Counter()
    for r in rows:
        coverage[r["chrom"]] += r["end"] - r["start"]
    total_n, total_bp = len(rows), sum(coverage.values())
    candidates = []
    for test, valid in itertools.permutations(chroms, 2):
        train = [c for c in chroms if c not in (test, valid)]
        score = abs(counts[test] / total_n - .2) + abs(counts[valid] / total_n - .2)
        candidates.append((score, test, valid, train))
    candidates.sort()
    with output.open("w", newline="") as handle:
        fields = ["rank", "test_chromosome", "valid_chromosome", "train_chromosomes",
                  "train_sequences", "valid_sequences", "test_sequences", "train_target_bp",
                  "valid_target_bp", "test_target_bp", "balance_score"]
        writer = csv.DictWriter(handle, fields, delimiter="\t")
        writer.writeheader()
        for rank, (score, test, valid, train) in enumerate(candidates, 1):
            writer.writerow({
                "rank": rank, "test_chromosome": test, "valid_chromosome": valid,
                "train_chromosomes": ",".join(train),
                "train_sequences": sum(counts[c] for c in train), "valid_sequences": counts[valid],
                "test_sequences": counts[test], "train_target_bp": sum(coverage[c] for c in train),
                "valid_target_bp": coverage[valid], "test_target_bp": coverage[test],
                "balance_score": f"{score:.9f}",
            })
    return candidates[0], counts, coverage


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--targets", type=Path, required=True)
    parser.add_argument("--sequences", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    rows = write_target_audit(args.targets, args.outdir / "athaliana_target_manifest_audit.tsv")
    subset = write_subset_audit(rows, args.outdir / "subset_description_deduplication.tsv")
    sequences = read_sequences(args.sequences)
    overlaps = write_overlaps(sequences, args.outdir / "cross_fold_input_overlaps.tsv")
    candidate, counts, coverage = write_candidates(sequences, args.outdir / "chromosome_holdout_candidates.tsv")
    split_counts = Counter(r["split"] for r in sequences)
    involved = defaultdict(set)
    test_train = set()
    for a, b, *_ in overlaps:
        involved[a["split"]].add(a["id"]); involved[b["split"]].add(b["id"])
        if {a["split"], b["split"]} == {"train", "test"}:
            test_train.add(a["id"] if a["split"] == "test" else b["id"])
    print("TARGET_ROWS", len(rows))
    for key, value in subset.items(): print(key.upper(), value)
    print("OVERLAP_PAIRS", len(overlaps))
    for split in ("train", "valid", "test"):
        print("INVOLVED", split, len(involved[split]), split_counts[split])
    print("TEST_CONTAMINATED_BY_TRAIN", len(test_train), split_counts["test"])
    print("RECOMMENDED", candidate[1], candidate[2], ",".join(candidate[3]))
    for chrom in sorted(counts): print("CHROM", chrom, counts[chrom], coverage[chrom])


if __name__ == "__main__":
    main()
