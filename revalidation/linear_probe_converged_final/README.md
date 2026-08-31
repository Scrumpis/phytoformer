# Converged final linear probes

This workflow applies the validation-frozen global protocol (FP32 AdamW,
LR 1e-3, 120,000-step ceiling, validation every 500, minimum validation NLL
checkpoint) to all 21 subset/replicate combinations. It reuses the immutable
train/validation Enformer feature cache, creates full-width targets once, and
extracts test forward/RC features once after the protocol is frozen. Old 5k
probe outputs are never modified.

The wrapper is restartable: completed caches/runs are verified and skipped,
and incomplete heads resume from 5,000-step exact states. Resume schema 2 is
self-contained: it stores the current head, AdamW state, all RNG state needed
by the workflow, data cursor, trajectory, and the complete validation-best
head state. Checkpoints, sidecars, best heads, trajectories, and completion
manifests use fsynced temporary files followed by atomic replacement.

At startup, each run is classified as strictly complete, safely resumable,
unsafe partial, or absent. Unsafe partial attempts are atomically quarantined
under `failed_attempts/` and restarted without requiring a cleanup flag.
Temporary files from interrupted writes are ignored. A legacy resume can be
used only when its external best-head hash matches or its current head is
itself the recorded validation best; otherwise the scanner falls back to an
older recoverable checkpoint. Test evaluation is performed only after every
head is validation-selected.
