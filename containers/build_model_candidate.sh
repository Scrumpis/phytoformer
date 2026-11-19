#!/usr/bin/env bash
# Explicit, local build only; no image publication, runtime upgrades, or job submission.
set -euo pipefail
PHYTOFORMER_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
MODEL_RUNTIME_IMAGE=${MODEL_RUNTIME_IMAGE:-$(python3 -B "$PHYTOFORMER_ROOT/tools/prepare_container_release.py" --base-ref model)}
[[ "$MODEL_RUNTIME_IMAGE" =~ ^[a-zA-Z0-9./:_-]+@sha256:[a-f0-9]{64}$ ]] || {
  echo 'MODEL_RUNTIME_IMAGE must be an immutable OCI reference' >&2; exit 2;
}
command -v docker >/dev/null || { echo 'Docker is required; no host-environment fallback' >&2; exit 2; }
PHYTOFORMER_TARGET=${1:-runtime}
case "$PHYTOFORMER_TARGET" in runtime|analysis|test) ;; *) echo 'Target must be runtime, analysis or test' >&2; exit 2;; esac
docker build --platform linux/amd64 --file "$PHYTOFORMER_ROOT/zero_shot/docker/Dockerfile.release" \
  --label "org.opencontainers.image.revision=$(git -C "$PHYTOFORMER_ROOT" rev-parse HEAD)" \
  --build-arg "MODEL_RUNTIME_IMAGE=$MODEL_RUNTIME_IMAGE" --target "$PHYTOFORMER_TARGET" \
  --tag "phytoformer-model-${PHYTOFORMER_TARGET}:candidate" "$PHYTOFORMER_ROOT"
