FROM staphb/fastp:0.24.1

# Install fastqc, jq, unzip, curl
RUN apt-get update && apt-get install -y \
    fastqc \
    jq \
    unzip \
    curl \
    && apt-get clean

# Set default command to bash
ENTRYPOINT ["/bin/bash"]
