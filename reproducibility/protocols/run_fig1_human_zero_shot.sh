#!/usr/bin/env bash
set -euo pipefail

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
container=/mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif
snapshot=/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c
dataset=/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap
fasta=/mnt/gs21/scratch/john7932/enformer/athaliana/data/GCF_000001735.4_TAIR10.1_genomic_clean.fa
root=${FIG1_REGEN_ROOT:?Set FIG1_REGEN_ROOT to a new, non-existing output directory}
runtime=${FIG1_RUNTIME_ROOT:-/mnt/gs21/scratch/john7932/test_phytoformer/fig1-runtime/protobuf-3.20.3}
requirements="$repo/reproducibility/protocols/fig1_runtime_requirements.txt"
mode_args=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --smoke-test|--resume) mode_args+=("$1"); shift ;;
    --stop-after-index) [[ $# -ge 2 ]] || { echo "Missing value for $1" >&2; exit 2; }
      mode_args+=("$1" "$2"); shift 2 ;;
    *) echo "Usage: $0 [--smoke-test] [--resume] [--stop-after-index INDEX]" >&2; exit 2 ;;
  esac
done

if [[ " ${mode_args[*]} " == *" --resume "* ]]; then
  [[ -d "$root" ]] || { echo "Resume root does not exist: $root" >&2; exit 2; }
else
  [[ ! -e "$root" ]] || { echo "Refusing collision: $root already exists" >&2; exit 2; }
fi

# The immutable SIF contains tfrecord 1.14.6 but protobuf 3.19.6.  tfrecord's
# generated example_pb2.py imports google.protobuf.internal.builder, first
# provided by protobuf 3.20.  Install only the hash-pinned compatible protobuf
# runtime outside the image; all other packages continue to come from the SIF.
if [[ ! -f "$runtime/google/protobuf/internal/builder.py" ]]; then
  mkdir -p "$runtime"
  singularity exec --bind /mnt/gs21,/mnt/home \
    "$container" python -m pip install \
    --disable-pip-version-check --no-deps --require-hashes \
    --target "$runtime" -r "$requirements"
fi

singularity exec --bind /mnt/gs21,/mnt/home \
  "$container" env PYTHONNOUSERSITE=1 PYTHONPATH="$runtime" USE_TF=0 python -c \
  'import importlib.metadata as m, sys, google.protobuf, enformer_pytorch, tfrecord
assert google.protobuf.__version__ == "3.20.3", google.protobuf.__version__
assert m.version("tfrecord") == "1.14.6", m.version("tfrecord")
assert "tensorflow" not in sys.modules, "unused TensorFlow backend was imported"'

exec singularity exec --nv --bind /mnt/gs21,/mnt/home \
  "$container" env PYTHONNOUSERSITE=1 PYTHONPATH="$runtime" USE_TF=0 \
  python "$repo/reproducibility/protocols/regenerate_fig1_human_zero_shot.py" \
  --base-model-dir "$snapshot" \
  --base-weights-sha256 99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c \
  --test-tfr "$dataset/tfrecords/test-0.tfr" \
  --statistics "$dataset/statistics.json" \
  --sequences-bed "$dataset/sequences.bed" \
  --human-targets "$repo/preprocess/targets_human.txt" \
  --plant-targets "$dataset/targets.txt" \
  --fasta "$fasta" \
  --container "$container" \
  --container-sha256 3a254569d46feb279a6f644aadfd2c5aec44904f10da51b24c3af3b9bf0ed948 \
  --runtime-requirements "$requirements" \
  --repo-root "$repo" \
  --outdir "$root" \
  --batch-size 1 --dtype bf16 --seed 42 "${mode_args[@]}"
