FROM staphb/fastp:0.24.1

# Install system packages
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    build-essential \
    libhdf5-dev \
    zlib1g-dev \
    libbz2-dev \
    liblzma-dev \
    libcurl4-openssl-dev \
    git \
    fastqc \
    bowtie2 \
    samtools \
    jq \
    unzip \
    curl \
    bedtools \
    && apt-get clean

# Upgrade pip
RUN python3 -m pip install --upgrade pip

# Install Python packages required by bam_cov.py and basenji_data2.py
RUN pip3 install \
    numpy \
    pandas \
    scipy \
    h5py \
    intervaltree \
    scikit-learn \
    matplotlib \
    seaborn \
    networkx \
    pyBigWig \
    pysam \
    pybedtools \
    tensorflow

# Copy only the required Basenji scripts
COPY basenji_minimal/ /opt/basenji_minimal/

# Fix permissions for all files (readable and executable by all users)
RUN chmod -R a+rX /opt/basenji_minimal

# Set PYTHONPATH
ENV PYTHONPATH="/opt/basenji_minimal:$PYTHONPATH"

# Default command
ENTRYPOINT ["/bin/bash"]
