#!/usr/bin/env bash
# Portable handoff derived from the successful bounded HPC smoke commands.
# Run on a site-supported node; --gpu requires an already allocated BF16-capable GPU.
set -euo pipefail
case "${1:-cpu}" in cpu|--gpu) ;; *) echo 'Usage: bash tools/validate_hpc_runtime.sh [cpu|--gpu]' >&2; exit 2;; esac
PHYTOFORMER_REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
for required_source in zero_shot/eval_zero_shot.py zero_shot/run_zero_shot.py \
  tests/publication_readiness/test_zero_shot_boundary_geometry.py \
  tests/publication_readiness/test_merge_terminal_predictions.py \
  reproducibility/protocols/merge_terminal_predictions.py preprocess/scripts/filter_metadata.py; do
  test -r "$PHYTOFORMER_REPO/$required_source" || { echo "Missing smoke prerequisite: $required_source" >&2; exit 2; }
done
: "${PHYTOFORMER_MODEL_SIF:?set the identified local SIF path}"
: "${PHYTOFORMER_PREPROCESS_SIF:?set the identified local SIF path}"
command -v singularity >/dev/null || { echo 'Singularity is required; no host scientific fallback' >&2; exit 2; }
command -v python3 >/dev/null || { echo 'python3 is required only to write the receipt' >&2; exit 2; }
test -r "$PHYTOFORMER_MODEL_SIF" && test -r "$PHYTOFORMER_PREPROCESS_SIF" || { echo 'Both SIF inputs must be readable' >&2; exit 2; }
if [[ "${1:-cpu}" == --gpu ]]; then
  : "${PHYTOFORMER_CHECKPOINT:?set the frozen full176 checkpoint}"
  : "${PHYTOFORMER_BASE_MODEL:?set the pinned Hugging Face snapshot path}"
  test -r "$PHYTOFORMER_CHECKPOINT" && test -r "$PHYTOFORMER_BASE_MODEL/pytorch_model.bin" || { echo 'GPU model inputs are missing' >&2; exit 2; }
fi
umask 077
cd "$PHYTOFORMER_REPO"
mkdir -p "$PHYTOFORMER_REPO/logs"
PHYTOFORMER_RUN=$(mktemp -d "$PHYTOFORMER_REPO/logs/post-cleanup-scientific-smoke.XXXXXX")
printf 'New run directory: %s\n' "$PHYTOFORMER_RUN"
exec > "$PHYTOFORMER_RUN/validation.log" 2>&1
PHYTOFORMER_STAGE=integrity
PHYTOFORMER_MODE=${1:-cpu}
finish() {
  PHYTOFORMER_EXIT=$?
  trap - EXIT
  python3 - "$PHYTOFORMER_RUN" "$PHYTOFORMER_MODE" "$PHYTOFORMER_EXIT" "$PHYTOFORMER_STAGE" <<'RECEIPT'
import pathlib,sys,json,hashlib,re
p=pathlib.Path(sys.argv[1]);log=p/'validation.log';text=log.read_text(errors='replace')
versions=[json.loads(x.split('=',1)[1]) for x in text.splitlines() if x.startswith('RUNTIME_VERSIONS=')]
result={'mode':sys.argv[2],'exit_code':int(sys.argv[3]),'last_stage':sys.argv[4],
        'status':'PASS' if int(sys.argv[3])==0 else 'FAIL','versions':versions,
        'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),
        'expected_image_sha256':{'model':'c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c',
                        'metadata_preprocess':'5b63e934991a9ac8217c794b5871568e110fdb179efc7c582e9f02248292a84c'},
        'checked_identity_paths':[x.rsplit(': OK',1)[0] for x in text.splitlines() if x.endswith(': OK')],
        'scope':'Bounded fixtures; not full pipeline or biological reproduction'}
(p/'report.json').write_text(json.dumps(result,indent=2)+'\n')
RECEIPT
  exit "$PHYTOFORMER_EXIT"
}
trap finish EXIT
printf '%s  %s\n' \
  c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c "$PHYTOFORMER_MODEL_SIF" \
  5b63e934991a9ac8217c794b5871568e110fdb179efc7c582e9f02248292a84c "$PHYTOFORMER_PREPROCESS_SIF" | sha256sum -c -
singularity --version
git rev-parse HEAD
git diff --stat
PHYTOFORMER_STAGE=evaluation
# Expected: model interpreter and recorded scientific packages start in the intended image.
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PHYTOFORMER_REPO:/repo:ro,$PHYTOFORMER_RUN:/outputs" --pwd /repo "$PHYTOFORMER_MODEL_SIF" \
  python -B - <<'MODEL_CPU'
import sys, torch, numpy, pyBigWig, json, importlib.metadata as metadata
print(sys.version, torch.__version__, numpy.__version__)
versions={'python':sys.version,'torch':torch.__version__,'numpy':numpy.__version__,'cuda':torch.version.cuda}
for package in ['PyYAML','h5py','pytest']:
    try: versions[package]=metadata.version(package)
    except metadata.PackageNotFoundError: versions[package]=None
print('RUNTIME_VERSIONS='+json.dumps(versions))
from zero_shot import eval_zero_shot as evaluator
x=numpy.arange(4.0)
assert abs(evaluator.pearson_raw(x,x)-1.0)<1e-12
assert numpy.isnan(evaluator.pearson_raw(numpy.ones(4),x))
numpy.testing.assert_allclose(evaluator._rasterize_bins([(0,64,2.0)],0,128,128,'mean'),[1.0])
print('Evaluation smoke PASS: known Pearson/undefined constant/sparse-bin population')
MODEL_CPU
PHYTOFORMER_STAGE=synthetic_prediction_geometry
# Expected: six synthetic boundary contracts, then a synthetic terminal merge contract; no weights/pytest.
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PHYTOFORMER_REPO:/repo:ro" --pwd /repo "$PHYTOFORMER_MODEL_SIF" \
  python -B -m unittest discover -s tests/publication_readiness -p test_zero_shot_boundary_geometry.py -v
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PHYTOFORMER_REPO:/repo:ro" --pwd /repo "$PHYTOFORMER_MODEL_SIF" \
  python -B -m unittest discover -s tests/publication_readiness -p test_merge_terminal_predictions.py -v
PHYTOFORMER_STAGE=metadata_preprocessing
# Expected: one valid ATAC metadata row survives and the wrong-layout row is rejected.
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
  --bind "$PHYTOFORMER_REPO:/repo:ro,$PHYTOFORMER_RUN:/outputs" --pwd /repo "$PHYTOFORMER_PREPROCESS_SIF" \
  python3 -B - <<'PREPROCESS'
import csv, pathlib, subprocess, sys
base=pathlib.Path('/outputs')
fields=['Run','LibraryStrategy','LibrarySelection','LibraryLayout','GEO_Title','GEO_Characteristics']
with (base/'metadata.tsv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=fields,delimiter='\t');writer.writeheader()
    for name,layout in [('fixture_valid','PAIRED'),('fixture_bad_layout','SINGLE')]:
        writer.writerow(dict(zip(fields,[name,'ATAC-seq','other',layout,'leaf assay','genotype: Col-0'])))
subprocess.run([sys.executable,'/repo/preprocess/scripts/filter_metadata.py','--input',str(base/'metadata.tsv'),'--output',str(base/'filtered.tsv')],check=True)
with (base/'filtered.tsv').open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
assert [x['Run'] for x in rows]==['fixture_valid'],rows
print('Metadata preprocessing fixture PASS; no raw alignment/TFRecord pipeline claimed')
PREPROCESS
if [[ "${1:-cpu}" == --gpu ]]; then
  PHYTOFORMER_STAGE=strict_load_and_one_context
  test -f "$PHYTOFORMER_CHECKPOINT"
  test -f "$PHYTOFORMER_BASE_MODEL/pytorch_model.bin"
  printf '%s  %s\n' \
    52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4 "$PHYTOFORMER_CHECKPOINT" \
    99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c "$PHYTOFORMER_BASE_MODEL/pytorch_model.bin" | sha256sum -c -
  # Bind the whole model repository so snapshot symlinks to ../../blobs still resolve.
  test "$(basename "$(dirname "$PHYTOFORMER_BASE_MODEL")")" = snapshots
  PHYTOFORMER_BASE_REPO=$(dirname "$(dirname "$PHYTOFORMER_BASE_MODEL")")
  singularity exec --nv --cleanenv \
    --env PYTHONDONTWRITEBYTECODE=1,HF_HUB_OFFLINE=1,TRANSFORMERS_OFFLINE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 \
    --bind "$PHYTOFORMER_REPO:/repo:ro,$PHYTOFORMER_CHECKPOINT:/inputs/model.pth:ro,$PHYTOFORMER_BASE_REPO:$PHYTOFORMER_BASE_REPO:ro" \
    --pwd /repo "$PHYTOFORMER_MODEL_SIF" python -B - "$PHYTOFORMER_BASE_MODEL" <<'MODEL_GPU'
import sys, torch
from torch import nn
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
assert torch.cuda.is_available(),'An already allocated CUDA GPU is required'
assert torch.cuda.is_bf16_supported(),'This smoke uses explicit BF16; no silent precision fallback'
base=from_pretrained(sys.argv[1],local_files_only=True)
model=HeadAdapterWrapper(enformer=base,num_tracks=176,post_transformer_embed=False,output_activation=nn.Softplus())
state=torch.load('/inputs/model.pth',map_location='cpu',weights_only=True)
model.load_state_dict(state,strict=True)
model=model.eval().cuda()
sequence=torch.zeros((1,196608,4),device='cuda',dtype=torch.float32);sequence[:,:,0]=1
with torch.inference_mode(),torch.autocast(device_type='cuda',dtype=torch.bfloat16):
    prediction=model(sequence)
assert tuple(prediction.shape)==(1,896,176),prediction.shape
assert torch.isfinite(prediction).all().item()
assert (prediction>=0).all().item()
print('Strict checkpoint load and one-context forward PASS',tuple(prediction.shape),torch.cuda.get_device_name(0))
MODEL_GPU
fi
PHYTOFORMER_STAGE=completed
printf 'Completed selected smoke checks. Evidence: %s\n' "$PHYTOFORMER_RUN"
