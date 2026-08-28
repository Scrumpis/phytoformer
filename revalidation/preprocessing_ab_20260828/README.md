# Isolated `sum x1` soft-clipping preprocessing A/B plan

Status: commands prepared and lightweight gates tested on 2026-08-28. Full
BigWig extraction, TFRecord writing, and fine-tuning have **not** been run.
No canonical path was modified.

## Pinned inputs and decisions

- corrected window reference: `/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap`
- corrected `sequences.bed` SHA-256: `ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0`
- source sum-x1 identity/description manifest SHA-256: `7a9468fcf943c71e3b306076a34769bdbe4176e2154940c31d0625302a71a23c`
- generated soft-clip manifest SHA-256: `90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d`
- target settings: 64 ATAC tracks `sum/1/soft256`; 109 ChIP tracks
  `sum/1/soft608`; 3 CAGE tracks `sum/1/soft64`
- preprocessing SIF: `/mnt/gs21/scratch/john7932/enformer/athaliana/singularity/basenji-preprocess.sif`, SHA-256 `00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3b`
- base model snapshot: `affe5713ae9017460706a44108289b13c5fee16c`, weight SHA-256 `99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c`

The manifest contains `clip_soft`, not `clip`. The local container passes that
field to `basenji_data_read.py --clip_soft`. For threshold `T`, the operation is
`f(x)=x` for `x<=T` and `f(x)=T-1+sqrt(x-T+1)` for `x>T`. The actual order is:
BigWig read, NaN replacement, scale, 128-bp sum, assay soft clip, float16 range
clip/cast, then the unchanged per-track `clip_pct=0.9999999` extreme-value
safety clip. No blacklist, interpolation, decimal rounding, mappability mask,
CPM/RPM/RPGC, or second user-defined hard clip is passed by this command.

## Copy-paste execution sequence

Run all commands from the repository root.

### 1. Environment and immutable-input sanity

```bash
set -euo pipefail
repo=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer
reference=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap
new_data=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap
manifest="$repo/revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt"
cd "$repo"
git status --short
test ! -e "$new_data"
test -s "$reference/sequences.bed"
test -s "$manifest"
printf '%s  %s\n' ddacc644a52006574df2d0182c13079e28d15b76b5721b9b37151c816fd682a0 "$reference/sequences.bed" | sha256sum -c
printf '%s  %s\n' 90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d "$manifest" | sha256sum -c
printf '%s  %s\n' 00f9543d5b1cd3df0529c6f7db3982a942dc972ec372f50b98063ed7f9058e3b /mnt/gs21/scratch/john7932/enformer/athaliana/singularity/basenji-preprocess.sif | sha256sum -c
```

Success: all checksum lines report `OK`, and `test ! -e` confirms the new
destination does not exist. The visible dirty Git status is pre-existing audit
work and must not be cleaned or reset.

### 2. Reconfirm the recovered leakage-removal workflow

```bash
sha256sum preprocess/scripts/filter_split_input_overlaps.py preprocess/scripts/slurm/basenji_data_no_split_overlap.sb
sed -n '176,220p' preprocess/README.md
sed -n '1,280p' preprocess/scripts/filter_split_input_overlaps.py
```

Success: the documented command shows 40,960-bp context and fixed
`test > valid > train` priority. We do not rerun it: exact reuse of the tested
output is the stronger A/B control.

### 3. Create the isolated destination (write safety gate)

Destination: `$new_data`; it must be absent. `mkdir` fails if it exists, and
the following `install` writes only the one new `sequences.bed`.

```bash
mkdir "$new_data"
install -m 0444 "$reference/sequences.bed" "$new_data/sequences.bed"
test "$(find "$new_data" -mindepth 1 -maxdepth 1 -printf '%f\n')" = sequences.bed
```

Success: the new directory contains exactly one file. No historical directory
is a write target.

### 4. Validate target identity and the new settings

The manifest was generated from the accession-validated, curated-description
candidate—not from row reconstruction—with:

```bash
python3 revalidation/preprocessing_ab_20260828/validate_dataset.py \
  --reference-root "$reference" --data-root "$new_data" \
  --source-manifest revalidation/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt \
  --candidate-manifest "$manifest" --windows-only
```

Success: 176 identities, indices, BigWig paths, and descriptions match exactly;
the hard `clip` column is absent; assay counts/settings are exact; and the
terminal block ends `STATUS: PASS`.

### 5-6. Leakage-safe windows and hard leakage gate

No window generation occurs: the corrected reference `sequences.bed` is copied
byte-for-byte. The preceding validator audits the actual 196,608-bp input span
(114,688 target bp plus 40,960 bp context on each side), cross-fold and
within-fold interval overlaps, duplicate rows, counts 473/46/46, and byte
identity. Do not submit preprocessing unless it prints:

```text
LEAKAGE VALIDATION
train-valid overlapping input windows: 0
train-test overlapping input windows: 0
valid-test overlapping input windows: 0
duplicate windows across folds: 0
window identities vs previous no-overlap dataset: MATCH
STATUS: PASS
```

### 7. Submit the expensive preprocessing/TFRecord job

The destination already exists with only `sequences.bed`. The wrapper rejects
any extra/partial artifact, so it cannot resume or overwrite a failed run.

```bash
test "$(find "$new_data" -mindepth 1 -maxdepth 1 -printf '%f\n')" = sequences.bed
sbatch \
  --output="${new_data}.basenji_data.%j.out" \
  --error="${new_data}.basenji_data.%j.err" \
  revalidation/preprocessing_ab_20260828/run_basenji_data.sbatch
```

Success: `sbatch` returns a job ID; the log later ends with a second leakage
`STATUS: PASS`, TFRecord counts 473/46/46, and hashes. The command uses
`basenji_data.py --restart` only to consume the prewritten safe windows.

### 8. Independently validate the completed dataset

```bash
/mnt/home/john7932/anaconda3/envs/enformer/bin/python \
  revalidation/preprocessing_ab_20260828/validate_dataset.py \
  --reference-root "$reference" --data-root "$new_data" \
  --source-manifest revalidation/sumstat_scale_audit_20260827/final_targets_candidate/targets_sum_scale1.with_curated_descriptions.txt \
  --candidate-manifest "$manifest" --records \
  --fasta /mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa
sha256sum "$new_data/sequences.bed" "$new_data/targets.txt" "$new_data/statistics.json" "$new_data"/tfrecords/*.tfr
```

Success: statistics are exactly 176 targets, 196,608 input bp, 128 pooling,
40,960 crop, 896 target bins, and 473/46/46 records. Every record has the
expected geometry, finite targets, and sequence/order matching `sequences.bed`.

### 9. Append experiment-local provenance

```bash
audit="$repo/revalidation/preprocessing_ab_20260828/executed_provenance.$(date +%Y%m%dT%H%M%S%z).txt"
test ! -e "$audit"
{
  date --iso-8601=seconds
  git branch --show-current
  git rev-parse HEAD
  git status --short
  sha256sum "$manifest" "$new_data/sequences.bed" "$new_data/targets.txt" "$new_data/statistics.json" "$new_data"/tfrecords/*.tfr
  cat "$new_data/statistics.json"
} > "$audit"
```

Success: a new timestamped audit record is written only under `revalidation/`.

### 10. OLD versus NEW training configuration

| Setting | Preserved old run | Proposed A/B run |
|---|---|---|
| trainer code | commit `d79f9033...` | exact exported `d79f9033...` snapshot |
| base model | pinned `affe5713...` | identical |
| seed | 42 | 42 |
| batch / accumulation | 2 / 8 | 2 / 8 |
| epochs / patience / delta | 60 / 8 / 0.001 | identical |
| warmup optimizer updates | 625 | 625 |
| learning rate | default 2e-4 | same historical default |
| optimizer/loss | Adam; full Poisson NLL | identical code |
| augmentation | RC; sequence-only jitter +/-3 bp | identical code |
| windows | corrected 473/46/46 | byte-identical |
| targets | historical hard clips, old ChIP scale | sum x1 and assay soft clips |
| paths | historical dataset/checkpoint | isolated new paths |

Current HEAD's trainer is deliberately not used: it differs from the trainer
that produced the comparator. Exporting the exact historical trainer and helper
keeps preprocessing as the only scientific variable.

### 11. Prepare and submit one seed-42 176-track fine-tuning run

Do this only after Step 8 passes. All destinations below must be absent.

```bash
experiment=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap
test ! -e "$experiment"
mkdir -p "$experiment/historical_code"
mkdir "$experiment/seed42"
git show d79f90330b7f2d068ed7c90c2244b85543630f2a:finetune/finetune_enformer.py > "$experiment/historical_code/finetune_enformer.py"
git show d79f90330b7f2d068ed7c90c2244b85543630f2a:finetune/training_utils.py > "$experiment/historical_code/training_utils.py"
printf '%s  %s\n' b5e726248b593571cd983ecf11d2c041966a509ae5a4bc515e1c6d8318babfde "$experiment/historical_code/finetune_enformer.py" | sha256sum -c
printf '%s  %s\n' 2d3b628b28c30093feecb0c328536ad490289fbc62ed4341dda661e6f01c24a1 "$experiment/historical_code/training_utils.py" | sha256sum -c
sbatch \
  --output="$experiment/slurm-seed42.%j.out" \
  --error="$experiment/slurm-seed42.%j.err" \
  revalidation/preprocessing_ab_20260828/run_finetune_historical_ab.sbatch
```

Success: the job preflight prints no errors; training writes only under the new
experiment root. Both globs are explicit:

```text
/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/tfrecords/train-*.tfr
/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/tfrecords/valid-*.tfr
```

The trainer has no implicit test, manifest, or statistics input. It infers 176
channels from the explicit `--num_tracks 176` and record byte width.

### 12. Verify the running/completed log uses the new data

```bash
experiment=/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap
rg -n 'dataset_root=|training_command=|train_glob|valid_glob|num_tracks|Base model|batch shapes|pred shape|Training complete|Early stopping' "$experiment"/*.provenance.* "$experiment"/*.training.* "$experiment"/slurm-seed42.*.out
test "$(find "$experiment/seed42" -maxdepth 1 -type f -name 'model.pth' | wc -l)" -eq 1
sha256sum "$experiment/seed42/model.pth"
```

Success: provenance contains only the new train and validation globs, the batch
shape is `(2, 196608, 4) (2, 896, 176)`, prediction shape is `(2, 896, 176)`,
and exactly one nonempty checkpoint exists.
