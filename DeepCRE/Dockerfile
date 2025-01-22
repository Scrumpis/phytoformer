# In progress
#FROM nvidia/cuda:12.6.3-cudnn-devel-ubuntu20.04
FROM tensorflow/tensorflow:1.14.0

# Set environment variables to prevent interactive prompts during installation
ENV DEBIAN_FRONTEND=noninteractive

# Install Python and other necessary tools
RUN apt-get update && apt-get install -y \
    software-properties-common \
    && add-apt-repository ppa:deadsnakes/ppa \
    && apt-get update && apt-get install -y \
    python3.7 \
    python3.7-venv \
    python3.7-dev \
    python3-pip \
    wget \
    && apt-get clean

# Set Python 3.7 as the default Python
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.7 1
  #  && update-alternatives --install /usr/bin/pip pip /usr/bin/pip3 1

# Pip
# RUN apt-get install python-pip

# Download and install pip directly
#RUN wget https://bootstrap.pypa.io/get-pip.py && \
#    python get-pip.py && \
#    rm get-pip.py
RUN wget https://bootstrap.pypa.io/pip/3.7/get-pip.py && \
    python get-pip.py && \
    rm get-pip.py

# Upgrade pip
RUN pip install --upgrade pip

# Install the required Python packages
RUN pip install --ignore-installed --upgrade \
                biopython==1.79 \
                deeplift==0.6.13.0 \
                h5py==2.10.0 \
                imbalanced-learn==0.8.1 \
                matplotlib==3.3.4 \
                numpy==1.19.5 \
                pandas==1.1.5 \
                pyfaidx==0.7.2.1 \
                pyranges==0.0.120 \
                scikit-learn==1.3.0 \
                scipy==1.5.3 \
                seaborn==0.11.2 \
                # tensorflow==1.14.0 \
                tqdm==4.64.1 \
                modisco==0.5.16.0 \
                cudatoolkit==10.1.243 \
                cudnn==7.6.5

# Set the working directory
WORKDIR /workspace

# Default command to run Python
CMD ["python"]
