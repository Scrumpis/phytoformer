#!/usr/bin/env python3
"""Emit the runtime facts relevant to Phytoformer subset training/evaluation."""

import importlib.metadata as metadata
import json
import platform
import sys

import torch


def version(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


cuda = torch.cuda.is_available()
report = {
    "python_executable": sys.executable,
    "python_version": sys.version,
    "platform": platform.platform(),
    "packages": {
        name: version(name)
        for name in (
            "torch", "tensorflow", "numpy", "scipy", "pandas", "tfrecord",
            "transformers", "enformer-pytorch", "protobuf",
        )
    },
    "torch_cuda_version": torch.version.cuda,
    "cudnn_version": torch.backends.cudnn.version(),
    "cuda_available": cuda,
    "gpu_name": torch.cuda.get_device_name(0) if cuda else None,
}
print(json.dumps(report, indent=2, sort_keys=True))
