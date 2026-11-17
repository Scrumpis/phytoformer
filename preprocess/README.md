# Preprocessing

[Project](../README.md) · [Installation](../docs/INSTALLATION.md) · [Manuscript reproduction](../reproducibility/README.md)

Convert curated public accessions into replicate-average signal BigWigs and leakage-safe TFRecords.
If you already have TFRecords, go directly to [fine-tuning](../finetune/README.md).
If you need predictions from a genome, start at [zero-shot](../zero_shot/README.md).

Inputs are curated SRA/GEO metadata, reference FASTA with matching chromosome names, optional gaps,
and an ordered target manifest. Raw-read processing also requires assay-appropriate filtering and
replicate provenance. The manuscript's TAIR10 assembly is **GCF_000001735.4**, not the unrelated
accession used in some historical examples.

| Step | Primary implementation | Output |
|---|---|---|
| Metadata retrieval/curation | `scripts/GEO_metadata.R`, `scripts/filter_metadata.py` | Curated metadata TSV |
| Acquisition and trimming | `scripts/fastq_sra_download.sh`, `scripts/fastq_trim_qc.sh` | FASTQ and QC records |
| Alignment and coverage | `scripts/align_dedup.sh`, `docker/basenji_minimal/bam_cov.py` | Filtered alignments and BigWigs |
| Replicate averaging and targets | `scripts/avg_bw_groups.py`, `scripts/make_targets.py` | Averaged tracks and targets.txt |
| Sequence/target serialization | `docker/basenji_minimal/basenji_data.py` | Split-specific TFRecords, sequences.bed, statistics.json |
| Context separation check/filter | `scripts/filter_split_input_overlaps.py` | Auditable split filtering |

From repository root, the shortest metadata operation in an identified Basenji SIF is:

```bash
# Set BASENJI_SIF, INPUTS and OUTPUTS to your image, input directory and a fresh output directory.
singularity exec --cleanenv \
  --bind "$PWD:/repo:ro,$INPUTS:/inputs:ro,$OUTPUTS:/outputs" --pwd /repo \
  "${BASENJI_SIF:?set a provenance-matched SIF}" \
  python3 preprocess/scripts/filter_metadata.py \
  --input /inputs/metadata.tsv --output /outputs/filtered_metadata.tsv
```

This operation filters metadata only. Inspect `--help` and assay-specific scripts before a full run;
there is no universal one-command raw-read pipeline. Metadata defaults do not establish that the
manuscript cohort contains only wild type or paired-end libraries. Historical Slurm launchers are
site templates requiring path/resource review, not portable commands.

Keep `targets.txt`, `sequences.bed`, `statistics.json` and every split TFRecord together.
Target channel order and full 196608-bp input-context separation must survive serialization.
Those files feed training; averaged BigWigs and references also feed evaluation.
[Manuscript reproduction](../reproducibility/README.md) binds its exact settings independently.

[Container status](../docs/CONTAINER_EXECUTION.md): two historical Basenji SIF identities differ;
the recipe lacks `bwa-mem2` required by the current alignment script. Metadata smoke evidence does
not validate acquisition, alignment or TFRecord construction. Resolve these before a new full run.
The [distribution plan](../docs/DATA_DISTRIBUTION.md) tracks the frozen processed dataset.
Historical walkthrough bytes are preserved in the local release audit and earlier
`docs/reorganization/original_docs/`; they do not override current provenance.
