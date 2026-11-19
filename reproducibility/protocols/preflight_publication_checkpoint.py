#!/usr/bin/env python3
"""One-batch GPU preflight for the strict publication checkpoint evaluator."""

import argparse
import glob
from pathlib import Path

import torch
import torch.nn as nn
from enformer_pytorch import from_pretrained
from enformer_pytorch.finetune import HeadAdapterWrapper
from torch.utils.data import DataLoader

from evaluate_publication_checkpoint import (
    EXPECTED_TARGET_LENGTH,
    EXPECTED_TEST_EXAMPLES,
    EXPECTED_TRACKS,
    TestTFRecords,
    checkpoint_output_width,
    predict,
    read_targets,
    sha256,
)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--checkpoint-sha256", required=True)
    parser.add_argument("--base-model-dir", required=True)
    parser.add_argument("--base-model-sha256", required=True)
    parser.add_argument("--test-glob", required=True)
    parser.add_argument("--targets", required=True)
    parser.add_argument("--batch-size", type=int, default=2)
    return parser.parse_args()


def main():
    args = parse_args()
    checkpoint = Path(args.checkpoint).resolve()
    base_model_dir = Path(args.base_model_dir).resolve()
    base_weights = base_model_dir / "pytorch_model.bin"
    test_paths = [Path(path).resolve() for path in sorted(glob.glob(args.test_glob))]

    if sha256(checkpoint) != args.checkpoint_sha256:
        raise ValueError("Checkpoint SHA-256 mismatch")
    if sha256(base_weights) != args.base_model_sha256:
        raise ValueError("Base-model SHA-256 mismatch")
    if not test_paths:
        raise ValueError(f"Test glob matched no files: {args.test_glob}")
    if len(read_targets(args.targets)) != EXPECTED_TRACKS:
        raise ValueError(f"Target manifest does not contain {EXPECTED_TRACKS} rows")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required and is not visible")
    device_name = torch.cuda.get_device_name(0)
    if "H200" not in device_name:
        raise RuntimeError(f"Expected an H200, found {device_name}")

    model = HeadAdapterWrapper(
        enformer=from_pretrained(str(base_model_dir), local_files_only=True),
        num_tracks=EXPECTED_TRACKS,
        post_transformer_embed=False,
        output_activation=nn.Softplus(),
    ).to("cuda")
    state = torch.load(checkpoint, map_location="cpu", weights_only=True)
    if checkpoint_output_width(state) != EXPECTED_TRACKS:
        raise ValueError("Checkpoint does not encode a 176-track adapter")
    model.load_state_dict(state, strict=True)
    model.eval()

    loader = DataLoader(
        TestTFRecords(test_paths, EXPECTED_TRACKS),
        batch_size=args.batch_size,
        pin_memory=True,
        num_workers=0,
    )
    sequence, target = next(iter(loader))
    with torch.inference_mode():
        prediction = predict(model, sequence.to("cuda"), use_rc_tta=True)
    expected = (args.batch_size, EXPECTED_TARGET_LENGTH, EXPECTED_TRACKS)
    if tuple(target.shape) != expected or tuple(prediction.shape) != expected:
        raise ValueError(
            f"Unexpected shapes: target={tuple(target.shape)} prediction={tuple(prediction.shape)}"
        )
    if prediction.dtype != torch.float32 or not torch.isfinite(prediction).all():
        raise ValueError("Predictions are not finite float32 values")
    if not torch.isfinite(target).all() or (target < 0).any():
        raise ValueError("Targets contain non-finite or negative values")

    print(f"GPU: {device_name}")
    print(f"test files: {[str(path) for path in test_paths]}")
    print(f"strict checkpoint load: PASS (176 tracks)")
    print(f"target shape: {tuple(target.shape)}")
    print(f"RC-TTA prediction shape: {tuple(prediction.shape)}")
    print("EVALUATION PREFLIGHT: PASS")


if __name__ == "__main__":
    main()
