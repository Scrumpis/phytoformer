# Frozen scratch-training control

This minimal package preserves the exact training implementation, A/B validation-only selection,
configuration/source/environment locks and meaningful initialization/scheduler/selection tests for
Fig2a and ED5. Large checkpoints and execution-run logs remain external/private.

These are **historical level-C execution sources**, not a generic scratch-training API. Their locked
HPC input paths require the original mounted inputs/environment. Do not edit locked sources or rerun
into this directory. Source/environment verification intentionally fails if prerequisites differ.
Use the retained selection record and the main artifact inventory for the selected checkpoint.
Current saved-source rendering is `reproducibility/render.py ed5`; no training is needed to render.

The current source lock updates only the relocated test’s path-insensitive CLI assertion.
Original lock SHA-256: `4adb63bb22911a44a7abdf6ee097880a5876288268dfd02bca9f8c0b033e60da` (preserved privately); all training,
initialization, optimization and evaluator source hashes remain unchanged.
