# syntax=docker/dockerfile:1.7
FROM nvidia/cuda:12.6.3-cudnn-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV HF_HUB_DISABLE_TELEMETRY=1

WORKDIR /workspace

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.10 \
    python3.10-dev \
    python3-pip \
    python3-setuptools \
    python3-wheel \
    git \
    wget \
    curl \
    build-essential \
    zlib1g-dev \
    libbz2-dev \
    liblzma-dev \
    libcurl4-openssl-dev \
    libssl-dev \
    libhdf5-dev \
    bedtools \
    samtools \
    && rm -rf /var/lib/apt/lists/*

# Make python/python3 consistent
RUN ln -sf /usr/bin/python3.10 /usr/bin/python && \
    ln -sf /usr/bin/pip3 /usr/bin/pip

# Upgrade pip
RUN python -m pip install --upgrade pip setuptools wheel

# Core Python/scientific/genomics/audit packages. Versions match the verified
# `enformer` Conda environment used for frozen-preprocessing revalidation.
RUN python -m pip install \
    numpy==1.26.4 \
    pandas==2.2.3 \
    scipy==1.15.2 \
    matplotlib==3.10.0 \
    seaborn==0.13.2 \
    pyBigWig==0.3.22 \
    pyfaidx==0.8.1.3 \
    gffutils==0.13 \
    polars==1.27.1 \
    tqdm==4.67.1 \
    scikit-learn==1.7.2 \
    h5py==3.12.1 \
    PyYAML==6.0.2 \
    pytest==7.4.0

# Install the CUDA 12.6 PyTorch build explicitly. Unused vision/audio companion
# packages are not part of the verified Phytoformer training/evaluation paths.
RUN python -m pip install \
    --index-url https://download.pytorch.org/whl/cu126 \
    torch==2.7.0

# Enformer / HuggingFace stack.
RUN python -m pip install \
    transformers==4.51.3 \
    accelerate==1.6.0 \
    einops==0.8.1 \
    einx==0.3.0 \
    enformer-pytorch==0.8.10

# TFRecord reading for PyTorch. Do not install TensorFlow 2.11 in this image:
# it constrains protobuf below 3.20, whereas tfrecord 1.14.6's generated
# example_pb2 imports google.protobuf.internal.builder. TensorFlow-dependent
# BigWig-to-TFRecord preprocessing remains in basenji-preprocess/Dockerfile.
RUN python -m pip install \
    protobuf==4.21.12 \
    tfrecord==1.14.6

# Fail the image build on dependency conflicts or the exact import regression
# that invalidated the previous image.
RUN python -m pip check && \
    python - <<'PY'
import importlib.metadata as metadata
import numpy
import scipy
import torch
import enformer_pytorch
import tfrecord
from enformer_pytorch.finetune import HeadAdapterWrapper
from google.protobuf.internal import builder
from tfrecord.torch.dataset import TFRecordDataset

expected = {
    "torch": "2.7.0",
    "enformer-pytorch": "0.8.10",
    "tfrecord": "1.14.6",
    "protobuf": "4.21.12",
}
observed = {name: metadata.version(name) for name in expected}
for name, version in expected.items():
    assert observed[name] == version or observed[name].startswith(version + "+"), (
        name, observed[name], version
    )
assert torch.version.cuda == "12.6", torch.version.cuda
print("Phytoformer model-runtime dependency smoke test: PASS")
print(observed)
PY

CMD ["bash"]
