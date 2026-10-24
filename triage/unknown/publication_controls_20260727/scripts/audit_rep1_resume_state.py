#!/usr/bin/env python
"""Fail-closed audit of whether random replicate 1 can truly resume."""
import argparse, json
from pathlib import Path
import torch

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / "runs/random_full_model_rep1/train/random_rep1.pth"
REQUIRED = {
    "model_state_dict", "optimizer_state_dict", "plateau_state_dict",
    "warmup_state_dict", "completed_epoch", "global_optimizer_step",
    "best_validation_loss", "early_stopping_reference_loss",
    "early_stop_counter", "python_rng_state", "numpy_rng_state",
    "torch_rng_state", "cuda_rng_states",
}

def inspect(path):
    obj = torch.load(path, map_location="cpu", weights_only=False)
    if isinstance(obj, dict) and obj and all(torch.is_tensor(v) for v in obj.values()):
        present = {"model_state_dict"}
        schema = "tensor_only_model_state_dict"
    elif isinstance(obj, dict):
        present = set(obj)
        schema = obj.get("record_type", "dictionary")
    else:
        present, schema = set(), type(obj).__name__
    return {
        "path": str(path.resolve()), "schema": schema,
        "present_required_fields": sorted(REQUIRED & present),
        "missing_required_fields": sorted(REQUIRED - present),
        "true_resume_possible": REQUIRED <= present,
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--checkpoint", type=Path, default=ORIGINAL)
    p.add_argument("--require-true-resume", action="store_true")
    args=p.parse_args()
    result=inspect(args.checkpoint)
    print(json.dumps(result, indent=2))
    if args.require_true_resume and not result["true_resume_possible"]:
        raise SystemExit(
            "REFUSING WEIGHT-ONLY CONTINUATION: optimizer/scheduler/epoch/"
            "early-stop/RNG state is absent; rerun from scratch."
        )
if __name__=="__main__": main()
