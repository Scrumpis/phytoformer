#!/usr/bin/env bash
# Run before model image pulls/builds. Never clean a local or self-hosted machine.
set -euo pipefail
command -v docker >/dev/null || { echo 'Docker is required for model image validation' >&2; exit 2; }
DOCKER_DATA=$(docker info --format '{{.DockerRootDir}}')
[[ "$DOCKER_DATA" = /* && -d "$DOCKER_DATA" ]] || {
  echo 'Cannot inspect the local Docker data filesystem; use a local Docker daemon on the selected runner' >&2
  exit 2
}
printf 'Docker data directory: %s\n' "$DOCKER_DATA"
df -h "$DOCKER_DATA"
df -i "$DOCKER_DATA"
docker system df
if [[ "${GITHUB_ACTIONS:-}" == true && "${PHYTOFORMER_RUNNER_ENVIRONMENT:-}" == github-hosted && "${ImageOS:-}" == ubuntu24 ]]; then
  # These SDKs are unused: scientific dependencies are inside the pinned container.
  sudo rm -rf -- /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup
  docker image prune --all --force
  docker builder prune --all --force
else
  echo 'Skipping cleanup: this is not a disposable GitHub-hosted Ubuntu 24 runner'
fi
# ~7.45 GiB compressed base plus ~13.5 GiB visible runtime, retained layers and build/test headroom.
# This is an early capacity guard, not a guarantee about Docker extraction peak usage.
AVAILABLE=$(df -B1 --output=avail "$DOCKER_DATA" | tail -n 1 | tr -d ' ')
INODES=$(df --output=iavail "$DOCKER_DATA" | tail -n 1 | tr -d ' ')
[[ "$AVAILABLE" =~ ^[0-9]+$ && "$INODES" =~ ^[0-9]+$ ]] || {
  echo 'Cannot determine available Docker bytes/inodes' >&2; exit 2;
}
printf 'After preparation: %s available bytes; %s available inodes\n' "$AVAILABLE" "$INODES"
df -h "$DOCKER_DATA"
if (( AVAILABLE < 30 * 1024 * 1024 * 1024 || INODES < 200000 )); then
  echo '::error::Model image needs at least 30 GiB free and 200000 free inodes on the Docker data filesystem before pulling/building. Set PHYTOFORMER_MODEL_CPU_RUNNER to an existing larger Docker-capable runner label if cleanup is insufficient. No model build was started.' >&2
  exit 2
fi
