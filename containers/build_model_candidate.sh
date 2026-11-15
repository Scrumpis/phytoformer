#!/usr/bin/env bash
# Explicit, local build only; no image publication, runtime upgrades, or job submission.
set -euo pipefail
: "${MODEL_RUNTIME_IMAGE:?set verified frozen-runtime OCI reference ending @sha256:<64 hex>}"
[[ "$MODEL_RUNTIME_IMAGE" =~ ^[a-zA-Z0-9./:_-]+@sha256:[a-f0-9]{64}$ ]] || {
  echo 'MODEL_RUNTIME_IMAGE must be an immutable OCI reference' >&2; exit 2;
}
command -v docker >/dev/null || { echo 'Docker is required; no host-environment fallback' >&2; exit 2; }
PHYTOFORMER_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PHYTOFORMER_TARGET=${1:-runtime}
case "$PHYTOFORMER_TARGET" in runtime|analysis|test) ;; *) echo 'Target must be runtime, analysis or test' >&2; exit 2;; esac
docker build --file "$PHYTOFORMER_ROOT/zero_shot/docker/Dockerfile.release" \
  --build-arg "MODEL_RUNTIME_IMAGE=$MODEL_RUNTIME_IMAGE" --target "$PHYTOFORMER_TARGET" \
  --tag "phytoformer-model-${PHYTOFORMER_TARGET}:candidate" "$PHYTOFORMER_ROOT/zero_shot/docker"
