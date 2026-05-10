FROM nvidia/cuda:12.6.3-cudnn-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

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

# Core Python/scientific/genomics/ML packages
RUN pip install \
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
    biopython \
    scikit-learn

# PyTorch / Enformer / HuggingFace stack
RUN pip install \
    torch==2.7.0 \
    torchvision \
    torchaudio \
    transformers==4.51.3 \
    accelerate==1.6.0 \
    einops==0.8.1 \
    einx==0.3.0 \
    enformer-pytorch==0.8.10

# TensorFlow / TFRecord stack
RUN pip install \
    tensorflow==2.11.0 \
    tfrecord==1.14.6 \
    tensorboard==2.11.0

CMD ["bash"]
